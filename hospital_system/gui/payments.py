import tkinter as tk
from tkinter import ttk, messagebox
from database.queries import (
    get_all_payments, get_unpaid_appointments, add_payment, update_payment_status,
    dropdown_appointments
)
from utils.validators import is_positive_number, clean


class PaymentWindow:
    def __init__(self, parent):
        self.parent = parent
        self.selected_id = None
        self._build_ui()
        self._load_data()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        nb = ttk.Notebook(self.parent)
        nb.pack(fill="both", expand=True, padx=12, pady=8)

        self.tab_main = tk.Frame(nb, bg="#F0F3F4")
        self.tab_unpaid = tk.Frame(nb, bg="#F0F3F4")
        nb.add(self.tab_main, text="  Payment Records  ")
        nb.add(self.tab_unpaid, text="  Unpaid Appointments  ")

        self._build_main_tab()
        self._build_unpaid_tab()

    # ── Tab 1: Payment CRUD ───────────────────────────────────────────────────

    def _build_main_tab(self):
        parent = self.tab_main

        form = tk.LabelFrame(parent, text=" Payment Information ",
                             padx=10, pady=8, bg="#F0F3F4",
                             font=("Arial", 9, "bold"))
        form.pack(fill="x", padx=8, pady=(8,4))

        # Appointment dropdown
        tk.Label(form, text="Appointment:", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=0, column=0, sticky="e", padx=(8,4), pady=5)
        self.appt_var = tk.StringVar()
        self.appt_map = {}
        self.appt_cb = ttk.Combobox(form, textvariable=self.appt_var,
                                     width=40, state="readonly")
        self.appt_cb.grid(row=0, column=1, columnspan=2, sticky="w", padx=(0,12), pady=5)
        self._refresh_appt_dropdown()

        # Amount
        tk.Label(form, text="Amount ($):", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=0, column=3, sticky="e", padx=(8,4), pady=5)
        self.amount_var = tk.StringVar()
        tk.Entry(form, textvariable=self.amount_var, width=20,
                 font=("Arial", 10)).grid(row=0, column=4, sticky="w", padx=(0,12), pady=5)

        # Payment Status
        tk.Label(form, text="Status:", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=1, column=0, sticky="e", padx=(8,4), pady=5)
        self.status_var = tk.StringVar(value="Paid")
        status_cb = ttk.Combobox(form, textvariable=self.status_var,
                                  values=["Paid", "Pending", "Cancelled"],
                                  width=18, state="readonly")
        status_cb.grid(row=1, column=1, sticky="w", padx=(0,12), pady=5)

        # Buttons
        bf = tk.Frame(parent, bg="#F0F3F4")
        bf.pack(fill="x", padx=8, pady=4)
        for txt, color, cmd in [
            ("➕  Add",    "#27AE60", self._add),
            ("✏️  Update", "#2980B9", self._update_status),
            ("✖  Clear",  "#7F8C8D", self._clear),
        ]:
            tk.Button(bf, text=txt, command=cmd, bg=color, fg="white",
                      font=("Arial", 9, "bold"), padx=12, pady=5,
                      relief="flat", cursor="hand2").pack(side="left", padx=3)

        tk.Label(bf, text="Search:", bg="#F0F3F4").pack(side="left", padx=(20,4))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *_: self._load_data())
        tk.Entry(bf, textvariable=self.search_var, width=22,
                 font=("Arial", 10)).pack(side="left")

        # Treeview
        tf = tk.Frame(parent)
        tf.pack(fill="both", expand=True, padx=8, pady=(4,10))
        cols = ("ID", "Patient", "Appointment Date", "Amount", "Status")
        self.tree = ttk.Treeview(tf, columns=cols, show="headings", height=14)
        widths = [50, 200, 150, 100, 120]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")
        self.tree.column("Patient", anchor="w")
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.tag_configure("even", background="#EBF5FB")
        self.tree.tag_configure("odd",  background="#FFFFFF")

    # ── Tab 2: Unpaid Appointments ────────────────────────────────────────────

    def _build_unpaid_tab(self):
        parent = self.tab_unpaid

        btn_frame = tk.Frame(parent, bg="#F0F3F4")
        btn_frame.pack(fill="x", padx=8, pady=8)

        tk.Button(btn_frame, text="🔄  Refresh", command=self._load_unpaid,
                  bg="#3498DB", fg="white", font=("Arial", 9, "bold"),
                  padx=12, pady=5, relief="flat", cursor="hand2").pack(side="left", padx=3)

        # Treeview for unpaid
        tf = tk.Frame(parent)
        tf.pack(fill="both", expand=True, padx=8, pady=(0,10))
        cols = ("Appointment ID", "Patient", "Doctor", "Date")
        self.unpaid_tree = ttk.Treeview(tf, columns=cols, show="headings", height=14)
        widths = [120, 200, 200, 150]
        for col, w in zip(cols, widths):
            self.unpaid_tree.heading(col, text=col)
            self.unpaid_tree.column(col, width=w, anchor="center")
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.unpaid_tree.yview)
        self.unpaid_tree.configure(yscrollcommand=sb.set)
        self.unpaid_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.unpaid_tree.tag_configure("even", background="#EBF5FB")
        self.unpaid_tree.tag_configure("odd",  background="#FFFFFF")

    # ── Data ──────────────────────────────────────────────────────────────────

    def _load_data(self):
        rows = get_all_payments(self.search_var.get())
        self.tree.delete(*self.tree.get_children())
        for i, row in enumerate(rows):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end", iid=row["payment_id"],
                             values=(row["payment_id"],
                                     row["patient"],
                                     row["appointment_date"],
                                     f"${row['amount']:.2f}",
                                     row["payment_status"]),
                             tags=(tag,))

    def _load_unpaid(self):
        rows = get_unpaid_appointments()
        self.unpaid_tree.delete(*self.unpaid_tree.get_children())
        for i, row in enumerate(rows):
            tag = "even" if i % 2 == 0 else "odd"
            self.unpaid_tree.insert("", "end", iid=row["appointment_id"],
                                    values=(row["appointment_id"],
                                            row["patient"],
                                            row["doctor"],
                                            row["appointment_date"]),
                                    tags=(tag,))

    def _on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        self.selected_id = int(sel[0])
        row = self.tree.item(self.selected_id)["values"]
        self._clear(keep_selection=True)

    def _refresh_appt_dropdown(self):
        self.appt_map = dropdown_appointments()
        self.appt_cb["values"] = list(self.appt_map.keys())

    def _get_form(self):
        return {
            "appointment_id": self.appt_map.get(self.appt_var.get()),
            "amount": clean(self.amount_var.get()),
            "status": self.status_var.get(),
        }

    def _validate(self, d):
        if not d["appointment_id"]:
            messagebox.showerror("Validation", "Please select an appointment.")
            return False
        if not d["amount"]:
            messagebox.showerror("Validation", "Amount is required.")
            return False
        if not is_positive_number(d["amount"]):
            messagebox.showerror("Validation", "Amount must be a positive number.")
            return False
        return True

    def _clear(self, keep_selection=False):
        self.appt_var.set("")
        self.amount_var.set("")
        self.status_var.set("Paid")
        if not keep_selection:
            self.selected_id = None

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def _add(self):
        d = self._get_form()
        if not self._validate(d):
            return
        try:
            add_payment(d["appointment_id"], float(d["amount"]), d["status"])
            messagebox.showinfo("Success", "Payment added successfully!")
            self._clear()
            self._load_data()
            self._load_unpaid()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add payment:\n{e}")

    def _update_status(self):
        if not self.selected_id:
            messagebox.showerror("Error", "Please select a payment to update.")
            return
        d = self._get_form()
        try:
            update_payment_status(self.selected_id, d["status"])
            messagebox.showinfo("Success", "Payment status updated successfully!")
            self._clear()
            self._load_data()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update payment:\n{e}")
