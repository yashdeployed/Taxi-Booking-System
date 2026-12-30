# Driver model: availability and vehicle assignment.
from database.db import Database

db = Database()


class Driver:

    @staticmethod
    def set_availability(user_id, is_available):
        db.execute("UPDATE drivers SET is_available=%s WHERE user_id=%s",
                   (1 if is_available else 0, user_id))

    @staticmethod
    def is_available(user_id):
        row = db.fetch_one("SELECT is_available FROM drivers WHERE user_id=%s", (user_id,))
        return bool(row and row["is_available"])

    @staticmethod
    def get_vehicle(user_id):
        return db.fetch_one(
            "SELECT v.* FROM drivers d JOIN vehicles v ON v.id=d.vehicle_id "
            "WHERE d.user_id=%s", (user_id,))

    @staticmethod
    def nearby():
        """Available drivers with a vehicle (Search Nearby Taxis)."""
        return db.fetch_all(
            "SELECT u.full_name, v.model, v.plate, v.vehicle_type, "
            "(SELECT ROUND(AVG(x.score),1) FROM ratings x JOIN rides r ON r.id=x.ride_id "
            " WHERE r.driver_id=u.id) AS rating "
            "FROM drivers d JOIN users u ON u.id=d.user_id "
            "JOIN vehicles v ON v.id=d.vehicle_id WHERE d.is_available=1")
