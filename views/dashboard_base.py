# DashboardBase: sidebar + banner + content area.
# Customer, Driver and Admin dashboards all inherit from this.
from tkinter import Frame, Label, Button, Canvas
from tkinter import ttk
from PIL import Image, ImageTk
import os

# window and layout sizes
WIN_W, WIN_H = 1200, 720
SIDEBAR_W = 230
PAD = 28
BANNER_W = WIN_W - SIDEBAR_W - 2 * PAD
BANNER_H = 130

# colours and font
DARK = "#161B26"
BANNER = "#20242F"
YELLOW = "#F5B800"
CREAM = "#FFFDF0"
MUTED = "#6B7280"
TEXT = "#20242F"
FONT = "Helvetica"


def round_rect(canvas, x1, y1, x2, y2, r=20, **kw):
    """Draws a rounded rectangle as a smooth polygon."""
    points = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
              x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
              x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return canvas.create_polygon(points, smooth=True, **kw)


def draw_taxi_scene(c, ox, oy, s=0.5):
    """Draws the taxi + city picture. ox, oy = position, s = size."""
    def p(*pts):
        return [(ox if i % 2 == 0 else oy) + v * s for i, v in enumerate(pts)]

    c.create_oval(*p(280, 40, 318, 78), fill="#F9E4A8", outline="")
    for x1, y1, x2, y2 in [(10, 110, 50, 225), (55, 70, 100, 225),
                           (105, 140, 150, 225), (210, 100, 250, 225),
                           (255, 150, 295, 225), (300, 120, 345, 225)]:
        c.create_rectangle(*p(x1, y1, x2, y2), fill="#2D3340", outline="")
        for wy in range(y1 + 14, y1 + 60, 28):
            c.create_rectangle(*p(x1 + 10, wy, x1 + 16, wy + 6), fill="#D9A400", outline="")
    c.create_rectangle(*p(0, 225, 400, 260), fill="#171A22", outline="")
    c.create_polygon(*p(60, 200, 60, 175, 100, 165, 125, 140, 190, 140,
                        215, 165, 250, 175, 250, 200), fill=YELLOW, outline="")
    c.create_polygon(*p(130, 145, 155, 145, 155, 165, 112, 165), fill="#BFD9F2", outline="")
    c.create_polygon(*p(160, 145, 187, 145, 207, 165, 160, 165), fill="#BFD9F2", outline="")
    for wx in (90, 190):
        c.create_oval(*p(wx, 190, wx + 30, 220), fill="#1A1D25", outline="")
        c.create_oval(*p(wx + 8, 198, wx + 22, 212), fill="#9CA3AF", outline="")


