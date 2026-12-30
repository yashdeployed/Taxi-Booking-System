# App: owns the window, draws the shared background and card,
# and switches between screens.
import os
from tkinter import Tk, Canvas
from PIL import Image, ImageTk, ImageDraw
from views.dashboard_base import WIN_W, WIN_H
from views.login import LoginPage, RegisterPage
from views.customer import CustomerDashboard
from views.driver_view import DriverPanel
from views.admin import AdminPanel

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class App:
    def __init__(self):
        self.window = Tk()
        self.window.title("RouteX – Taxi Booking System")
        self.window.geometry("1000x600")
        self.window.resizable(False, False)
        self.window.config(background="gray")

        self.canvas = Canvas(self.window, width=1000, height=600)
        self.canvas.pack(fill="both", expand=True)
        self._draw_background()
        self._draw_card()
        self._draw_title()

        # Screens that stay alive: login and register
        self.login_page = LoginPage(self.window, self)
        self.register_page = RegisterPage(self.window, self)
        self.current = None

        self.window.bind("<Return>", self._on_enter)
        self.show_login()

    # ---------- drawing ----------
    def _draw_background(self):
        path = os.path.join(BASE_DIR, "Images", "Login_Image.jpg")
        image = Image.open(path).resize((1000, 600))
        self.bg_photo = ImageTk.PhotoImage(image)
        self.canvas.create_image(0, 0, image=self.bg_photo, anchor="nw")

    def _draw_card(self):
        scale = 4
        card = Image.new("RGBA", (380 * scale, 560 * scale), (0, 0, 0, 0))
        ImageDraw.Draw(card).rounded_rectangle(
            (0, 0, 380 * scale - 1, 560 * scale - 1),
            radius=25 * scale, fill="grey")
        card = card.resize((380, 560), Image.LANCZOS)
        self.card_photo = ImageTk.PhotoImage(card)   # keep a reference
        self.canvas.create_image(20, 20, image=self.card_photo, anchor="nw")

    def _draw_title(self):
        self.canvas.create_text(690, 60, text="RouteX", anchor="w",
                                font=("Helvetica", 45, "bold"), fill="#F7F5F5")
        self.canvas.create_text(690, 105, text="Smart Ride Booking", anchor="w",
                                font=("Helvetica", 16, "italic", "bold"), fill="#BDA55A")

    # ---------- screen switching ----------
    def resize(self, w, h):
        x = (self.window.winfo_screenwidth() - w) // 2
        y = (self.window.winfo_screenheight() - h) // 2
        self.window.geometry(f"{w}x{h}+{x}+{y}")

    def show(self, screen, full=False):
        if self.current is not None:
            if self.current in (self.login_page, self.register_page):
                self.current.place_forget()
            else:
                self.current.destroy()      # dashboards are rebuilt on every login
        if full:
            self.resize(WIN_W, WIN_H)
            screen.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            self.resize(1000, 600)
            screen.place(x=35, y=35)
        self.current = screen

    def show_login(self):
        self.login_page.clear()
        self.show(self.login_page)

        
    def show_register(self):
        self.register_page.clear()
        self.show(self.register_page)

    def start_session(self, user):
        role = user["role"]
        if role == "Customer":
            self.show(CustomerDashboard(self.window, self, user), full=True)
        elif role == "Driver":
            self.show(DriverPanel(self.window, self, user), full=True)
        else:
            self.show(AdminPanel(self.window, self, user), full=True)

            
    # ---------- helpers ----------
    def _on_enter(self, event):
        # Enter key runs the current screen's submit()
        if hasattr(self.current, "submit"):
            self.current.submit()

    def run(self):
        self.window.mainloop()
