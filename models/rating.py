# Rating model: passengers rate drivers.
from database.db import Database

db = Database()


class Rating:

    @staticmethod
    def save(ride_id, score, comment=""):
        db.execute("INSERT INTO ratings (ride_id, score, comment) VALUES (%s,%s,%s)",
                   (ride_id, score, comment))

    @staticmethod
    def driver_average(driver_id):
        row = db.fetch_one(
            "SELECT ROUND(AVG(x.score),1) AS avg FROM ratings x "
            "JOIN rides r ON r.id=x.ride_id WHERE r.driver_id=%s", (driver_id,))
        return row["avg"] if row and row["avg"] is not None else None
