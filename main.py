
from database import create_tables
from auth import register_user

# Ensure database exists
create_tables()

print("===== USER REGISTRATION SYSTEM =====")

username = input("Enter username: ")
password = input("Enter password: ")

success, message = register_user(username, password)

print("\nResult:", message)
