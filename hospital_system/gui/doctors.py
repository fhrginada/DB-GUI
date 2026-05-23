import tkinter as tk
from tkinter import ttk, messagebox
from database.queries import (
    get_all_doctors, get_doctor_by_id, add_doctor, update_doctor, delete_doctor,
    get_doctor_patient_assignments, assign_doctor_patient, remove_doctor_patient,
    dropdown_departments, dropdown_patients
)
from utils.validators import clean


class DoctorWindow:
    def __init__(self, parent):
        self.parent = parent
        self.selected_id = None
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        nb = ttk.Notebook(self.parent)
        nb.pack(fill="both", expand=True, padx=12, pady=8)

        self.tab_main   = tk.Frame(nb, bg="#F0F3F4")
        self.tab_assign = tk.Frame(nb, bg="#F0F3F4")
        nb.add(self.tab_main,   text="  Doctor Records  ")
        nb.add(self.tab_assign, text="  Patient Assignments  ")

        self._build_main_tab()
        self._build_assign_tab()

    # ── Tab 1: Doctor CRUD ────────────────────────────────────────────────────

    def _build_main_tab(self):
        parent = self.tab_main

        form = tk.LabelFrame(parent, text=" Doctor Information ",
                             padx=10, pady=8, bg="#F0F3F4",
                             font=("Arial", 9, "bold"))
        form.pack(fill="x", padx=8, pady=(8,4))

        self.entries = {}
        fields = [("Full Name", 0, 0), ("Specialization", 0, 2), ("Degree", 0, 4)]
        for lbl, row, col in fields:
            tk.Label(form, text=lbl+":", bg="#F0F3F4").grid(
                row=row, column=col, sticky="e", padx=(8,4), pady=5)
            e = tk.Entry(form, width=22, font=("Arial", 10))
            e.grid(row=row, column=col+1, sticky="w", padx=(0,12), pady=5)
            self.entries[lbl] = e

        # Department dropdown
        tk.Label(form, text="Department:", bg="#F0F3F4").grid(
            row=1, column=0, sticky="e", padx=(8,4), pady=5)
        self.dept_var = tk.StringVar()
        self.dept_map = {}
        self.dept_cb = ttk.Combobox(form, textvariable=self.dept_var,
                                     width=30, state="readonly")
        self.dept_cb.grid(row=1, column=1, columnspan=3, sticky="w", pady=5)
        self._refresh_dept_dropdown()

        # Buttons
        bf = tk.Frame(parent, bg="#F0F3F4")
        bf.pack(fill="x", padx=8, pady=4)
        for txt, color, cmd in [
            ("➕  Add",    "#27AE60", self._add),
            ("✏️  Update", "#2980B9", self._update),
            ("🗑  Delete", "#E74C3C", self._delete),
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
        cols = ("ID", "Name", "Specialization", "Degree", "Department")
        self.tree = ttk.Treeview(tf, columns=cols, show="headings", height=14)
        widths = [50, 180, 150, 120, 150]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")
        self.tree.column("Name", anchor="w")
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.tag_configure("even", background="#EBF5FB")
        self.tree.tag_configure("odd",  background="#FFFFFF")

    def _refresh_dept_dropdown(self):
        self.dept_map = dropdown_departments()
        self.dept_cb["values"] = list(self.dept_map.keys())

    def _load_data(self):
        rows = get_all_doctors(self.search_var.get())
        self.tree.delete(*self.tree.get_children())
        for i, r in enumerate(rows):
            self.tree.insert("", "end", iid=r["doctor_id"],
                             values=(r["doctor_id"], r["full_name"],
                                     r["specialization"], r["degree"],
                                     r["department_name"] or "—"),
                             tags=("even" if i % 2 == 0 else "odd",))

    def _on_select(self, _=None):
        sel = self.tree.selection()
        if not sel:
            return
        self.selected_id = int(sel[0])
        d = get_doctor_by_id(self.selected_id)
        if not d:
            return
        self._clear(keep_selection=True)
        self.entries["Full Name"].insert(0, d["full_name"] or "")
        self.entries["Specialization"].insert(0, d["specialization"] or "")
        self.entries["Degree"].insert(0, d["degree"] or "")
        # Set department combobox
        for key, val in self.dept_map.items():
            if val == d["department_id"]:
                self.dept_var.set(key)
                break

    def _add(self):
        name  = clean(self.entries["Full Name"])
        spec  = clean(self.entries["Specialization"])
        deg   = clean(self.entries["Degree"])
        dept  = self.dept_map.get(self.dept_var.get())
        if not name:
            messagebox.showerror("Validation", "Full name is required."); return
        try:
            add_doctor(name, spec, deg, dept)
            messagebox.showinfo("Success", "Doctor added.")
            self._clear(); self._load_data()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _update(self):
        if not self.selected_id:
            messagebox.showwarning("Warning", "Select a doctor first."); return
        name = clean(self.entries["Full Name"])
        spec = clean(self.entries["Specialization"])
        deg  = clean(self.entries["Degree"])
        dept = self.dept_map.get(self.dept_var.get())
        try:
            update_doctor(self.selected_id, name, spec, deg, dept)
            messagebox.showinfo("Success", "Doctor updated.")
            self._load_data()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _delete(self):
        if not self.selected_id:
            messagebox.showwarning("Warning", "Select a doctor first."); return
        if messagebox.askyesno("Confirm", "Delete this doctor?"):
            try:
                delete_doctor(self.selected_id)
                self._clear(); self._load_data()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _clear(self, keep_selection=False):
        for e in self.entries.values():
            e.delete(0, "end")
        self.dept_var.set("")
        if not keep_selection:
            self.selected_id = None

    # ── Tab 2: Patient Assignments ────────────────────────────────────────────

    def _build_assign_tab(self):
        parent = self.tab_assign

        form = tk.LabelFrame(parent, text=" Assign Patient to Doctor ",
                             padx=10, pady=8, bg="#F0F3F4",
                             font=("Arial", 9, "bold"))
        form.pack(fill="x", padx=8, pady=(8,4))

        # Doctor picker
        tk.Label(form, text="Doctor:", bg="#F0F3F4").grid(
            row=0, column=0, sticky="e", padx=(8,4), pady=5)
        self.asgn_doc_var = tk.StringVar()
        self.asgn_doc_map = {}
        self.asgn_doc_cb = ttk.Combobox(form, textvariable=self.asgn_doc_var,
                                         width=34, state="readonly")
        self.asgn_doc_cb.grid(row=0, column=1, sticky="w", pady=5)
        self.asgn_doc_cb.bind("<<ComboboxSelected>>", self._load_assignments)

        # Patient picker
        tk.Label(form, text="Patient:", bg="#F0F3F4").grid(
            row=0, column=2, sticky="e", padx=(20,4), pady=5)
        self.asgn_pat_var = tk.StringVar()
        self.asgn_pat_map = {}
        self.asgn_pat_cb = ttk.Combobox(form, textvariable=self.asgn_pat_var,
                                         width=34, state="readonly")
        self.asgn_pat_cb.grid(row=0, column=3, sticky="w", pady=5)

        # Hours
        tk.Label(form, text="Hours/week:", bg="#F0F3F4").grid(
            row=1, column=0, sticky="e", padx=(8,4), pady=5)
        self.hours_entry = tk.Entry(form, width=10, font=("Arial", 10))
        self.hours_entry.grid(row=1, column=1, sticky="w", pady=5)

        # Buttons
        bf = tk.Frame(parent, bg="#F0F3F4")
        bf.pack(fill="x", padx=8, pady=4)
        tk.Button(bf, text="➕  Assign", command=self._assign,
                  bg="#27AE60", fg="white", font=("Arial", 9, "bold"),
                  padx=12, pady=5, relief="flat").pack(side="left", padx=3)
        tk.Button(bf, text="🗑  Remove", command=self._remove_assignment,
                  bg="#E74C3C", fg="white", font=("Arial", 9, "bold"),
                  padx=12, pady=5, relief="flat").pack(side="left", padx=3)
        tk.Button(bf, text="🔄  Refresh dropdowns", command=self._refresh_asgn,
                  padx=12, pady=5, relief="flat").pack(side="left", padx=10)

        # Assignments table
        tf = tk.Frame(parent)
        tf.pack(fill="both", expand=True, padx=8, pady=(4,10))
        cols = ("Patient ID", "Patient Name", "Hours/week")
        self.asgn_tree = ttk.Treeview(tf, columns=cols, show="headings", height=12)
        for col in cols:
            self.asgn_tree.heading(col, text=col)
            self.asgn_tree.column(col, width=180, anchor="center")
        sb2 = ttk.Scrollbar(tf, orient="vertical", command=self.asgn_tree.yview)
        self.asgn_tree.configure(yscrollcommand=sb2.set)
        self.asgn_tree.pack(side="left", fill="both", expand=True)
        sb2.pack(side="right", fill="y")

        self._refresh_asgn()

    def _refresh_asgn(self):
        from database.queries import dropdown_doctors
        self.asgn_doc_map = dropdown_doctors()
        self.asgn_doc_cb["values"] = list(self.asgn_doc_map.keys())
        self.asgn_pat_map = dropdown_patients()
        self.asgn_pat_cb["values"] = list(self.asgn_pat_map.keys())

    def _load_assignments(self, _=None):
        doc_id = self.asgn_doc_map.get(self.asgn_doc_var.get())
        if not doc_id:
            return
        rows = get_doctor_patient_assignments(doc_id)
        self.asgn_tree.delete(*self.asgn_tree.get_children())
        for r in rows:
            self.asgn_tree.insert("", "end",
                                   values=(r["patient_id"], r["full_name"],
                                           r["hours_per_week"]))

    def _assign(self):
        doc_id = self.asgn_doc_map.get(self.asgn_doc_var.get())
        pat_id = self.asgn_pat_map.get(self.asgn_pat_var.get())
        hrs    = self.hours_entry.get().strip()
        if not doc_id or not pat_id:
            messagebox.showerror("Validation", "Select both doctor and patient."); return
        try:
            hours = int(hrs) if hrs else 0
        except ValueError:
            messagebox.showerror("Validation", "Hours must be a whole number."); return
        try:
            assign_doctor_patient(doc_id, pat_id, hours)
            messagebox.showinfo("Success", "Assignment saved.")
            self._load_assignments()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _remove_assignment(self):
        doc_id = self.asgn_doc_map.get(self.asgn_doc_var.get())
        sel = self.asgn_tree.selection()
        if not doc_id or not sel:
            messagebox.showwarning("Warning", "Select a doctor and an assignment row."); return
        pat_id = self.asgn_tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirm", "Remove this assignment?"):
            try:
                remove_doctor_patient(doc_id, pat_id)
                self._load_assignments()
            except Exception as e:
                messagebox.showerror("Error", str(e))