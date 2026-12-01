import math
import time

from database import get_connection

# Maximum allowed incorrect attempts
MAX_ATTEMPTS = 3

# How long an account stays locked (seconds). 300 = 5 minutes.
LOCK_SECONDS = 300


def _normalize_username(username):
    """Match auth.py normalization so lookups always align with stored usernames."""
    return (username or "").strip().lower()


def record_failed_attempt(username):
    """
    Add one failed attempt. The account locks on the 3rd failure.
    Returns (attempts, locked) or (None, False) if the user doesn't exist.
    """
    username = _normalize_username(username)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Single atomic UPDATE: count, lock flag and lock expiry together.
        cursor.execute("""
            UPDATE users
            SET
                failed_attempts = failed_attempts + 1,
                is_locked = CASE
                    WHEN failed_attempts + 1 >= ? THEN 1
                    ELSE 0
                END,
                locked_until = CASE
                    WHEN failed_attempts + 1 >= ? THEN ?
                    ELSE 0
                END
            WHERE username = ?
              AND is_locked = 0
        """, (MAX_ATTEMPTS, MAX_ATTEMPTS, time.time() + LOCK_SECONDS, username))

        connection.commit()

        cursor.execute("""
            SELECT failed_attempts, is_locked
            FROM users
            WHERE username = ?
        """, (username,))

        result = cursor.fetchone()

    finally:
        connection.close()

    if result is None:
        return None, False

    attempts, is_locked = result

    return attempts, bool(is_locked)


def reset_failed_attempts(username):
    """Clear the failed-attempt counter (called after a successful login)."""
    username = _normalize_username(username)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE users
            SET failed_attempts = 0
            WHERE username = ?
        """, (username,))

        connection.commit()

    finally:
        connection.close()


def get_lock_remaining(username):
    """
    Return seconds left on the lock (0 if not locked).
    If the lock has expired, the account is unlocked automatically.
    """
    username = _normalize_username(username)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT is_locked, locked_until
            FROM users
            WHERE username = ?
        """, (username,))

        row = cursor.fetchone()

        if row is None or row[0] == 0:
            return 0

        remaining = row[1] - time.time()

        if remaining > 0:
            return math.ceil(remaining)

        # Lock expired: unlock and clear the counter
        cursor.execute("""
            UPDATE users
            SET failed_attempts = 0, is_locked = 0, locked_until = 0
            WHERE username = ?
        """, (username,))

        connection.commit()

        return 0

    finally:
        connection.close()


def unlock_account(username):
    """Administrator unlock. Returns True if the user exists."""
    username = _normalize_username(username)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE users
            SET failed_attempts = 0, is_locked = 0, locked_until = 0
            WHERE username = ?
        """, (username,))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()