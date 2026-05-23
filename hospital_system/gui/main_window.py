import tkinter as tk
from tkinter import ttk
from database.connection import close_connection

# Sidebar colours
SIDEBAR_BG   = "#1C2833"
SIDEBAR_FG   = "#AEB6BF"
SIDEBAR_ACT  = "#1ABC9C"
HEADER_BG    = "#17202A"


class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._active_btn = None
        self._build_layout()
        self.show_section("patients")   # default view

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_layout(self):
        # Left sidebar
        self.sidebar = tk.Frame(self.root, width=210, bg=SIDEBAR_BG)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # App title
        tk.Label(self.sidebar, text="🏥  Hospital System",
                 bg=HEADER_BG, fg="white",
                 font=("Arial", 12, "bold"),
                 pady=18, padx=10, anchor="w").pack(fill="x")

        # Navigation items
        nav = [
            ("👤  Patients",      "patients"),
            ("🩺  Doctors",       "doctors"),
            ("📅  Appointments",  "appointments"),
            ("💊  Prescriptions", "prescriptions"),
            ("🔬  Radiology",     "radiology"),
            ("💳  Payments",      "payments"),
            ("🏢  Departments",   "departments"),
            ("📊  Reports",       "reports"),
        ]
        self._nav_btns = {}
        for label, key in nav:
            btn = tk.Button(
                self.sidebar, text=label,
                command=lambda k=key: self.show_section(k),
                bg=SIDEBAR_BG, fg=SIDEBAR_FG,
                activebackground=SIDEBAR_ACT, activeforeground="white",
                bd=0, pady=11, padx=16, anchor="w",
                font=("Arial", 10), cursor="hand2",
                relief="flat"
            )
            btn.pack(fill="x")
            self._nav_btns[key] = btn

        # Version label at bottom
        tk.Label(self.sidebar, text="v1.0  |  Project DB",
                 bg=SIDEBAR_BG, fg="#566573",
                 font=("Arial", 8)).pack(side="bottom", pady=8)

        # Right content area
        self.content = tk.Frame(self.root, bg="#F0F3F4")
        self.content.pack(side="right", fill="both", expand=True)

    # ── Section switching ──────────────────────────────────────────────────────

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _highlight_btn(self, key):
        if self._active_btn:
            self._active_btn.config(bg=SIDEBAR_BG, fg=SIDEBAR_FG)
        btn = self._nav_btns.get(key)
        if btn:
            btn.config(bg=SIDEBAR_ACT, fg="white")
            self._active_btn = btn

    def show_section(self, key):
        self._clear_content()
        self._highlight_btn(key)

        # Section header bar
        labels = {
            "patients":      "Patient Management",
            "doctors":       "Doctor Management",
            "appointments":  "Appointment Booking",
            "prescriptions": "Prescriptions",
            "radiology":     "Radiology & Reports",
            "payments":      "Payments",
            "departments":   "Departments & Nurses",
            "reports":       "Analytics & Reports",
        }
        header = tk.Frame(self.content, bg="#2C3E50", height=44)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text=labels.get(key, ""),
                 bg="#2C3E50", fg="white",
                 font=("Arial", 12, "bold"),
                 padx=16).pack(side="left", fill="y")

        # Load the correct module
        try:
            if key == "patients":
                from gui.patients import PatientWindow
                PatientWindow(self.content)
            elif key == "doctors":
                from gui.doctors import DoctorWindow
                DoctorWindow(self.content)
            elif key == "appointments":
                from gui.appointments import AppointmentWindow
                AppointmentWindow(self.content)
            elif key == "prescriptions":
                from gui.prescriptions import PrescriptionWindow
                PrescriptionWindow(self.content)
            elif key == "radiology":
                from gui.radiology import RadiologyWindow
                RadiologyWindow(self.content)
            elif key == "payments":
                from gui.payments import PaymentWindow
                PaymentWindow(self.content)
            elif key == "departments":
                from gui.departments import DepartmentWindow
                DepartmentWindow(self.content)
            elif key == "reports":
                from gui.reports import ReportWindow
                ReportWindow(self.content)
        except Exception as e:
            tk.Label(self.content,
                     text=f"Error loading section:\n{e}",
                     fg="red", bg="#F0F3F4",
                     font=("Arial", 11)).pack(pady=40)

    def _on_close(self):
        close_connection()
        self.root.destroy()