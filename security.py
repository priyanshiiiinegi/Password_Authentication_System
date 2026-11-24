import hashlib
import hmac
import re
import secrets

# PBKDF2 settings
ITERATIONS = 600_000
SALT_BYTES = 16
HASH_NAME = "sha256"

# Small demo list; a real system would use a much larger breached-password list
COMMON_PASSWORDS = {
    "password", "password123", "12345678", "123456789",
    "qwerty123", "iloveyou", "admin123", "welcome123",
}


def _derive(password, salt, iterations=ITERATIONS):
    """Run PBKDF2-HMAC-SHA256 and return raw bytes."""
    return hashlib.pbkdf2_hmac(
        HASH_NAME, password.encode("utf-8"), salt, iterations
    )


def hash_password(password):
    """Return (salt_hex, hash_hex) using a fresh random salt."""
    salt = secrets.token_bytes(SALT_BYTES)
    return salt.hex(), _derive(password, salt).hex()


def verify_password(password, stored_salt, stored_hash):
    """Constant-time check of a password against a stored salt and hash."""
    try:
        salt = bytes.fromhex(stored_salt)
        expected = bytes.fromhex(stored_hash)
    except ValueError:
        return False  # corrupted record: fail closed

    return hmac.compare_digest(_derive(password, salt), expected)


# Dummy record, used so unknown usernames cost the same time as real ones
_DUMMY_SALT, _DUMMY_HASH = hash_password(secrets.token_urlsafe(16))


def dummy_verify(password):
    """Burn the same time as a real check (prevents timing-based user enumeration)."""
    verify_password(password, _DUMMY_SALT, _DUMMY_HASH)
    return False


def check_password_strength(password):
    """Return (ok, message)."""
    if len(password) < 8:
        return False, "Password must contain at least 8 characters."
    if password.lower() in COMMON_PASSWORDS:
        return False, "Password is too common."
    if not re.search(r"[a-z]", password):
        return False, "Password must include at least one lowercase letter."
    if not re.search(r"[A-Z]", password):
        return False, "Password must include at least one uppercase letter."
    if not re.search(r"\d", password):
        return False, "Password must include at least one digit."
    if not re.search(r"[^\w\s]", password):
        return False, "Password must include at least one special character."
    return True, "Strong password."


if __name__ == "__main__":
    pw = "MyPassword123!"

    s1, h1 = hash_password(pw)
    s2, h2 = hash_password(pw)

    print("Correct password  :", verify_password(pw, s1, h1))
    print("Incorrect password:", verify_password("WrongPassword1!", s1, h1))
    print("Same password, two users -> different salts :", s1 != s2)
    print("Same password, two users -> different hashes:", h1 != h2)
    print("Strength check    :", check_password_strength("abc"))
