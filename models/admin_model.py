# Admin model: users, vehicles and report queries.
from database.db import Database
db = Database()
class AdminModel:
    @staticmethod
    def users():
        return db.fetch_all("SELECT id, full_name, username, role FROM users ORDER BY id")
    @staticmethod
    def delete_user(user_id):
        used = db.fetch_one(
            "SELECT 1 AS x FROM rides WHERE customer_id=%s OR driver_id=%s LIMIT 1",
            (user_id, user_id))
        if used:
            return False
        db.execute("DELETE FROM drivers WHERE user_id=%s", (user_id,))
        db.execute("DELETE FROM users WHERE id=%s AND role <> 'Admin'", (user_id,))
        return True
    @staticmethod
    def drivers():
        return db.fetch_all(
            "SELECT u.id, u.full_name, d.is_available, v.plate FROM drivers d "
            "JOIN users u ON u.id=d.user_id LEFT JOIN vehicles v ON v.id=d.vehicle_id")
    @staticmethod
    def vehicles():
        return db.fetch_all(
            "SELECT v.id, v.plate, v.model, v.vehicle_type, u.full_name AS driver "
            "FROM vehicles v LEFT JOIN drivers d ON d.vehicle_id=v.id "
            "LEFT JOIN users u ON u.id=d.user_id ORDER BY v.id")
    @staticmethod
    def add_vehicle(plate, model, vtype):
        if db.fetch_one("SELECT id FROM vehicles WHERE plate=%s", (plate,)):
            return False, "That plate already exists."
        db.execute("INSERT INTO vehicles (plate, model, vehicle_type) VALUES (%s,%s,%s)",
                   (plate, model, vtype))
        return True, "Vehicle added."
    @staticmethod
    def delete_vehicle(vehicle_id):
        db.execute("UPDATE drivers SET vehicle_id=NULL WHERE vehicle_id=%s", (vehicle_id,))
        db.execute("DELETE FROM vehicles WHERE id=%s", (vehicle_id,))
    @staticmethod
    def assign_vehicle(vehicle_id, driver_user_id):
        db.execute("UPDATE drivers SET vehicle_id=NULL WHERE vehicle_id=%s", (vehicle_id,))
        db.execute("UPDATE drivers SET vehicle_id=%s WHERE user_id=%s",
                   (vehicle_id, driver_user_id))
    @staticmethod
    def report():
        one = lambda sql: list(db.fetch_one(sql).values())[0] or 0
        return {
            "Customers": one("SELECT COUNT(*) FROM users WHERE role='Customer'"),
            "Drivers": one("SELECT COUNT(*) FROM users WHERE role='Driver'"),
            "Vehicles": one("SELECT COUNT(*) FROM vehicles"),
            "Total rides": one("SELECT COUNT(*) FROM rides"),
            "Completed rides": one("SELECT COUNT(*) FROM rides WHERE status='Completed'"),
            "Cancelled rides": one("SELECT COUNT(*) FROM rides WHERE status='Cancelled'"),
            "Revenue (paid)": "Rs. %.2f" % float(
                one("SELECT SUM(amount) FROM payments WHERE status='Paid'")),
            "Average rating": one("SELECT ROUND(AVG(score),1) FROM ratings") or "–",
        }
    @staticmethod
    def top_drivers():
        return db.fetch_all(
            "SELECT u.full_name, COUNT(*) AS trips, SUM(r.fare) AS earned FROM rides r "
            "JOIN users u ON u.id=r.driver_id WHERE r.status='Completed' "
            "GROUP BY u.id ORDER BY trips DESC LIMIT 5")
