from database import create_tables
from lockout import unlock_account

create_tables()

print("===== ADMIN UNLOCK =====")

username = input("Username to unlock: ").strip().lower()

if unlock_account(username):
    print(f"Account '{username}' has been unlocked.")
else:
    print("No such user.")