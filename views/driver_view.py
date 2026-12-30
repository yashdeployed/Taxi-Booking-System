# Driver dashboard: Ride Requests, Current Trip, Availability, Trip History.
from tkinter import messagebox
from views.dashboard_base import DashboardBase, MUTED
from views.widgets import heading, button_row, make_table, selected_id, info_label
from models.ride import Ride
from models.driver_model import Driver
from models.payment import Payment
from models.rating import Rating

class DriverPanel(DashboardBase):
    ROLE = "Driver"
    MENU = ["Ride Requests", "Current Trip", "Availability", "Trip History"]
    BANNER_TITLE = "Hello, {name}"
    BANNER_TEXT = "Go online to start receiving ride requests."
    REFRESH_PAGES = ("Ride Requests", "Current Trip")

    def __init__(self, parent, app, user):
        self.rejected = set()      # requests this driver skipped (this session)
        super().__init__(parent, app, user)

    # ---------- Ride Requests (accept / reject) ----------
    def page_ride_requests(self):
        heading(self.content, "Ride requests")
        if not Driver.is_available(self.user["id"]):
            info_label(self.content, "You are offline. Go online in Availability.", fg=MUTED)
        self.requests = [r for r in Ride.open_requests() if r["id"] not in self.rejected]
        rows = [(r["id"], r["customer_name"], r["pickup"], r["dropoff"],
                 f'{float(r["km"]):.1f}', f'{float(r["fare"]):.2f}') for r in self.requests]
        self.req_tree = make_table(self.content, [
            ("Customer", 130), ("Pickup", 150), ("Drop-off", 150),
            ("km", 50), ("Fare", 80)], rows, height=8)
        button_row(self.content, ("Accept", self.accept), ("Reject", self.reject),
                   ("Refresh", lambda: self.show_page("Ride Requests")))

    def accept(self):
        uid = self.user["id"]
        rid = selected_id(self.req_tree)
        if rid is None:
            return messagebox.showinfo("Accept", "Select a request first.")
        if not Driver.is_available(uid):
            return messagebox.showwarning("Offline", "Go online first.")
        if Ride.driver_active(uid):
            return messagebox.showwarning("Busy", "Finish your current trip first.")
        if Ride.accept(rid, uid):
            self.show_page("Current Trip")
        else:
            messagebox.showwarning("Taken", "Another driver took that ride.")
            self.show_page("Ride Requests")

    def reject(self):
        rid = selected_id(self.req_tree)
        if rid is not None:
            self.rejected.add(rid)
            self.show_page("Ride Requests")

    # ---------- Current Trip (start / end + confirm cash) ----------
    def page_current_trip(self):
        uid = self.user["id"]
        heading(self.content, "Current trip")
        ride = Ride.driver_active(uid)
        if ride:
            info_label(self.content, f'Customer: {ride["customer_name"]}')
            info_label(self.content, f'{ride["pickup"]} → {ride["dropoff"]}   '
                       f'Rs. {float(ride["fare"]):.2f}')
            info_label(self.content, f'Status: {ride["status"]}', bold=True)
            if ride["status"] == "Accepted":
                button_row(self.content, ("Start Trip", lambda: self.move(ride["id"], "Started")))
            else:
                button_row(self.content, ("End Trip", lambda: self.move(ride["id"], "Completed")))
        else:
            info_label(self.content, "No active trip.", fg=MUTED)

        heading(self.content, "Cash payments to confirm")
        self.cash = Payment.pending_cash_for_driver(uid)
        rows = [(c["id"], c["customer_name"], f'{float(c["fare"]):.2f}') for c in self.cash]
        self.cash_tree = make_table(self.content, [("Customer", 200), ("Amount", 100)],
                                    rows, height=4)
        button_row(self.content, ("Confirm Cash Received", self.confirm_cash))

    def move(self, ride_id, status):
        prev = "Accepted" if status == "Started" else "Started"
        if not Ride.advance(ride_id, self.user["id"], prev, status):
            messagebox.showwarning("Ride changed", "This ride was cancelled or changed.")
        self.show_page("Current Trip")

        
    def confirm_cash(self):
        rid = selected_id(self.cash_tree)
        if rid is None:
            return messagebox.showinfo("Cash", "Select a payment first.")
        Payment.confirm_cash(rid)
        self.show_page("Current Trip")

    # ---------- Availability ----------
    def page_availability(self):
        uid = self.user["id"]
        online = Driver.is_available(uid)
        vehicle = Driver.get_vehicle(uid)
        avg = Rating.driver_average(uid)
        heading(self.content, "Availability")
        info_label(self.content, f"Status: {'Online' if online else 'Offline'}",
                   bold=True, size=13)
        info_label(self.content, "Vehicle: " + (
            f'{vehicle["model"]} ({vehicle["plate"]})' if vehicle
            else "none assigned – ask an admin"))
        info_label(self.content, f"Your rating: {avg if avg else 'No ratings yet'}")
        button_row(self.content,
                   ("Go Offline" if online else "Go Online", lambda: self.toggle(online, vehicle)))

    def toggle(self, online, vehicle):
        if not online and not vehicle:
            return messagebox.showwarning("No vehicle", "An admin must assign you a vehicle.")
        Driver.set_availability(self.user["id"], not online)
        self.show_page("Availability")

    # ---------- Trip History ----------
    def page_trip_history(self):
        heading(self.content, "Trip history")
        rows = [(t["id"], t["customer_name"], t["pickup"], t["dropoff"],
                 f'{float(t["fare"]):.2f}', t["status"], t["pay_status"] or "Unpaid")
                for t in Ride.driver_history(self.user["id"])]
        make_table(self.content, [("Customer", 120), ("Pickup", 130), ("Drop-off", 130),
                                  ("Fare", 70), ("Status", 90), ("Payment", 80)], rows, height=10)
