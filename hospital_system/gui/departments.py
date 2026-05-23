import tkinter as tk
from tkinter import ttk, messagebox
from database.queries import (
    get_all_departments, add_department, update_department, delete_department,
    dropdown_doctors
)
from utils.validators import clean


class DepartmentWindow:
    def __init__(self, parent):
        self.parent = parent
        self.selected_id = None
        self._build_ui()
        self._load_data()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Form ──────────────────────────────────────────────────────────────
        form = tk.LabelFrame(self.parent, text=" Department Information ",
                             padx=10, pady=8, bg="#F0F3F4",
                             font=("Arial", 9, "bold"))
        form.pack(fill="x", padx=12, pady=(8, 4))

        # Department name
        tk.Label(form, text="Department Name:", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=0, column=0, sticky="e", padx=(8,4), pady=5)
        self.dept_name_var = tk.StringVar()
        tk.Entry(form, textvariable=self.dept_name_var, width=30,
                 font=("Arial", 10)).grid(row=0, column=1, sticky="w", padx=(0,12), pady=5)

        # Chairman dropdown
        tk.Label(form, text="Chairman (Doctor):", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=0, column=2, sticky="e", padx=(8,4), pady=5)
        self.chairman_var = tk.StringVar()
        self.chairman_map = {}
        self.chairman_cb = ttk.Combobox(form, textvariable=self.chairman_var,
                                         width=28, state="readonly")
        self.chairman_cb.grid(row=0, column=3, sticky="w", padx=(0,12), pady=5)
        self._refresh_chairman_dropdown()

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

        cols = ("ID", "Department Name", "Chairman")
        self.tree = ttk.Treeview(tree_frame, columns=cols,
                                  show="headings", height=16)
        widths = [50, 300, 250]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col,
                              command=lambda c=col: self._sort(c))
            self.tree.column(col, width=w, anchor="w")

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
        rows = get_all_departments()
        search_term = self.search_var.get().lower()
        self.tree.delete(*self.tree.get_children())
        for i, row in enumerate(rows):
            if search_term and search_term not in row["department_name"].lower():
                continue
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end", iid=row["department_id"],
                             values=(row["department_id"],
                                     row["department_name"],
                                     row["chairman_name"] or "—"),
                             tags=(tag,))

    def _on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        self.selected_id = int(sel[0])
        row = self.tree.item(self.selected_id)["values"]
        self._clear(keep_selection=True)
        self.dept_name_var.set(row[1])

    def _refresh_chairman_dropdown(self):
        self.chairman_map = dropdown_doctors()
        self.chairman_cb["values"] = list(self.chairman_map.keys())

    def _get_form(self):
        return {
            "department_name": clean(self.dept_name_var.get()),
            "chairman_id": self.chairman_map.get(self.chairman_var.get()),
        }

    def _validate(self, d):
        if not d["department_name"]:
            messagebox.showerror("Validation", "Department name is required.")
            return False
        return True

    def _clear(self, keep_selection=False):
        self.dept_name_var.set("")
        self.chairman_var.set("")
        if not keep_selection:
            self.selected_id = None

    def _sort(self, col):
        pass  # Optional: implement sorting

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def _add(self):
        d = self._get_form()
        if not self._validate(d):
            return
        try:
            add_department(d["department_name"], d["chairman_id"])
            messagebox.showinfo("Success", "Department added successfully!")
            self._clear()
            self._load_data()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add department:\n{e}")

    def _update(self):
        if not self.selected_id:
            messagebox.showerror("Error", "Please select a department to update.")
            return
        d = self._get_form()
        if not self._validate(d):
            return
        try:
            update_department(self.selected_id, d["department_name"], d["chairman_id"])
            messagebox.showinfo("Success", "Department updated successfully!")
            self._clear()
            self._load_data()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update department:\n{e}")

    def _delete(self):
        if not self.selected_id:
            messagebox.showerror("Error", "Please select a department to delete.")
            return
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this department?"):
            try:
                delete_department(self.selected_id)
                messagebox.showinfo("Success", "Department deleted successfully!")
                self._clear()
                self._load_data()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete department:\n{e}")
