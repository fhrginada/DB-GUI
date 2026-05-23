import tkinter as tk
from tkinter import ttk, messagebox
from database.queries import (
    get_all_scans, add_scan, dropdown_patients, dropdown_doctors,
    dropdown_rooms
)
from utils.validators import validate_date, clean


class RadiologyWindow:
    def __init__(self, parent):
        self.parent = parent
        self.selected_id = None
        self._build_ui()
        self._load_data()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Form ──────────────────────────────────────────────────────────────
        form = tk.LabelFrame(self.parent, text=" Radiology Scan Information ",
                             padx=10, pady=8, bg="#F0F3F4",
                             font=("Arial", 9, "bold"))
        form.pack(fill="x", padx=12, pady=(8,4))

        # Patient dropdown
        tk.Label(form, text="Patient:", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=0, column=0, sticky="e", padx=(8,4), pady=5)
        self.patient_var = tk.StringVar()
        self.patient_map = {}
        self.patient_cb = ttk.Combobox(form, textvariable=self.patient_var,
                                        width=28, state="readonly")
        self.patient_cb.grid(row=0, column=1, sticky="w", padx=(0,12), pady=5)
        self._refresh_patient_dropdown()

        # Doctor dropdown
        tk.Label(form, text="Doctor:", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=0, column=2, sticky="e", padx=(8,4), pady=5)
        self.doctor_var = tk.StringVar()
        self.doctor_map = {}
        self.doctor_cb = ttk.Combobox(form, textvariable=self.doctor_var,
                                       width=28, state="readonly")
        self.doctor_cb.grid(row=0, column=3, sticky="w", padx=(0,12), pady=5)
        self._refresh_doctor_dropdown()

        # Scan Type
        tk.Label(form, text="Scan Type:", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=1, column=0, sticky="e", padx=(8,4), pady=5)
        self.scan_type_var = tk.StringVar()
        scan_type_cb = ttk.Combobox(form, textvariable=self.scan_type_var,
                                     values=["X-Ray", "CT", "MRI", "Ultrasound", "PET"],
                                     width=26, state="readonly")
        scan_type_cb.grid(row=1, column=1, sticky="w", padx=(0,12), pady=5)

        # Room dropdown
        tk.Label(form, text="Room:", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=1, column=2, sticky="e", padx=(8,4), pady=5)
        self.room_var = tk.StringVar()
        self.room_map = {}
        self.room_cb = ttk.Combobox(form, textvariable=self.room_var,
                                     width=26, state="readonly")
        self.room_cb.grid(row=1, column=3, sticky="w", padx=(0,12), pady=5)
        self._refresh_room_dropdown()

        # Scan Date
        tk.Label(form, text="Scan Date (YYYY-MM-DD):", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=2, column=0, sticky="e", padx=(8,4), pady=5)
        self.date_var = tk.StringVar()
        tk.Entry(form, textvariable=self.date_var, width=26,
                 font=("Arial", 10)).grid(row=2, column=1, sticky="w", padx=(0,12), pady=5)

        # ── Buttons ───────────────────────────────────────────────────────────
        btn_frame = tk.Frame(self.parent, bg="#F0F3F4")
        btn_frame.pack(fill="x", padx=12, pady=4)

        btn_cfg = [
            ("➕  Add",    "#27AE60", self._add),
            ("✖  Clear",  "#7F8C8D", self._clear),
        ]
        for txt, color, cmd in btn_cfg:
            tk.Button(btn_frame, text=txt, command=cmd,
                      bg=color, fg="white", font=("Arial", 9, "bold"),
                      padx=14, pady=5, relief="flat",
                      cursor="hand2").pack(side="left", padx=3)

        tk.Label(btn_frame, text="Search:", bg="#F0F3F4",
                 font=("Arial", 9)).pack(side="left", padx=(20, 4))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *_: self._load_data())
        tk.Entry(btn_frame, textvariable=self.search_var,
                 width=22, font=("Arial", 10)).pack(side="left")

        # ── Treeview ──────────────────────────────────────────────────────────
        tree_frame = tk.Frame(self.parent)
        tree_frame.pack(fill="both", expand=True, padx=12, pady=(4, 10))

        cols = ("ID", "Patient", "Doctor", "Scan Type", "Date", "Room", "Has Report")
        self.tree = ttk.Treeview(tree_frame, columns=cols,
                                  show="headings", height=16)
        widths = [50, 150, 150, 120, 130, 120, 100]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")
        self.tree.column("Patient", anchor="w")
        self.tree.column("Doctor", anchor="w")

        sb_y = ttk.Scrollbar(tree_frame, orient="vertical",
                              command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb_y.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb_y.pack(side="right", fill="y")

        self._style_tree()

    def _style_tree(self):
        style = ttk.Style()
        style.configure("Treeview", rowheight=26, font=("Arial", 10))
        style.configure("Treeview.Heading", font=("Arial", 9, "bold"))
        style.map("Treeview", background=[("selected", "#2980B9")])
        self.tree.tag_configure("even", background="#EBF5FB")
        self.tree.tag_configure("odd",  background="#FFFFFF")

    # ── Data ──────────────────────────────────────────────────────────────────

    def _load_data(self):
        rows = get_all_scans(self.search_var.get())
        self.tree.delete(*self.tree.get_children())
        for i, row in enumerate(rows):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end", iid=row["scan_id"],
                             values=(row["scan_id"],
                                     row["patient"],
                                     row["doctor"],
                                     row["scan_type"],
                                     row["scan_date"],
                                     row["room_type"] or "—",
                                     row["has_report"]),
                             tags=(tag,))

    def _refresh_patient_dropdown(self):
        self.patient_map = dropdown_patients()
        self.patient_cb["values"] = list(self.patient_map.keys())

    def _refresh_doctor_dropdown(self):
        self.doctor_map = dropdown_doctors()
        self.doctor_cb["values"] = list(self.doctor_map.keys())

    def _refresh_room_dropdown(self):
        self.room_map = dropdown_rooms()
        self.room_cb["values"] = list(self.room_map.keys())

    def _get_form(self):
        return {
            "patient_id": self.patient_map.get(self.patient_var.get()),
            "doctor_id": self.doctor_map.get(self.doctor_var.get()),
            "room_id": self.room_map.get(self.room_var.get()),
            "scan_type": self.scan_type_var.get(),
            "scan_date": clean(self.date_var.get()),
        }

    def _validate(self, d):
        if not d["patient_id"]:
            messagebox.showerror("Validation", "Please select a patient.")
            return False
        if not d["doctor_id"]:
            messagebox.showerror("Validation", "Please select a doctor.")
            return False
        if not d["scan_type"]:
            messagebox.showerror("Validation", "Please select a scan type.")
            return False
        if not d["scan_date"]:
            messagebox.showerror("Validation", "Scan date is required.")
            return False
        if not validate_date(d["scan_date"]):
            messagebox.showerror("Validation", "Invalid date format (YYYY-MM-DD).")
            return False
        return True

    def _clear(self, keep_selection=False):
        self.patient_var.set("")
        self.doctor_var.set("")
        self.scan_type_var.set("")
        self.room_var.set("")
        self.date_var.set("")
        if not keep_selection:
            self.selected_id = None

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def _add(self):
        d = self._get_form()
        if not self._validate(d):
            return
        try:
            add_scan(d["patient_id"], d["doctor_id"], None,
                     d["room_id"], d["scan_type"], d["scan_date"])
            messagebox.showinfo("Success", "Radiology scan added successfully!")
            self._clear()
            self._load_data()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add scan:\n{e}")
