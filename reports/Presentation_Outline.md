# Presentation: Password Authentication and Account Lockout

**Target length: 5–7 minutes.** Use these six slides to build the final PowerPoint. Keep the text short and explain the rest aloud.

## Slide 1 — Title (30 seconds)

**On slide:** Password Authentication and Account Lockout; student name, course, date.

**Say:** “This project is a small desktop login system. I will show how it checks passwords without storing them in readable form, and how it responds to repeated incorrect attempts.”

## Slide 2 — Problem and objectives (45 seconds)

**On slide:** Plaintext database exposure; password verification; lock after 3 wrong attempts.

**Say:** “If a database stores plaintext passwords, anyone who reads it can see them. My objectives were to store a salted password hash, verify a login, and demonstrate a temporary lockout.”

## Slide 3 — Design (1 minute)

**On slide:** Tkinter UI → authentication logic → SQLite; `security.py` hashes/verifies; `lockout.py` tracks failures.

**Say:** “The interface calls the authentication module. Registration creates a random salt and a PBKDF2-HMAC-SHA256 hash. During login the same derivation is repeated and compared. SQLite stores the salt, hash, and failed-attempt state.”

## Slide 4 — Security choices (1 minute)

**On slide:** Unique random 16-byte salt; PBKDF2, 600,000 iterations; 3 failures → 5-minute lock; no plaintext password column.

**Say:** “A salt makes the stored result different even when two users choose the same password. PBKDF2 makes each password guess take more work. The lock stops more login attempts for this account for five minutes. It does not make a weak password impossible to crack.”

## Slide 5 — Live demo and results (1.5–2 minutes)

**On slide:** Register → correct login → 3 incorrect logins → locked; inspect database columns.

**Say/do:** Use a fresh demo username. Show one successful login, then three incorrect attempts and the lock message. Show the database schema or a safe status view; explain that the table has a salt and hash but no plaintext-password column. Avoid displaying a real password or copying hashes into the recording.

## Slide 6 — Limitations, AI use, conclusion (1 minute)

**On slide:** Local educational demo; lockout can deny access; AI use and verification; key lesson.

**Say:** “This local demo does not include encrypted network traffic, recovery, or a protected administrator workflow, so it is not ready for real accounts. I used ChatGPT to review code and help structure explanations and the report. I independently ran [state the checks you actually ran], inspected [state what you inspected], and modified [state your changes]. I learned [give your own explanation of salts, password hashing, and lockout].”

Before presenting, replace every bracketed prompt with truthful details. Do not claim testing or learning that you cannot explain.
