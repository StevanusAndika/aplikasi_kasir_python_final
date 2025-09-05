import tkinter as tk
from Config.db_manager import DBManager
from Views.login import LoginView
from Views.dashboard import DashboardKasir

def launch_dashboard(user_data):
    dashboard_window = tk.Tk()
    app = DashboardKasir(dashboard_window, user_data)
    dashboard_window.mainloop()

if __name__ == "__main__":
    try:
        # Inisialisasi database
        db = DBManager()
        
        #  window login
        root = tk.Tk()
        login_app = LoginView(root, None, db, launch_dashboard)
        root.mainloop()
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'db' in locals():
            db.close_connection()