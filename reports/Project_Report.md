# Password Authentication and Account Lockout

**Course topic:** Authentication and access control
**Implementation:** Python, Tkinter, SQLite, PBKDF2-HMAC-SHA256

## 1. Introduction and objectives

Authentication checks that a user is who they claim to be. Storing a password
as readable text would expose it if the database were copied. This project
demonstrates registration and login while storing a per-user salt and a
derived password hash. It also temporarily blocks login after three incorrect
passwords.

Objectives:

- Register a user and verify credentials through a small desktop interface.
- Store no plaintext password in the user table.
- Demonstrate a temporary lock after three consecutive failed logins.
- Inspect and explain the security choices and their limitations.

## 2. Design and implementation

The Tkinter window collects a username and password. `auth.py` validates
registration fields, normalizes usernames, and coordinates registration and
login. `security.py` generates a cryptographically random 16-byte salt and
derives a 32-byte key using PBKDF2-HMAC-SHA256 with 600,000 iterations. The
salt and derived value are stored as hexadecimal text in SQLite. On login, the
program derives a value from the entered password and stored salt, then
compares it with the stored value using a constant-time comparison.

`lockout.py` counts failed attempts in the same SQLite user record. The third
failure sets the lock state and expiry time to five minutes in the future.
While the lock is active, even the correct password is rejected. Once the
period expires, the next login check clears the lock and counter. A successful
login before lockout clears the failure counter. SQL parameters are used for
user-provided values.

### Data stored

| Field | Purpose |
|---|---|
| `username` | Unique account name |
| `salt` | Random per-account input to password derivation |
| `password_hash` | PBKDF2-derived value used for verification |
| `failed_attempts` | Consecutive failed login count |
| `is_locked`, `locked_until` | Lock state and expiry |

There is no plaintext password field. Passwords are held briefly in the
application while entered, then the GUI clears the password box after a
registration or login attempt.

## 3. Results and verification procedure

Run `python gui.py`, register a fresh demo account, and perform these checks:

| Check | Expected result |
|---|---|
| Register with valid password | Registration succeeds |
| Log in with correct password | Login succeeds |
| Log in with incorrect password once | Rejected; one failure recorded |
| Enter an incorrect password three times | Third attempt locks account |
| Enter correct password during lock | Rejected while lock remains active |
| Inspect `users` table | Salt and derived hash exist; no plaintext password exists |

Use a new username for a repeatable classroom demo. A lock lasts five minutes;
the local `admin_unlock.py` helper can reset the demo state, but it has no
administrator authentication and must not be treated as a production control.
The GUI and helper scripts should be run by the student to produce their own
observations and screenshots. Do not claim a check was performed until it has
been run.

## 4. Security analysis

**Protection provided:** A database-only leak does not directly reveal the
passwords. Unique random salts prevent identical passwords from producing
identical stored values. PBKDF2 makes each guessing attempt more expensive.
The lockout limits repeated online guessing against one account. Parameterized
SQL reduces SQL injection risk, and the login response for unknown usernames
is generic.

**Limitations:** PBKDF2 is a password derivation function, not encryption, so a
weak password can still be guessed offline. Lockout can be abused to deny a
victim access; real services often combine rate limits, monitoring, recovery,
and risk-based controls. The database is local and has no encryption at rest,
network transport, multi-process deployment, audit log, or protected
administrator workflow. The five-minute duration and password policy are
classroom choices. The in-memory dummy hash and local SQLite design are not a
substitute for a reviewed production identity system.

## 5. Conclusion

This project demonstrates salted password hashing, verification, persistent
failure tracking, and a temporary account lock. The main lesson is that
password security uses multiple controls: a password is never stored in
plaintext, and repeated online guesses are constrained. The student should
run each verification step and explain both the protections and the remaining
risks.

## 6. AI use and student reflection

Fill this section in honestly before submission. Example wording to adapt only
if accurate:

- **AI tool used:** ChatGPT (OpenAI).
- **Purpose:** Review the existing code, suggest simplifications, explain
  hashing and lockout behavior, and help organize report and presentation
  material.
- **Verification and modification:** Replace this with the checks you
  personally ran, what you inspected in the SQLite table, and the changes you
  made after reviewing AI suggestions. Do not claim checks you did not run.
- **What I learned:** Explain in your own words what a salt does, why password
  hashes are slow to calculate, how the lockout counter changes, and one
  limitation of this design.

Do not submit claims of testing that you have not personally performed.

## 7. Demo video plan (about 2 minutes)

Record the desktop and narrate: (1) introduce the project, (2) register a fresh
demo user, (3) show one successful login, (4) enter a wrong password three
times and show the lock, (5) show the database fields without exposing a real
password, and (6) state one limitation. Do not record personal credentials.
The video must be recorded by the student; this report is a recording guide,
not a video file.
