import tkinter as tk
from tkinter import ttk, messagebox
from database.queries import (
    get_all_reports, add_report, update_report, delete_report,
    dropdown_scans, dropdown_radiologists
)
from utils.validators import validate_date, clean


class ReportWindow:
    def __init__(self, parent):
        self.parent = parent
        self.selected_id = None
        self._build_ui()
        self._load_data()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Form ──────────────────────────────────────────────────────────────
        form = tk.LabelFrame(self.parent, text=" Radiology Report Information ",
                             padx=10, pady=8, bg="#F0F3F4",
                             font=("Arial", 9, "bold"))
        form.pack(fill="x", padx=12, pady=(8,4))

        # Scan dropdown
        tk.Label(form, text="Radiology Scan:", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=0, column=0, sticky="e", padx=(8,4), pady=5)
        self.scan_var = tk.StringVar()
        self.scan_map = {}
        self.scan_cb = ttk.Combobox(form, textvariable=self.scan_var,
                                     width=40, state="readonly")
        self.scan_cb.grid(row=0, column=1, columnspan=2, sticky="w", padx=(0,12), pady=5)
        self._refresh_scan_dropdown()

        # Radiologist dropdown
        tk.Label(form, text="Radiologist:", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=0, column=3, sticky="e", padx=(8,4), pady=5)
        self.radiologist_var = tk.StringVar()
        self.radiologist_map = {}
        self.radiologist_cb = ttk.Combobox(form, textvariable=self.radiologist_var,
                                            width=28, state="readonly")
        self.radiologist_cb.grid(row=0, column=4, sticky="w", padx=(0,12), pady=5)
        self._refresh_radiologist_dropdown()

        # Report Date
        tk.Label(form, text="Report Date (YYYY-MM-DD):", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=1, column=0, sticky="e", padx=(8,4), pady=5)
        self.date_var = tk.StringVar()
        tk.Entry(form, textvariable=self.date_var, width=30,
                 font=("Arial", 10)).grid(row=1, column=1, columnspan=2, sticky="w", padx=(0,12), pady=5)

        # Findings (Text area)
        tk.Label(form, text="Findings:", bg="#F0F3F4",
                 font=("Arial", 9)).grid(row=2, column=0, sticky="ne", padx=(8,4), pady=5)
        self.findings_text = tk.Text(form, height=4, width=78, font=("Arial", 10))
        self.findings_text.grid(row=2, column=1, columnspan=4, sticky="w", padx=(0,8), pady=5)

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

        cols = ("ID", "Scan ID", "Patient", "Scan Type", "Report Date", "Radiologist")
        self.tree = ttk.Treeview(tree_frame, columns=cols,
                                  show="headings", height=16)
        widths = [50, 80, 150, 120, 130, 150]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col,
                              command=lambda c=col: self._sort(c))
            self.tree.column(col, width=w, anchor="center")
        self.tree.column("Patient", anchor="w")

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
        rows = get_all_reports(self.search_var.get())
        self.tree.delete(*self.tree.get_children())
        for i, row in enumerate(rows):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end", iid=row["report_id"],
                             values=(row["report_id"],
                                     row["scan_id"],
                                     row["patient"],
                                     row["scan_type"],
                                     row["report_date"],
                                     row["radiologist"]),
                             tags=(tag,))

    def _on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        self.selected_id = int(sel[0])
        rows = get_all_reports(self.search_var.get())
        for row in rows:
            if row["report_id"] == self.selected_id:
                self._clear(keep_selection=True)
                # Try to find and select the scan
                for scan_key, scan_id in self.scan_map.items():
                    if scan_id == row["scan_id"]:
                        self.scan_var.set(scan_key)
                        break
                # Try to find and select the radiologist
                for rad_key, rad_id in self.radiologist_map.items():
                    if rad_id == row["radiologist_id"]:
                        self.radiologist_var.set(rad_key)
                        break
                self.date_var.set(row["report_date"] or "")
                self.findings_text.insert("1.0", row["findings"] or "")
                break

    def _refresh_scan_dropdown(self):
        self.scan_map = dropdown_scans()
        self.scan_cb["values"] = list(self.scan_map.keys())

    def _refresh_radiologist_dropdown(self):
        self.radiologist_map = dropdown_radiologists()
        self.radiologist_cb["values"] = list(self.radiologist_map.keys())

    def _get_form(self):
        return {
            "scan_id": self.scan_map.get(self.scan_var.get()),
            "radiologist_id": self.radiologist_map.get(self.radiologist_var.get()),
            "report_date": clean(self.date_var.get()),
            "findings": self.findings_text.get("1.0", "end-1c").strip(),
        }

    def _validate(self, d):
        if not d["scan_id"]:
            messagebox.showerror("Validation", "Please select a radiology scan.")
            return False
        if not d["radiologist_id"]:
            messagebox.showerror("Validation", "Please select a radiologist.")
            return False
        if not d["report_date"]:
            messagebox.showerror("Validation", "Report date is required.")
            return False
        if not validate_date(d["report_date"]):
            messagebox.showerror("Validation", "Invalid date format (YYYY-MM-DD).")
            return False
        return True

    def _clear(self, keep_selection=False):
        self.scan_var.set("")
        self.radiologist_var.set("")
        self.date_var.set("")
        self.findings_text.delete("1.0", "end")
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
            add_report(d["scan_id"], d["radiologist_id"], d["report_date"], d["findings"])
            messagebox.showinfo("Success", "Report added successfully!")
            self._clear()
            self._load_data()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add report:\n{e}")

    def _update(self):
        if not self.selected_id:
            messagebox.showerror("Error", "Please select a report to update.")
            return
        d = self._get_form()
        if not self._validate(d):
            return
        try:
            update_report(self.selected_id, d["scan_id"], d["radiologist_id"],
                         d["report_date"], d["findings"])
            messagebox.showinfo("Success", "Report updated successfully!")
            self._clear()
            self._load_data()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update report:\n{e}")

    def _delete(self):
        if not self.selected_id:
            messagebox.showerror("Error", "Please select a report to delete.")
            return
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this report?"):
            try:
                delete_report(self.selected_id)
                messagebox.showinfo("Success", "Report deleted successfully!")
                self._clear()
                self._load_data()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete report:\n{e}")
