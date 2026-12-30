# Every model uses this class to run SQL.
import mysql.connector
class Database:
    def __init__(self):
        self.conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="YashSpace11",
            database="routex",
            autocommit=True,
        )

    def fetch_one(self, sql, params=()):
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute(sql, params)
        row = cursor.fetchone()
        cursor.close()
        return row

    def fetch_all(self, sql, params=()):
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        cursor.close()
        return rows

    def execute(self, sql, params=()):
        cursor = self.conn.cursor()
        cursor.execute(sql, params)
        self.conn.commit()
        new_id = cursor.lastrowid
        cursor.close()
        return new_id

    