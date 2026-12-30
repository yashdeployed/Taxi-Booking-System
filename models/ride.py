# Ride model: booking, cancelling, accepting and tracking rides.
from database.db import Database
db = Database()

ACTIVE = "('Requested','Accepted','Started')"
JOIN_DRIVER = ("LEFT JOIN users u ON u.id = r.driver_id "
               "LEFT JOIN drivers d ON d.user_id = r.driver_id "
               "LEFT JOIN vehicles v ON v.id = d.vehicle_id ")

class Ride:

    @staticmethod
    def create(customer_id, pickup, drop, fare, km=0, minutes=0):
        return db.execute(
            "INSERT INTO rides (customer_id, pickup, dropoff, km, minutes, fare, status) "
            "VALUES (%s,%s,%s,%s,%s,%s,'Requested')",
            (customer_id, pickup, drop, km, minutes, fare))

    @staticmethod
    def cancel(ride_id):
        db.execute("UPDATE rides SET status='Cancelled' WHERE id=%s "
                   "AND status IN ('Requested','Accepted')", (ride_id,))

    @staticmethod
    def history(customer_id):
        return db.fetch_all(
            "SELECT r.*, u.full_name AS driver_name, "
            "(SELECT status FROM payments p WHERE p.ride_id=r.id LIMIT 1) AS pay_status, "
            "(SELECT COUNT(*) FROM ratings x WHERE x.ride_id=r.id) AS rated "
            "FROM rides r " + JOIN_DRIVER +
            "WHERE r.customer_id=%s ORDER BY r.id DESC", (customer_id,))

    @staticmethod
    def active(customer_id):
        return db.fetch_one(
            "SELECT r.*, u.full_name AS driver_name, v.plate, v.model "
            "FROM rides r " + JOIN_DRIVER +
            "WHERE r.customer_id=%s AND r.status IN " + ACTIVE +
            " ORDER BY r.id DESC LIMIT 1", (customer_id,))
    
    @staticmethod
    def advance(ride_id, driver_id, from_status, to_status):
        db.execute("UPDATE rides SET status=%s WHERE id=%s AND driver_id=%s AND status=%s",
                (to_status, ride_id, driver_id, from_status))
        row = db.fetch_one("SELECT status FROM rides WHERE id=%s", (ride_id,))
        return row["status"] == to_status

    # ---- driver side ----
    @staticmethod
    def open_requests():
        return db.fetch_all(
            "SELECT r.*, c.full_name AS customer_name FROM rides r "
            "JOIN users c ON c.id=r.customer_id "
            "WHERE r.status='Requested' ORDER BY r.id")

    @staticmethod
    def accept(ride_id, driver_id):
        db.execute("UPDATE rides SET driver_id=%s, status='Accepted' "
                   "WHERE id=%s AND status='Requested'", (driver_id, ride_id))
        row = db.fetch_one("SELECT driver_id FROM rides WHERE id=%s", (ride_id,))
        return bool(row) and row["driver_id"] == driver_id

    @staticmethod
    def set_status(ride_id, status):
        db.execute("UPDATE rides SET status=%s WHERE id=%s", (status, ride_id))

    @staticmethod
    def driver_active(driver_id):
        return db.fetch_one(
            "SELECT r.*, c.full_name AS customer_name FROM rides r "
            "JOIN users c ON c.id=r.customer_id "
            "WHERE r.driver_id=%s AND r.status IN ('Accepted','Started') "
            "ORDER BY r.id DESC LIMIT 1", (driver_id,))

    @staticmethod
    def driver_history(driver_id):
        return db.fetch_all(
            "SELECT r.*, c.full_name AS customer_name, "
            "(SELECT status FROM payments p WHERE p.ride_id=r.id LIMIT 1) AS pay_status "
            "FROM rides r JOIN users c ON c.id=r.customer_id "
            "WHERE r.driver_id=%s ORDER BY r.id DESC", (driver_id,))