class DashboardBase(Frame):
    ROLE = ""            # child sets: "Customer", "Driver" or "Admin"
    MENU = []            # child sets: list of page names
    BANNER_TITLE = ""    # child sets: e.g. "Hello, {name}"
    BANNER_TEXT = ""     # child sets: line under the title
    REFRESH_PAGES = ()   # child sets: pages that reload themselves automatically
    REFRESH_MS = 4000    # how often (milliseconds)

    def __init__(self, parent, app, user):
        super().__init__(parent, bg=CREAM)
        self.app = app
        self.user = user                 # dict from User.login
        self.menu_buttons = {}
        self.current_page = None
        self._refresh_job = None
        self._build_sidebar()
        self._build_main()
        self.show_page(self.MENU[0])
        self._schedule_refresh()

    # ---------- sidebar ----------
    def _build_sidebar(self):
        sidebar = Frame(self, bg=DARK, width=SIDEBAR_W)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        Label(sidebar, text="RouteX", bg=DARK, fg=YELLOW,
              font=(FONT, 24, "bold")).pack(anchor="w", padx=25, pady=(30, 25))

        for name in self.MENU:
            btn = self._menu_button(sidebar, name, lambda n=name: self.show_page(n))
            btn.pack(fill="x", padx=14, pady=3, ipady=9)
            self.menu_buttons[name] = btn

        # bottom of the sidebar: Logout first (lowest), then the user box above it
        self._menu_button(sidebar, "Logout", self.app.show_login).pack(
            side="bottom", fill="x", padx=14, pady=(0, 20), ipady=9)
        self._build_user_box(sidebar)

    def _menu_button(self, parent, name, command):
        return Button(parent, text=f"▪   {name}", anchor="w", bg=DARK, fg="#D1D5DB",
                      activebackground=YELLOW, activeforeground="black",
                      relief="flat", bd=0, cursor="hand2", padx=20,
                      font=(FONT, 12, "bold"), command=command)

    def _build_user_box(self, sidebar):
        box = Frame(sidebar, bg=DARK)
        box.pack(side="bottom", fill="x", padx=20, pady=(0, 10))
        Frame(box, bg="#2D3340", height=1).pack(fill="x", pady=(0, 14))

        avatar = Canvas(box, width=44, height=44, bg=DARK, highlightthickness=0)
        avatar.create_oval(2, 2, 42, 42, fill=YELLOW, outline="")
        avatar.create_text(22, 22, text=self._initials(), fill="black",
                           font=(FONT, 12, "bold"))
        avatar.pack(side="left")

        info = Frame(box, bg=DARK)
        info.pack(side="left", padx=12)
        Label(info, text=self.user["full_name"], bg=DARK, fg="white",
              font=(FONT, 11, "bold")).pack(anchor="w")
        Label(info, text=self.ROLE, bg=DARK, fg="#9CA3AF",
              font=(FONT, 10)).pack(anchor="w")

    def _initials(self):
        words = self.user["full_name"].split()
        return "".join(w[0] for w in words[:2]).upper()

    # ---------- banner + content ----------
    def _build_main(self):
        main = Frame(self, bg=CREAM)
        main.pack(side="right", fill="both", expand=True)

        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        image = Image.open(os.path.join(base, "Images", "banner.png"))
        self.banner_photo = ImageTk.PhotoImage(image)    # keep a reference

        banner = Canvas(main, width=BANNER_W, height=BANNER_H, bg=CREAM,
                        highlightthickness=0)
        banner.pack(padx=PAD, pady=(PAD, 0))
        banner.create_image(0, 0, image=self.banner_photo, anchor="nw")
        banner.create_text(36, 48, anchor="w", fill="white", font=(FONT, 22, "bold"),
                           text=self.BANNER_TITLE.format(name=self.user["full_name"]))
        banner.create_text(36, 86, anchor="w", fill="#D1D5DB", font=(FONT, 12),
                           text=self.BANNER_TEXT)
        self.content = Frame(main, bg=CREAM)
        self.content.pack(fill="both", expand=True, padx=PAD, pady=PAD)

    # ---------- page switching ----------
    def show_page(self, name):
        self.current_page = name
        for n, btn in self.menu_buttons.items():
            selected = (n == name)
            btn.config(bg=YELLOW if selected else DARK,
                       fg="black" if selected else "#D1D5DB")

        for widget in self.content.winfo_children():
            widget.destroy()

        # "Book a Ride" -> looks for a method called page_book_a_ride
        method = getattr(self, "page_" + name.lower().replace(" ", "_"), None)
        if method:
            method()
        else:
            Label(self.content, text=f"{name} – coming soon", bg=CREAM, fg=MUTED,
                  font=(FONT, 14)).pack(anchor="w")

    # ---------- auto refresh (live updates between roles) ----------
    def _schedule_refresh(self):
        self._refresh_job = self.after(self.REFRESH_MS, self._auto_refresh)

    def _trees(self):
        return [w for w in self.content.winfo_children() if isinstance(w, ttk.Treeview)]

    def _auto_refresh(self):
        if self.current_page in self.REFRESH_PAGES:
            saved = [t.selection() for t in self._trees()]   # keep the user's selection
            self.show_page(self.current_page)
            for tree, sel in zip(self._trees(), saved):
                for iid in sel:
                    if tree.exists(iid):
                        tree.selection_set(iid)
        self._schedule_refresh()

    def destroy(self):
        if self._refresh_job:
            self.after_cancel(self._refresh_job)
        super().destroy()