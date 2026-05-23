import tkinter as tk
from tkinter import ttk, messagebox
from database.queries import (
    get_prescriptions, get_prescription_medications,
    add_prescription, add_prescription_medication,
    dropdown_patients, dropdown_doctors, dropdown_medications,
    add_medication
)
from utils.validators import validate_date, clean
import datetime


class PrescriptionWindow:
    def __init__(self, parent):
        self.parent = parent
        self.selected_presc_id = None
        self._med_queue = []        # medications to be saved with the prescription
        self._pat_map = {}
        self._doc_map = {}
        self._med_map = {}
        self._build_ui()
        self._refresh_dropdowns()
        self._load_data()

    def _build_ui(self):
        nb = ttk.Notebook(self.parent)
        nb.pack(fill="both", expand=True, padx=12, pady=8)
        self.tab_new  = tk.Frame(nb, bg="#F0F3F4")
        self.tab_view = tk.Frame(nb, bg="#F0F3F4")
        nb.add(self.tab_new,  text="  New Prescription  ")
        nb.add(self.tab_view, text="  View History  ")
        self._build_new_tab()
        self._build_view_tab()

    # ── Tab 1: Create prescription ────────────────────────────────────────────

    def _build_new_tab(self):
        p = self.tab_new

        form = tk.LabelFrame(p, text=" Prescription Info ",
                             padx=10, pady=8, bg="#F0F3F4",
                             font=("Arial", 9, "bold"))
        form.pack(fill="x", padx=8, pady=(8,4))

        tk.Label(form, text="Patient:", bg="#F0F3F4").grid(
            row=0, column=0, sticky="e", padx=(8,4), pady=5)
        self.pat_var = tk.StringVar()
        self.pat_cb = ttk.Combobox(form, textvariable=self.pat_var,
                                    width=34, state="readonly")
        self.pat_cb.grid(row=0, column=1, sticky="w", pady=5, padx=(0,16))

        tk.Label(form, text="Doctor:", bg="#F0F3F4").grid(
            row=0, column=2, sticky="e", padx=(8,4), pady=5)
        self.doc_var = tk.StringVar()
        self.doc_cb = ttk.Combobox(form, textvariable=self.doc_var,
                                    width=34, state="readonly")
        self.doc_cb.grid(row=0, column=3, sticky="w", pady=5)

        tk.Label(form, text="Date (YYYY-MM-DD):", bg="#F0F3F4").grid(
            row=1, column=0, sticky="e", padx=(8,4), pady=5)
        self.date_entry = tk.Entry(form, width=16, font=("Arial", 10))
        self.date_entry.insert(0, str(datetime.date.today()))
        self.date_entry.grid(row=1, column=1, sticky="w", pady=5)

        # Medication adder
        med_frame = tk.LabelFrame(p, text=" Add Medications to This Prescription ",
                                   padx=10, pady=8, bg="#F0F3F4",
                                   font=("Arial", 9, "bold"))
        med_frame.pack(fill="x", padx=8, pady=4)

        tk.Label(med_frame, text="Medication:", bg="#F0F3F4").grid(
            row=0, column=0, sticky="e", padx=(8,4), pady=4)
        self.med_var = tk.StringVar()
        self.med_cb = ttk.Combobox(med_frame, textvariable=self.med_var,
                                    width=28, state="readonly")
        self.med_cb.grid(row=0, column=1, sticky="w", padx=(0,8), pady=4)

        # Quick-add new medication
        self.new_med_entry = tk.Entry(med_frame, width=18, font=("Arial", 10))
        self.new_med_entry.grid(row=0, column=2, padx=4, pady=4)
        self.new_med_entry.insert(0, "or type new med name")
        self.new_med_entry.bind("<FocusIn>",
            lambda _: self.new_med_entry.delete(0, "end")
            if self.new_med_entry.get().startswith("or") else None)
        tk.Button(med_frame, text="Add to DB", command=self._add_med_to_db,
                  padx=6, pady=2, relief="flat",
                  bg="#8E44AD", fg="white").grid(row=0, column=3, padx=4)

        for lbl, col, wd in [("Dosage", 0, 14), ("Frequency", 2, 16),
                              ("Start", 4, 13), ("End", 6, 13)]:
            tk.Label(med_frame, text=lbl+":", bg="#F0F3F4").grid(
                row=1, column=col, sticky="e", padx=(8,4), pady=4)
            e = tk.Entry(med_frame, width=wd, font=("Arial", 10))
            e.grid(row=1, column=col+1, sticky="w", padx=(0,6), pady=4)
            setattr(self, f"{lbl.lower()}_entry", e)

        tk.Button(med_frame, text="➕  Add to list",
                  command=self._add_med_to_queue,
                  bg="#1ABC9C", fg="white",
                  font=("Arial", 9, "bold"), padx=10, pady=4,
                  relief="flat").grid(row=1, column=8, padx=8)

        # Medication queue list
        tk.Label(p, text="Medications queued for this prescription:",
                 bg="#F0F3F4", font=("Arial", 9, "bold")).pack(anchor="w", padx=12)
        qf = tk.Frame(p)
        qf.pack(fill="x", padx=12, pady=(2,4))
        cols = ("Medication", "Dosage", "Frequency", "Start", "End")
        self.queue_tree = ttk.Treeview(qf, columns=cols,
                                        show="headings", height=5)
        for col in cols:
            self.queue_tree.heading(col, text=col)
            self.queue_tree.column(col, width=140, anchor="center")
        self.queue_tree.pack(side="left", fill="x", expand=True)
        tk.Button(qf, text="🗑 Remove selected",
                  command=self._remove_from_queue,
                  padx=8, relief="flat").pack(side="left", padx=6)

        # Save button
        bf = tk.Frame(p, bg="#F0F3F4")
        bf.pack(fill="x", padx=12, pady=6)
        tk.Button(bf, text="💾  Save Full Prescription",
                  command=self._save_prescription,
                  bg="#27AE60", fg="white",
                  font=("Arial", 10, "bold"),
                  padx=16, pady=6, relief="flat").pack(side="left")
        tk.Button(bf, text="✖  Clear",
                  command=self._clear_new_form,
                  padx=12, pady=6, relief="flat").pack(side="left", padx=8)

    def _refresh_dropdowns(self):
        self._pat_map = dropdown_patients()
        self._doc_map = dropdown_doctors()
        self._med_map = dropdown_medications()
        self.pat_cb["values"] = list(self._pat_map.keys())
        self.doc_cb["values"] = list(self._doc_map.keys())
        self.med_cb["values"] = list(self._med_map.keys())

    def _add_med_to_db(self):
        name = self.new_med_entry.get().strip()
        if not name or name.startswith("or"):
            return
        try:
            add_medication(name)
            self._refresh_dropdowns()
            messagebox.showinfo("Done", f"'{name}' added to medications.")
            self.new_med_entry.delete(0, "end")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _add_med_to_queue(self):
        med_key = self.med_var.get()
        med_id  = self._med_map.get(med_key)
        if not med_id:
            messagebox.showerror("Validation", "Select a medication."); return
        dosage = self.dosage_entry.get().strip()
        freq   = self.frequency_entry.get().strip()
        start  = self.start_entry.get().strip()
        end    = self.end_entry.get().strip()
        if not dosage:
            messagebox.showerror("Validation", "Dosage is required."); return
        self._med_queue.append({
            "med_id": med_id,
            "name":   med_key.split(" – ", 1)[-1],
            "dosage": dosage, "frequency": freq,
            "start":  start,  "end": end,
        })
        self.queue_tree.insert("", "end",
                               values=(med_key.split(" – ", 1)[-1],
                                       dosage, freq, start, end))
        for e in [self.dosage_entry, self.frequency_entry,
                  self.start_entry, self.end_entry]:
            e.delete(0, "end")

    def _remove_from_queue(self):
        sel = self.queue_tree.selection()
        if not sel:
            return
        idx = self.queue_tree.index(sel[0])
        self.queue_tree.delete(sel[0])
        del self._med_queue[idx]

    def _save_prescription(self):
        pat_id = self._pat_map.get(self.pat_var.get())
        doc_id = self._doc_map.get(self.doc_var.get())
        date   = self.date_entry.get().strip()
        if not pat_id or not doc_id:
            messagebox.showerror("Validation", "Patient and Doctor are required."); return
        if not validate_date(date):
            messagebox.showerror("Validation", "Date must be YYYY-MM-DD."); return
        if not self._med_queue:
            messagebox.showwarning("Warning", "Add at least one medication."); return
        try:
            presc_id = add_prescription(pat_id, doc_id, date)
            for m in self._med_queue:
                add_prescription_medication(presc_id, m["med_id"],
                                            m["dosage"], m["frequency"],
                                            m["start"] or None,
                                            m["end"] or None)
            messagebox.showinfo("Success",
                                f"Prescription #{presc_id} saved with "
                                f"{len(self._med_queue)} medication(s).")
            self._clear_new_form()
            self._load_data()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _clear_new_form(self):
        self.pat_var.set(""); self.doc_var.set("")
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, str(datetime.date.today()))
        self._med_queue.clear()
        self.queue_tree.delete(*self.queue_tree.get_children())

    # ── Tab 2: View history ───────────────────────────────────────────────────

    def _build_view_tab(self):
        p = self.tab_view

        bf = tk.Frame(p, bg="#F0F3F4")
        bf.pack(fill="x", padx=8, pady=8)
        tk.Label(bf, text="Search:", bg="#F0F3F4").pack(side="left", padx=4)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *_: self._load_data())
        tk.Entry(bf, textvariable=self.search_var,
                 width=22, font=("Arial", 10)).pack(side="left")

        # Prescriptions list
        top_frame = tk.Frame(p)
        top_frame.pack(fill="both", expand=True, padx=8, pady=(0,4))
        cols = ("ID", "Patient", "Doctor", "Date")
        self.presc_tree = ttk.Treeview(top_frame, columns=cols,
                                        show="headings", height=8)
        widths = [60, 200, 200, 110]
        for col, w in zip(cols, widths):
            self.presc_tree.heading(col, text=col)
            self.presc_tree.column(col, width=w, anchor="center")
        self.presc_tree.column("Patient", anchor="w")
        sb = ttk.Scrollbar(top_frame, orient="vertical",
                            command=self.presc_tree.yview)
        self.presc_tree.configure(yscrollcommand=sb.set)
        self.presc_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.presc_tree.bind("<<TreeviewSelect>>", self._show_medications)

        # Medications for selected prescription
        tk.Label(p, text="Medications in selected prescription:",
                 bg="#F0F3F4", font=("Arial", 9, "bold")).pack(anchor="w", padx=8)
        bot_frame = tk.Frame(p)
        bot_frame.pack(fill="both", expand=True, padx=8, pady=(2,8))
        med_cols = ("Medication", "Dosage", "Frequency", "Start Date", "End Date")
        self.med_tree = ttk.Treeview(bot_frame, columns=med_cols,
                                      show="headings", height=6)
        for col in med_cols:
            self.med_tree.heading(col, text=col)
            self.med_tree.column(col, width=140, anchor="center")
        sb2 = ttk.Scrollbar(bot_frame, orient="vertical",
                             command=self.med_tree.yview)
        self.med_tree.configure(yscrollcommand=sb2.set)
        self.med_tree.pack(side="left", fill="both", expand=True)
        sb2.pack(side="right", fill="y")

    def _load_data(self):
        rows = get_prescriptions(self.search_var.get())
        self.presc_tree.delete(*self.presc_tree.get_children())
        for i, r in enumerate(rows):
            self.presc_tree.insert("", "end",
                                   iid=r["prescription_id"],
                                   values=(r["prescription_id"],
                                           r["patient"], r["doctor"],
                                           r["prescription_date"]),
                                   tags=("even" if i % 2 == 0 else "odd",))
        self.presc_tree.tag_configure("even", background="#EBF5FB")
        self.presc_tree.tag_configure("odd",  background="#FFFFFF")

    def _show_medications(self, _=None):
        sel = self.presc_tree.selection()
        if not sel:
            return
        presc_id = int(sel[0])
        meds = get_prescription_medications(presc_id)
        self.med_tree.delete(*self.med_tree.get_children())
        for m in meds:
            self.med_tree.insert("", "end",
                                  values=(m["medication_name"], m["dosage"],
                                          m["frequency"], m["start_date"],
                                          m["end_date"]))