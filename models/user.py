# User model: all SQL for accounts lives here.
from database.db import Database
db = Database()

class User:
    @staticmethod
    def register(full_name, username, password, role):
        # 1. Check if the username already exists 
        existing = db.fetch_one(
            "SELECT id FROM users WHERE username = %s", (username,))
        if existing:
            return False, "Username already exists."

        # 2. Creates the new user
        user_id = db.execute(
            "INSERT INTO users (full_name, username, password_hash, role) "
            "VALUES (%s, %s, %s, %s)",
            (full_name, username, password, role))

        # 3. create a driver record if the role is "Driver"
        if role == "Driver":
            db.execute("INSERT INTO drivers (user_id) VALUES (%s)", (user_id,))

        return True, "Account created. You can log in now."

    @staticmethod
    def login(username, password, role):
        # finds the user with the given username and role
        user = db.fetch_one(
            "SELECT * FROM users WHERE username = %s AND role = %s",
            (username, role))

        if user and user["password_hash"] == password:
            return user
        return None