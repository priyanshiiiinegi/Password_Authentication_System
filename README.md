# Password Authentication and Account Lockout

A small Python/Tkinter and SQLite demonstration of user registration, salted
password hashing, password verification, and a temporary lock after three
incorrect login attempts.

## Run

Python 3.10 or newer is recommended. Tkinter and SQLite are included with most
standard Python installations. No third-party packages are required.

From this folder, run:

```powershell
python gui.py
```

Register a user with a password containing at least eight characters, uppercase
and lowercase letters, a digit, and a symbol. Then try a correct password, two
wrong passwords, and a third wrong password. The account locks for five
minutes. A correct password resets the failure counter before lockout.

The SQLite database is created at `database/authentication.db`. It stores the
username, random salt, derived password hash, and lockout state; it does not
store plaintext passwords. Use a fresh test username for a clean demonstration.

`check_database.py` prints usernames and lock state. Avoid running old helper
scripts that print salts and hashes during a presentation. This is an
educational local demo, not a production authentication service.

## Project files

- `gui.py`: simple registration and login window
- `auth.py`: registration and login decisions
- `security.py`: PBKDF2-HMAC-SHA256 hashing and verification
- `lockout.py`: three-failure counter and five-minute lockout
- `database.py`: SQLite database and table setup
- `reports/`: project report and presentation outline

## Student verification checklist

1. Register a test user and confirm successful login with the right password.
2. Enter a wrong password three times and confirm the third attempt locks the account.
3. Try the right password while locked; it must still be denied.
4. Inspect the `users` table: there is no plaintext-password column or value.
5. Explain that a salt is random per user and PBKDF2 is deliberately slow.
