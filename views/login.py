# Login and Register cards. Both are Frames that App switches between.
from tkinter import Frame, Label, Entry, Button, Checkbutton, Radiobutton, StringVar, BooleanVar, messagebox
from models.user import User

class LoginPage(Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="grey", width=350, height=530)
        self.pack_propagate(False)
        self.app = app
        self.selected_role = StringVar(value="Customer")
        self.remember = BooleanVar()
        self.tab_buttons = {}
        self._build()
        self.select_role("Customer")

    def _build(self):
        Label(self, text="Welcome back", bg="grey", fg="black",
              font=("Helvetica", 28, "bold")).pack(anchor="w", padx=25, pady=(40, 0))
        Label(self, text="Sign in to book or accept rides.", bg="grey", fg="white",
              font=("Helvetica", 11, "bold")).pack(anchor="w", padx=25, pady=(2, 20))

        # Role tabs
        tabs = Frame(self, bg="grey")
        tabs.pack(fill="x", padx=25, pady=(0, 10))
        for i, role in enumerate(("Customer", "Driver", "Admin")):
            btn = Button(tabs, text=role, fg="black", relief="flat", bd=0, cursor="hand2",
                         font=("Helvetica", 11, "bold"),
                         command=lambda r=role: self.select_role(r))
            btn.grid(row=0, column=i, sticky="ew", padx=3, ipady=6)
            tabs.columnconfigure(i, weight=1, uniform="tab")
            self.tab_buttons[role] = btn

        self.username_entry = self._field("Username")
        self.password_entry = self._field("Password", show="•")

        # Remember me / Forgot password
        row = Frame(self, bg="grey")
        row.pack(fill="x", padx=25, pady=(12, 0))
        Checkbutton(row, text="Remember me", variable=self.remember, bg="grey",
                    activebackground="grey", fg="black", bd=0, highlightthickness=0,
                    font=("Helvetica", 10)).pack(side="left")
        forgot = Label(row, text="Forgot password?", bg="grey", fg="black",
                       font=("Helvetica", 10, "underline"), cursor="hand2")
        forgot.pack(side="right")
        forgot.bind("<Button-1>", lambda e: messagebox.showinfo(
            "Forgot password", "Password reset will be added later."))

        # Login button
        Button(self, text="Login", command=self.login, bg="#F5B800", fg="black",
               activebackground="#DDA600", relief="flat", bd=0, cursor="hand2",
               font=("Helvetica", 13, "bold")).pack(fill="x", padx=25, pady=(20, 0), ipady=8)

        # Create account link
        row2 = Frame(self, bg="grey")
        row2.pack(pady=(18, 0))
        Label(row2, text="New here?", bg="grey", fg="white",
              font=("Helvetica", 10)).pack(side="left")
        reg = Label(row2, text=" Create an account", bg="grey", fg="black",
                    font=("Helvetica", 10, "bold underline"), cursor="hand2")
        reg.pack(side="left")
        reg.bind("<Button-1>", lambda e: self.app.show_register())

    def _field(self, text, show=""):
        Label(self, text=text, bg="grey", fg="black",
              font=("Helvetica", 11, "bold")).pack(anchor="w", padx=25, pady=(10, 3))
        entry = Entry(self, font=("Helvetica", 12), bg="white", fg="black",
                      bd=0, relief="flat", show=show)
        entry.pack(fill="x", padx=25, ipady=8)
        return entry

    def select_role(self, role):
        self.selected_role.set(role)
        for name, btn in self.tab_buttons.items():
            btn.config(bg="#F5B800" if name == role else "white")

    def submit(self):
        self.login()

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        if not username or not password:
            messagebox.showwarning("Missing details", "Please enter username and password.")
            return
       
        user = User.login(username, password, self.selected_role.get())
        if user is None:
            messagebox.showerror("Login failed", "Invalid username, password or role.")
            return
        self.clear()
        self.app.start_session(user)

    def clear(self):
        self.password_entry.delete(0, "end")
        if not self.remember.get():
            self.username_entry.delete(0, "end")
            self.selected_role.set("Customer")
        
class RegisterPage(Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="grey", width=350, height=530)
        self.pack_propagate(False)
        self.app = app
        self.role = StringVar(value="Customer")
        self._build()

    def _build(self):
        Label(self, text="Create account", bg="grey", fg="black",
              font=("Helvetica", 28, "bold")).pack(anchor="w", padx=25, pady=(30, 0))
        Label(self, text="Join RouteX in a minute.", bg="grey", fg="white",
              font=("Helvetica", 11, "bold")).pack(anchor="w", padx=25, pady=(2, 10))

        self.name_entry = self._field("Full Name")
        self.username_entry = self._field("Username")
        self.password_entry = self._field("Password", show="•")
        self.confirm_entry = self._field("Confirm Password", show="•")

        # Customer or Driver only. Admins are never self-registered.
        role_row = Frame(self, bg="grey")
        role_row.pack(fill="x", padx=25, pady=(12, 0))
        Label(role_row, text="Register as:", bg="grey", fg="black",
              font=("Helvetica", 10, "bold")).pack(side="left")
        for r in ("Customer", "Driver"):
            Radiobutton(role_row, text=r, variable=self.role, value=r, bg="grey",
                        activebackground="grey", fg="black", selectcolor="white",
                        bd=0, highlightthickness=0,
                        font=("Helvetica", 10)).pack(side="left", padx=(10, 0))

        Button(self, text="Register", command=self.submit, bg="#F5B800", fg="black",
               activebackground="#DDA600", relief="flat", bd=0, cursor="hand2",
               font=("Helvetica", 13, "bold")).pack(fill="x", padx=25, pady=(20, 0), ipady=8)

        back = Label(self, text="← Back to login", bg="grey", fg="black",
                     font=("Helvetica", 10, "bold underline"), cursor="hand2")
        back.pack(side="bottom", pady=20)
        back.bind("<Button-1>", lambda e: self.app.show_login())

    def _field(self, text, show=""):
        Label(self, text=text, bg="grey", fg="black",
              font=("Helvetica", 10, "bold")).pack(anchor="w", padx=25, pady=(8, 2))
        entry = Entry(self, font=("Helvetica", 11), bg="white", fg="black",
                      bd=0, relief="flat", show=show)
        entry.pack(fill="x", padx=25, ipady=6)
        return entry
    
    def clear(self):
        for entry in (self.name_entry, self.username_entry,
                      self.password_entry, self.confirm_entry):
            entry.delete(0, "end")
        self.role.set("Customer")

    

    def submit(self):
        name = self.name_entry.get().strip()
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()

        if not all([name, username, password, confirm]):
            messagebox.showwarning("Missing details", "Please fill in every field.")
            return
        if len(username) < 4:
            messagebox.showwarning("Username", "Username must be at least 4 characters.")
            return
        if len(password) < 6:
            messagebox.showwarning("Password", "Password must be at least 6 characters.")
            return
        if password != confirm:
            messagebox.showwarning("Password", "Passwords do not match.")
            return
        ok, message = User.register(name, username, password, self.role.get())
        if ok:
            messagebox.showinfo("Register", message)
            self.clear()
            self.app.show_login()
        else:
            messagebox.showwarning("Register", message)
