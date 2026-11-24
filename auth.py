import re
import sqlite3

from security import (
    hash_password,
    verify_password,
    dummy_verify,
    check_password_strength,
)
from database import get_connection
from lockout import (
    MAX_ATTEMPTS,
    record_failed_attempt,
    reset_failed_attempts,
    get_lock_remaining,
)

GENERIC_ERROR = "Invalid username or password."

# Reject absurdly long passwords (stops slow-hash resource abuse)
MAX_PASSWORD_LENGTH = 128

# Show "N attempts remaining" after a wrong password?
# True  = friendlier, good for demo
# False = harder to tell real usernames from fake ones (see Security Analysis)
SHOW_ATTEMPT_HINTS = True

USERNAME_PATTERN = re.compile(r"^[a-z0-9_.-]{3,30}$")


def normalize_username(username):
    """Strip spaces and lowercase so 'Alice ' and 'alice' are the same account."""
    return (username or "").strip().lower()


def format_wait(seconds):
    minutes, secs = divmod(seconds, 60)
    if minutes:
        return f"{minutes} min {secs} sec"
    return f"{secs} sec"


# ==========================================
# 1. USER REGISTRATION
# ==========================================

def register_user(username, password):

    username = normalize_username(username)

    # Check empty fields
    if not username or not password:
        return False, "Username and password are required."

    # Check username format
    if not USERNAME_PATTERN.match(username):
        return False, (
            "Username must be 3-30 characters: letters, digits, "
            "underscore, dot or hyphen."
        )

    # Check password length cap and strength
    if len(password) > MAX_PASSWORD_LENGTH:
        return False, f"Password must be at most {MAX_PASSWORD_LENGTH} characters."

    ok, message = check_password_strength(password)
    if not ok:
        return False, message

    # Generate salt and password hash
    salt, password_hash = hash_password(password)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO users
            (username, password_hash, salt)
            VALUES (?, ?, ?)
        """, (username, password_hash, salt))

        connection.commit()

        return True, "Registration successful!"

    except sqlite3.IntegrityError:

        return False, "Username already exists."

    finally:
        connection.close()


# ==========================================
# 2. USER LOGIN AUTHENTICATION
# ==========================================

def login_user(username, password):

    username = normalize_username(username)

    if not username or not password or len(password) > MAX_PASSWORD_LENGTH:
        return False, GENERIC_ERROR

    # Find registered user
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT password_hash, salt
            FROM users
            WHERE username = ?
        """, (username,))

        user = cursor.fetchone()

    finally:
        connection.close()

    # Unknown user: do the same amount of work, give the generic message
    if user is None:
        dummy_verify(password)
        return False, GENERIC_ERROR

    stored_hash, stored_salt = user

    # Check lock status (expired locks are cleared automatically)
    remaining = get_lock_remaining(username)

    if remaining > 0:
        return False, (
            f"Account is locked. Try again in {format_wait(remaining)} "
            f"or contact the administrator."
        )

    # Verify entered password
    if verify_password(password, stored_salt, stored_hash):

        # Reset failed attempts after successful login
        reset_failed_attempts(username)

        return True, "Login successful!"

    # Wrong password: count the failure
    attempts, locked = record_failed_attempt(username)

    if attempts is None:
        return False, GENERIC_ERROR

    if locked:
        remaining = get_lock_remaining(username)
        return False, (
            f"Account locked after {MAX_ATTEMPTS} incorrect attempts. "
            f"Try again in {format_wait(remaining)}."
        )

    if not SHOW_ATTEMPT_HINTS:
        return False, GENERIC_ERROR

    return False, (
        f"Incorrect password. "
        f"{MAX_ATTEMPTS - attempts} attempts remaining."
    )
