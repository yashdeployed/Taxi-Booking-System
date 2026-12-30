# Customer dashboard: Book a Ride, My Trips, Payments, Profile.
from tkinter import Frame, messagebox, simpledialog
from views.dashboard_base import DashboardBase, CREAM, MUTED
from views.widgets import (heading, labeled_entry, button_row, make_table,
                           selected_id, info_label, action_button)
from models.ride import Ride
from models.driver_model import Driver
from models.payment import Payment
from models.rating import Rating
from utils.fare import calculate_fare

MIN_PER_KM = 3   # estimated trip time

class CustomerDashboard(DashboardBase):
    ROLE = "Customer"
    MENU = ["Book a Ride", "My Trips", "Payments", "Profile"]
    BANNER_TITLE = "Hello, {name}"
    BANNER_TEXT = "Where would you like to go today?"
    REFRESH_PAGES = ("My Trips",)

    # ---------- Book a Ride ----------
    def page_book_a_ride(self):
        heading(self.content, "Book a ride", "Enter your trip, check the fare, then book.")
        form = Frame(self.content, bg=CREAM)
        form.pack(anchor="w", pady=8)
        self.pickup = labeled_entry(form, "Pickup", 0)
        self.drop = labeled_entry(form, "Drop-off", 1)
        self.km = labeled_entry(form, "Distance (km)", 2, width=10)
        self.fare_label = info_label(self.content, "Fare: –", bold=True, size=13)
        button_row(self.content, ("Calculate Fare", self.preview_fare),
                   ("Book Ride", self.book_ride))

        heading(self.content, "Nearby taxis")
        rows = [(i, d["full_name"], f'{d["model"]} ({d["plate"]})', d["vehicle_type"],
                 d["rating"] or "New") for i, d in enumerate(Driver.nearby())]
        make_table(self.content, [("Driver", 160), ("Vehicle", 200), ("Type", 90),
                                  ("Rating", 70)], rows, height=4)
        if not rows:
            info_label(self.content, "No taxis are available right now.", fg=MUTED)

    def _read_trip(self):
        pickup, drop = self.pickup.get().strip(), self.drop.get().strip()
        try:
            km = float(self.km.get())
            assert km > 0
        except (ValueError, AssertionError):
            messagebox.showwarning("Distance", "Enter a distance in km greater than 0.")
            return None
        if not pickup or not drop:
            messagebox.showwarning("Missing details", "Enter pickup and drop-off.")
            return None
        minutes = round(km * MIN_PER_KM)
        return pickup, drop, km, minutes, calculate_fare(km, minutes)

    def preview_fare(self):
        trip = self._read_trip()
        if trip:
            self.fare_label.config(text=f"Fare: Rs. {trip[4]:.2f}  (~{trip[3]} min)")

    def book_ride(self):
        trip = self._read_trip()
        if not trip:
            return
        if Ride.active(self.user["id"]):
            messagebox.showwarning("Active ride", "You already have an active ride.")
            return
        pickup, drop, km, minutes, fare = trip
        Ride.create(self.user["id"], pickup, drop, fare, km, minutes)
        messagebox.showinfo("Booked", f"Ride requested. Fare: Rs. {fare:.2f}")
        self.show_page("My Trips")

    # ---------- My Trips (track + history + cancel + rate) ----------
    def page_my_trips(self):
        heading(self.content, "Current ride")
        ride = Ride.active(self.user["id"])
        if ride:
            driver = ride["driver_name"] or "waiting for a driver…"
            car = f' – {ride["model"]} ({ride["plate"]})' if ride.get("plate") else ""
            info_label(self.content, f'{ride["pickup"]} → {ride["dropoff"]}   '
                       f'Rs. {float(ride["fare"]):.2f}')
            info_label(self.content, f'Status: {ride["status"]}   Driver: {driver}{car}',
                       bold=True)
            button_row(self.content, ("Refresh", lambda: self.show_page("My Trips")),
                       ("Cancel Booking", lambda: self.cancel(ride["id"])))
        else:
            info_label(self.content, "No active ride.", fg=MUTED)
            button_row(self.content, ("Refresh", lambda: self.show_page("My Trips")))

        heading(self.content, "Ride history")
        self.trips = Ride.history(self.user["id"])
        rows = [(t["id"], t["pickup"], t["dropoff"], f'{float(t["fare"]):.2f}', t["status"],
                 t["driver_name"] or "–", t["pay_status"] or "Unpaid") for t in self.trips]
        self.trip_tree = make_table(self.content, [
            ("Pickup", 140), ("Drop-off", 140), ("Fare", 70), ("Status", 90),
            ("Driver", 130), ("Payment", 80)], rows, height=6)
        button_row(self.content, ("Rate Driver", self.rate_driver))

    def cancel(self, ride_id):
        if messagebox.askyesno("Cancel", "Cancel this booking?"):
            Ride.cancel(ride_id)
            self.show_page("My Trips")

    def rate_driver(self):
        rid = selected_id(self.trip_tree)
        trip = next((t for t in self.trips if t["id"] == rid), None)
        if not trip or trip["status"] != "Completed":
            messagebox.showinfo("Rate", "Select a completed ride first.")
            return
        if trip["rated"]:
            messagebox.showinfo("Rate", "You already rated this ride.")
            return
        score = simpledialog.askinteger("Rate driver", "Score (1-5):",
                                        minvalue=1, maxvalue=5, parent=self)
        if score:
            comment = simpledialog.askstring("Comment", "Comment (optional):",
                                             parent=self) or ""
            Rating.save(rid, score, comment)
            self.show_page("My Trips")

    # ---------- Payments ----------
    def page_payments(self):
        uid = self.user["id"]
        heading(self.content, "Payments")
        self.balance_label = info_label(
            self.content, f"Wallet balance: Rs. {Payment.balance(uid):.2f}", bold=True)
        top = Frame(self.content, bg=CREAM)
        top.pack(anchor="w")
        self.topup = labeled_entry(top, "Top up (Rs.)", 0, width=12)
        action_button(top, "Add Money", self.top_up).grid(row=0, column=2, padx=10)

        heading(self.content, "Unpaid rides")
        self.unpaid = Payment.unpaid_rides(uid)
        rows = [(r["id"], r["pickup"], r["dropoff"], f'{float(r["fare"]):.2f}')
                for r in self.unpaid]
        self.unpaid_tree = make_table(self.content, [("Pickup", 180), ("Drop-off", 180),
                                                     ("Fare", 80)], rows, height=3)
        button_row(self.content, ("Pay by Wallet", lambda: self.pay("wallet")),
                   ("Pay by Cash", lambda: self.pay("cash")))

        heading(self.content, "Payment history")
        rows = [(i, p["ride_id"], p["method"], f'{float(p["amount"]):.2f}', p["status"])
                for i, p in enumerate(Payment.history(uid))]
        make_table(self.content, [("Ride #", 70), ("Method", 90), ("Amount", 90),
                                  ("Status", 90)], rows, height=3)

    def top_up(self):
        try:
            amount = float(self.topup.get())
            assert amount > 0
        except (ValueError, AssertionError):
            messagebox.showwarning("Amount", "Enter an amount greater than 0.")
            return
        Payment.top_up(self.user["id"], amount)
        self.show_page("Payments")

    def pay(self, method):
        rid = selected_id(self.unpaid_tree)
        ride = next((r for r in self.unpaid if r["id"] == rid), None)
        if not ride:
            messagebox.showinfo("Pay", "Select an unpaid ride first.")
            return
        fare = float(ride["fare"])
        if method == "wallet":
            ok, msg = Payment.pay_by_wallet(self.user["id"], rid, fare)
        else:
            ok, msg = Payment.pay_by_cash(rid, fare)
        (messagebox.showinfo if ok else messagebox.showwarning)("Payment", msg)
        self.show_page("Payments")

    # ---------- Profile ----------
    def page_profile(self):
        heading(self.content, "Profile")
        info_label(self.content, f'Name: {self.user["full_name"]}')
        info_label(self.content, f'Username: {self.user["username"]}')
        info_label(self.content, f'Role: {self.ROLE}')
        info_label(self.content, f"Wallet: Rs. {Payment.balance(self.user['id']):.2f}")
