# Small helpers shared by the dashboards.
from tkinter import Frame, Label, Button, Entry
from tkinter import ttk
from views.dashboard_base import CREAM, YELLOW, MUTED, TEXT, FONT

def heading(parent, text, sub=""):
    Label(parent, text=text, bg=CREAM, fg=TEXT, font=(FONT, 16, "bold")).pack(anchor="w")
    if sub:
        Label(parent, text=sub, bg=CREAM, fg=MUTED, font=(FONT, 10)).pack(anchor="w")

def action_button(parent, text, command):
    return Button(parent, text=text, command=command, bg=YELLOW, fg="black",
                  activebackground="#DDA600", relief="flat", bd=0, cursor="hand2",
                  font=(FONT, 11, "bold"), padx=14, pady=6)

def labeled_entry(parent, label, row, width=28):
    Label(parent, text=label, bg=CREAM, fg=TEXT,
          font=(FONT, 10, "bold")).grid(row=row, column=0, sticky="w", pady=4, padx=(0, 12))
    entry = Entry(parent, width=width, font=(FONT, 11), relief="solid", bd=1)
    entry.grid(row=row, column=1, sticky="w", pady=4)
    return entry

def button_row(parent, *buttons):
    """buttons = (text, command) pairs."""
    row = Frame(parent, bg=CREAM)
    row.pack(anchor="w", pady=8)
    for text, cmd in buttons:
        action_button(row, text, cmd).pack(side="left", padx=(0, 8))
    return row

def make_table(parent, columns, rows, height=7):
    """columns = [(title, width)], rows = [(id, v1, v2, ...)]. First value is the row id."""
    tree = ttk.Treeview(parent, columns=[c for c, _ in columns], show="headings",
                        height=height, selectmode="browse")
    for title, width in columns:
        tree.heading(title, text=title)
        tree.column(title, width=width, anchor="w")
    for r in rows:
        tree.insert("", "end", iid=str(r[0]), values=r[1:])
    tree.pack(fill="x", pady=(6, 0))
    return tree

def selected_id(tree):
    sel = tree.selection()
    return int(sel[0]) if sel else None

def info_label(parent, text, fg=TEXT, size=11, bold=False):
    lab = Label(parent, text=text, bg=CREAM, fg=fg,
                font=(FONT, size, "bold" if bold else "normal"), justify="left")
    lab.pack(anchor="w", pady=2)
    return lab
