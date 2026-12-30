# Creates the default admin account once.
# This script is only run once.
from database.db import Database

db = Database()

new_id = db.execute(
    "INSERT INTO users (full_name, username, password_hash, role) VALUES (%s, %s, %s, %s)",
    ("System Admin", "admin", "admin123", "Admin"),
)

print("Admin created with id:", new_id)