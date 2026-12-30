# Admin dashboard: Users, Vehicles, Reports.
from tkinter import Frame, Label, Entry, messagebox
from tkinter import ttk
from views.dashboard_base import DashboardBase, CREAM, TEXT, FONT
from views.widgets import (heading, labeled_entry, button_row, make_table,
                           selected_id, info_label)
from models.admin_model import AdminModel


class AdminPanel(DashboardBase):
    ROLE = "Admin"
    MENU = ["Users", "Vehicles", "Reports"]
    BANNER_TITLE = "Admin: {name}"
    BANNER_TEXT = "Manage users, drivers, vehicles and reports."

    # ---------- Manage Users & Drivers ----------
    def page_users(self):
        heading(self.content, "Users & drivers")
        rows = [(u["id"], u["full_name"], u["username"], u["role"]) for u in AdminModel.users()]
        self.user_tree = make_table(self.content, [("Name", 200), ("Username", 150),
                                                   ("Role", 100)], rows, height=12)
        button_row(self.content, ("Delete Selected", self.delete_user))

    def delete_user(self):
        uid = selected_id(self.user_tree)
        if uid is None:
            return
        if uid == self.user["id"]:
            return messagebox.showwarning("Delete", "You can't delete yourself.")
        if messagebox.askyesno("Delete", "Delete this user? (Admins can't be deleted.)"):
            if not AdminModel.delete_user(uid):
                messagebox.showwarning("Delete", "This user has ride history and can't be deleted.")
            self.show_page("Users")

    # ---------- Manage Vehicles ----------
    def page_vehicles(self):
        heading(self.content, "Vehicles")
        form = Frame(self.content, bg=CREAM)
        form.pack(anchor="w", pady=4)
        self.plate = labeled_entry(form, "Plate", 0, width=16)
        self.model = labeled_entry(form, "Model", 1, width=16)
        Label(form, text="Type", bg=CREAM, fg=TEXT, font=(FONT, 10, "bold")).grid(
            row=2, column=0, sticky="w", pady=4)
        self.vtype = ttk.Combobox(form, values=["Sedan", "SUV", "Hatchback", "Van"],
                                  state="readonly", width=14)
        self.vtype.set("Sedan")
        self.vtype.grid(row=2, column=1, sticky="w")
        button_row(self.content, ("Add Vehicle", self.add_vehicle))

        rows = [(v["id"], v["plate"], v["model"], v["vehicle_type"], v["driver"] or "–")
                for v in AdminModel.vehicles()]
        self.veh_tree = make_table(self.content, [("Plate", 100), ("Model", 140),
                                                  ("Type", 90), ("Driver", 150)], rows, height=4)
        row = Frame(self.content, bg=CREAM)
        row.pack(anchor="w", pady=6)
        self.drivers = AdminModel.drivers()
        self.driver_box = ttk.Combobox(
            row, state="readonly", width=28,
            values=[f'{d["id"]} – {d["full_name"]}' for d in self.drivers])
        self.driver_box.pack(side="left", padx=(0, 8))
        button_row(self.content, ("Assign to Driver", self.assign),
                   ("Delete Vehicle", self.delete_vehicle))

    def add_vehicle(self):
        plate, model = self.plate.get().strip().upper(), self.model.get().strip()
        if not plate or not model:
            return messagebox.showwarning("Vehicle", "Enter plate and model.")
        ok, msg = AdminModel.add_vehicle(plate, model, self.vtype.get())
        (messagebox.showinfo if ok else messagebox.showwarning)("Vehicle", msg)
        self.show_page("Vehicles")

    def assign(self):
        vid, pick = selected_id(self.veh_tree), self.driver_box.get()
        if vid is None or not pick:
            return messagebox.showinfo("Assign", "Select a vehicle and a driver.")
        AdminModel.assign_vehicle(vid, int(pick.split(" – ")[0]))
        self.show_page("Vehicles")

    def delete_vehicle(self):
        vid = selected_id(self.veh_tree)
        if vid is not None and messagebox.askyesno("Delete", "Delete this vehicle?"):
            AdminModel.delete_vehicle(vid)
            self.show_page("Vehicles")

    # ---------- Generate Reports ----------
    def page_reports(self):
        heading(self.content, "Reports")
        for label, value in AdminModel.report().items():
            info_label(self.content, f"{label}: {value}", size=12)
        heading(self.content, "Top drivers")
        rows = [(i, d["full_name"], d["trips"], f'{float(d["earned"]):.2f}')
                for i, d in enumerate(AdminModel.top_drivers())]
        make_table(self.content, [("Driver", 200), ("Trips", 80), ("Earned", 100)],
                   rows, height=5)
