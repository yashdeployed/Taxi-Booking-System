# Payment model: Wallet and Cash payments.
from database.db import Database
db = Database()

class Payment:
    @staticmethod
    def balance(customer_id):
        row = db.fetch_one("SELECT wallet_balance FROM users WHERE id=%s", (customer_id,))
        return float(row["wallet_balance"]) if row else 0.0
    @staticmethod
    def top_up(customer_id, amount):
        db.execute("UPDATE users SET wallet_balance = wallet_balance + %s WHERE id=%s",
                   (amount, customer_id))
    @staticmethod
    def pay_by_wallet(customer_id, ride_id, amount):
        if Payment.balance(customer_id) < amount:
            return False, "Not enough wallet balance. Top up first."
        db.execute("UPDATE users SET wallet_balance = wallet_balance - %s WHERE id=%s",
                   (amount, customer_id))
        db.execute("INSERT INTO payments (ride_id, method, amount, status) "
                   "VALUES (%s,'Wallet',%s,'Paid')", (ride_id, amount))
        return True, "Paid from wallet."
    @staticmethod
    def pay_by_cash(ride_id, amount):
        db.execute("INSERT INTO payments (ride_id, method, amount, status) "
                   "VALUES (%s,'Cash',%s,'Pending')", (ride_id, amount))
        return True, "Pay the driver in cash. They will confirm it."
    @staticmethod
    def confirm_cash(ride_id):
        db.execute("UPDATE payments SET status='Paid' WHERE ride_id=%s AND method='Cash'",
                   (ride_id,))
    @staticmethod
    def unpaid_rides(customer_id):
        return db.fetch_all(
            "SELECT r.id, r.pickup, r.dropoff, r.fare FROM rides r "
            "LEFT JOIN payments p ON p.ride_id=r.id "
            "WHERE r.customer_id=%s AND r.status='Completed' AND p.id IS NULL "
            "ORDER BY r.id DESC", (customer_id,))

    @staticmethod
    def history(customer_id):
        return db.fetch_all(
            "SELECT p.ride_id, p.method, p.amount, p.status, p.created_at "
            "FROM payments p JOIN rides r ON r.id=p.ride_id "
            "WHERE r.customer_id=%s ORDER BY p.id DESC", (customer_id,))

    @staticmethod
    def pending_cash_for_driver(driver_id):
        return db.fetch_all(
            "SELECT r.id, r.fare, c.full_name AS customer_name FROM payments p "
            "JOIN rides r ON r.id=p.ride_id JOIN users c ON c.id=r.customer_id "
            "WHERE r.driver_id=%s AND p.method='Cash' AND p.status='Pending'",
            (driver_id,))
