import tkinter as tk
from tkinter import messagebox
from database.connection import get_connection
from gui.main_window import MainWindow
 
 
def check_db_connection():
    try:
        conn = get_connection()
        return conn.is_connected()
    except Exception as e:
        messagebox.showerror(
            "Database Error",
            f"Cannot connect to the database.\n\n{e}\n\n"
            "Please check your credentials in database/connection.py"
        )
        return False
 
 
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Hospital Management System")
    root.geometry("1280x720")
    root.minsize(1000, 600)
 
    # Check DB before showing the UI
    if not check_db_connection():
        root.destroy()
    else:
        app = MainWindow(root)
        root.mainloop()
 