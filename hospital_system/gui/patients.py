import tkinter as tk
from tkinter import ttk, messagebox
from database.queries import (
    get_all_patients, get_patient_by_id,
    add_patient, update_patient, delete_patient
)
from utils.validators import validate_date, validate_phone, validate_ssn, clean


class PatientWindow:
    def __init__(self, parent):
        self.parent = parent
        self.selected_id = None
        self._build_ui()
        self._load_data()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Form ──────────────────────────────────────────────────────────────
        form = tk.LabelFrame(self.parent, text=" Patient Information ",
                             padx=10, pady=8, bg="#F0F3F4",
                             font=("Arial", 9, "bold"))
        form.pack(fill="x", padx=12, pady=(8, 4))

        labels = ["Full Name", "SSN", "Gender", "Birth Date (YYYY-MM-DD)", "Phone"]
        self.entries = {}
        for i, lbl in enumerate(labels):
            col = (i % 3) * 2
            row = i // 3
            tk.Label(form, text=lbl + ":", bg="#F0F3F4",
                     font=("Arial", 9)).grid(row=row, column=col, sticky="e", padx=(8,4), pady=4)
            e = tk.Entry(form, width=24, font=("Arial", 10))
            e.grid(row=row, column=col + 1, sticky="w", padx=(0,12), pady=4)
            self.entries[lbl] = e

        # Gender dropdown
        self.entries["Gender"].destroy()
        self.gender_var = tk.StringVar()
        gender_cb = ttk.Combobox(form, textvariable=self.gender_var,
                                  values=["Male", "Female", "Other"],
                                  width=22, state="readonly")
        gender_cb.grid(row=0, column=3, sticky="w", padx=(0,12), pady=4)
        self.entries["Gender"] = gender_cb

        # Medical history
        tk.Label(form, text="Medical History:", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=2, column=0, sticky="ne", padx=(8,4), pady=4)
        self.medical_text = tk.Text(form, height=3, width=72, font=("Arial", 10))
        self.medical_text.grid(row=2, column=1, columnspan=5, sticky="w", padx=(0,8), pady=4)

        # ── Buttons ───────────────────────────────────────────────────────────
        btn_frame = tk.Frame(self.parent, bg="#F0F3F4")
        btn_frame.pack(fill="x", padx=12, pady=4)

        btn_cfg = [
            ("➕  Add",    "#27AE60", self._add),
            ("✏️  Update", "#2980B9", self._update),
            ("🗑  Delete", "#E74C3C", self._delete),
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

        cols = ("ID", "Full Name", "SSN", "Gender", "Birth Date", "Phone")
        self.tree = ttk.Treeview(tree_frame, columns=cols,
                                  show="headings", height=16)
        widths = [50, 180, 120, 80, 110, 120]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col,
                              command=lambda c=col: self._sort(c))
            self.tree.column(col, width=w, anchor="center")
        self.tree.column("Full Name", anchor="w")

        sb_y = ttk.Scrollbar(tree_frame, orient="vertical",
                              command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb_y.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb_y.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self._on_select)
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
        rows = get_all_patients(self.search_var.get())
        self.tree.delete(*self.tree.get_children())
        for i, row in enumerate(rows):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end", iid=row["patient_id"],
                             values=(row["patient_id"], row["full_name"],
                                     row["ssn"], row["gender"],
                                     row["birth_date"], row["phone"]),
                             tags=(tag,))

    def _on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        self.selected_id = int(sel[0])
        p = get_patient_by_id(self.selected_id)
        if not p:
            return
        self._clear(keep_selection=True)
        self.entries["Full Name"].insert(0, p["full_name"] or "")
        self.entries["SSN"].insert(0, p["ssn"] or "")
        self.gender_var.set(p["gender"] or "")
        self.entries["Birth Date (YYYY-MM-DD)"].insert(0, str(p["birth_date"] or ""))
        self.entries["Phone"].insert(0, p["phone"] or "")
        self.medical_text.insert("1.0", p["medical_history"] or "")

    def _get_form(self):
        return {
            "full_name":       clean(self.entries["Full Name"]),
            "ssn":             clean(self.entries["SSN"]),
            "gender":          self.gender_var.get(),
            "birth_date":      clean(self.entries["Birth Date (YYYY-MM-DD)"]),
            "phone":           clean(self.entries["Phone"]),
            "medical_history": self.medical_text.get("1.0", "end-1c").strip(),
        }

    def _validate(self, d):
        if not d["full_name"]:
            messagebox.showerror("Validation", "Full name is required."); return False
        if not validate_ssn(d["ssn"]):
            messagebox.showerror("Validation", "SSN must be 5–20 characters."); return False
        if d["birth_date"] and not validate_date(d["birth_date"]):
            messagebox.showerror("Validation", "Birth date must be YYYY-MM-DD."); return False
        if d["phone"] and not validate_phone(d["phone"]):
            messagebox.showerror("Validation", "Phone number is invalid."); return False
        return True

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def _add(self):
        d = self._get_form()
        if not self._validate(d):
            return
        try:
            add_patient(**d)
            messagebox.showinfo("Success", "Patient added successfully.")
            self._clear()
            self._load_data()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _update(self):
        if not self.selected_id:
            messagebox.showwarning("Warning", "Select a patient first."); return
        d = self._get_form()
        if not self._validate(d):
            return
        try:
            update_patient(self.selected_id, **d)
            messagebox.showinfo("Success", "Patient updated.")
            self._load_data()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _delete(self):
        if not self.selected_id:
            messagebox.showwarning("Warning", "Select a patient first."); return
        if messagebox.askyesno("Confirm Delete",
                               "Delete this patient and all their records?"):
            try:
                delete_patient(self.selected_id)
                self._clear()
                self._load_data()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _clear(self, keep_selection=False):
        for key, widget in self.entries.items():
            if hasattr(widget, "delete"):
                widget.delete(0, "end")
        self.gender_var.set("")
        self.medical_text.delete("1.0", "end")
        if not keep_selection:
            self.selected_id = None

    def _sort(self, col):
        """Sort treeview by column header click."""
        data = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        data.sort()
        for i, (_, k) in enumerate(data):
            self.tree.move(k, "", i)