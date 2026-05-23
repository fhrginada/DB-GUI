import re
from tkinter import messagebox


def validate_date(date_str):
    """Check YYYY-MM-DD format."""
    return bool(re.match(r"^\d{4}-\d{2}-\d{2}$", date_str.strip()))


def validate_phone(phone):
    """At least 7 digits, optional +/- separators."""
    digits = re.sub(r"[\s\-\+\(\)]", "", phone)
    return digits.isdigit() and len(digits) >= 7


def validate_ssn(ssn):
    """Non-empty and reasonable length."""
    return bool(ssn and 5 <= len(ssn.strip()) <= 20)


def is_positive_number(value):
    """Check that a string is a positive float."""
    try:
        return float(value) > 0
    except (ValueError, TypeError):
        return False


def require_fields(entries_dict):
    """
    Check that every Entry/Text widget in the dict has a non-empty value.
    entries_dict: {label: widget}  widget must support .get() or .get("1.0","end")
    Returns True if all fields are filled, False and shows an error otherwise.
    """
    for label, widget in entries_dict.items():
        try:
            value = widget.get("1.0", "end-1c")   # Text widget
        except TypeError:
            value = widget.get()                   # Entry / Combobox
        if not str(value).strip():
            messagebox.showerror("Validation Error", f"'{label}' is required.")
            widget.focus_set()
            return False
    return True


def clean(entry_widget):
    """Return stripped string from an Entry widget."""
    return entry_widget.get().strip()