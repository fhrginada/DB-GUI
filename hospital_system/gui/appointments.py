import tkinter as tk
from tkinter import ttk, messagebox
from database.queries import (
    get_all_appointments, add_appointment,
    update_appointment_status, delete_appointment,
    dropdown_patients, dropdown_doctors, dropdown_rooms
)
from utils.validators import validate_date


class AppointmentWindow:
    def __init__(self, parent):
        self.parent = parent
        self.selected_id = None
        self._pat_map = {}
        self._doc_map = {}
        self._room_map = {}
        self._build_ui()
        self._refresh_dropdowns()
        self._load_data()

    def _build_ui(self):
        form = tk.LabelFrame(self.parent, text=" Book Appointment ",
                             padx=10, pady=8, bg="#F0F3F4",
                             font=("Arial", 9, "bold"))
        form.pack(fill="x", padx=12, pady=(8, 4))

        # Patient
        tk.Label(form, text="Patient:", bg="#F0F3F4").grid(
            row=0, column=0, sticky="e", padx=(8,4), pady=5)
        self.pat_var = tk.StringVar()
        self.pat_cb = ttk.Combobox(form, textvariable=self.pat_var,
                                    width=34, state="readonly")
        self.pat_cb.grid(row=0, column=1, sticky="w", pady=5, padx=(0,16))

        # Doctor
        tk.Label(form, text="Doctor:", bg="#F0F3F4").grid(
            row=0, column=2, sticky="e", padx=(8,4), pady=5)
        self.doc_var = tk.StringVar()
        self.doc_cb = ttk.Combobox(form, textvariable=self.doc_var,
                                    width=36, state="readonly")
        self.doc_cb.grid(row=0, column=3, sticky="w", pady=5)

        # Room
        tk.Label(form, text="Room:", bg="#F0F3F4").grid(
            row=1, column=0, sticky="e", padx=(8,4), pady=5)
        self.room_var = tk.StringVar()
        self.room_cb = ttk.Combobox(form, textvariable=self.room_var,
                                     width=34, state="readonly")
        self.room_cb.grid(row=1, column=1, sticky="w", pady=5, padx=(0,16))

        # Date
        tk.Label(form, text="Date (YYYY-MM-DD):", bg="#F0F3F4").grid(
            row=1, column=2, sticky="e", padx=(8,4), pady=5)
        self.date_entry = tk.Entry(form, width=18, font=("Arial", 10))
        self.date_entry.grid(row=1, column=3, sticky="w", pady=5)

        # Status (for updates)
        tk.Label(form, text="Update Status:", bg="#F0F3F4").grid(
            row=2, column=0, sticky="e", padx=(8,4), pady=5)
        self.status_var = tk.StringVar()
        status_cb = ttk.Combobox(form, textvariable=self.status_var,
                                  values=["Scheduled", "Completed", "Cancelled"],
                                  width=18, state="readonly")
        status_cb.grid(row=2, column=1, sticky="w", pady=5)

        # Buttons
        bf = tk.Frame(self.parent, bg="#F0F3F4")
        bf.pack(fill="x", padx=12, pady=4)
        for txt, color, cmd in [
            ("📅  Book",          "#27AE60", self._book),
            ("🔄  Update Status", "#2980B9", self._update_status),
            ("🗑  Cancel Appt",   "#E74C3C", self._cancel),
            ("🔄  Refresh",       "#7F8C8D", self._refresh_dropdowns),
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
        tf = tk.Frame(self.parent)
        tf.pack(fill="both", expand=True, padx=12, pady=(4, 10))
        cols = ("ID", "Patient", "Doctor", "Room", "Date", "Status")
        self.tree = ttk.Treeview(tf, columns=cols, show="headings", height=14)
        widths = [50, 180, 180, 120, 110, 100]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")
        self.tree.column("Patient", anchor="w")
        self.tree.column("Doctor",  anchor="w")
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.tree.tag_configure("Scheduled",  background="#EBF5FB")
        self.tree.tag_configure("Completed",  background="#EAFAF1")
        self.tree.tag_configure("Cancelled",  background="#FDEDEC")

        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    def _refresh_dropdowns(self, _=None):
        self._pat_map  = dropdown_patients()
        self._doc_map  = dropdown_doctors()
        self._room_map = dropdown_rooms(available_only=False)
        self.pat_cb["values"]  = list(self._pat_map.keys())
        self.doc_cb["values"]  = list(self._doc_map.keys())
        self.room_cb["values"] = list(self._room_map.keys())

    def _load_data(self):
        rows = get_all_appointments(self.search_var.get())
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            status = r["status"] or "Scheduled"
            self.tree.insert("", "end", iid=r["appointment_id"],
                             values=(r["appointment_id"], r["patient"],
                                     r["doctor"], r["room_type"] or "—",
                                     r["appointment_date"], status),
                             tags=(status,))

    def _on_select(self, _=None):
        sel = self.tree.selection()
        if sel:
            self.selected_id = int(sel[0])
            vals = self.tree.item(sel[0])["values"]
            self.status_var.set(vals[5])

    def _book(self):
        pat_id  = self._pat_map.get(self.pat_var.get())
        doc_id  = self._doc_map.get(self.doc_var.get())
        room_id = self._room_map.get(self.room_var.get())
        date    = self.date_entry.get().strip()
        if not pat_id or not doc_id:
            messagebox.showerror("Validation", "Patient and Doctor are required."); return
        if not validate_date(date):
            messagebox.showerror("Validation", "Date must be YYYY-MM-DD."); return
        try:
            add_appointment(pat_id, doc_id, room_id, date)
            messagebox.showinfo("Success", "Appointment booked.")
            self._refresh_dropdowns()
            self._load_data()
            self.date_entry.delete(0, "end")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _update_status(self):
        if not self.selected_id:
            messagebox.showwarning("Warning", "Select an appointment first."); return
        status = self.status_var.get()
        if not status:
            messagebox.showwarning("Warning", "Select a status."); return
        try:
            update_appointment_status(self.selected_id, status)
            self._refresh_dropdowns()
            self._load_data()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _cancel(self):
        if not self.selected_id:
            messagebox.showwarning("Warning", "Select an appointment first."); return
        if messagebox.askyesno("Confirm", "Cancel this appointment?"):
            try:
                update_appointment_status(self.selected_id, "Cancelled")
                self._refresh_dropdowns()
                self._load_data()
            except Exception as e:
                messagebox.showerror("Error", str(e))