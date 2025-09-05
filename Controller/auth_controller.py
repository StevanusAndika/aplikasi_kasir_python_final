import bcrypt
from tkinter import messagebox
from Config.db_manager import DBManager

class AuthController:
    def __init__(self, db_manager):
        self.db = db_manager

    @staticmethod
    def hash_password(password: str) -> str:
        if not password:
            raise ValueError("Password tidak boleh kosong.")
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        return hashed.decode('utf-8')

    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        if not password or not hashed:
            return False
        try:
            return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
        except Exception as e:
            print(f"Error verifying password: {e}")
            return False

    def proses_login(self, username_or_email, password, launch_dashboard_callback):
        username_or_email = username_or_email.strip()
        plain_password = password

        if not username_or_email or not plain_password:
            messagebox.showwarning("Peringatan", "Username/email dan password wajib diisi!")
            return False

        # Cari user by username atau email
        user = None
        if '@' in username_or_email:  # Jika input mengandung @, anggap sebagai email
            user = self.db.get_user_by_email(username_or_email)
        else:
            user = self.db.get_user_by_username(username_or_email)

        if user:
            if user['is_lock'] == 'NONACTIVE':
                messagebox.showerror("Gagal", "Akun Anda terkunci. Silakan reset password.")
                return False

            stored_hashed_password = user['password']
            if self.verify_password(plain_password, stored_hashed_password):
                # Reset login attempts jika berhasil login
                self.db.reset_login_attempts(user['username'])
                messagebox.showinfo("Sukses", "Login berhasil!")
                if launch_dashboard_callback:
                    launch_dashboard_callback({
                        "username": user['username'],
                        "email": user['email']
                    })
                return True
            else:
                # Increment login attempt
                attempts_left = 2 - user['login_attempts']
                self.db.increment_login_attempt(user['username'])
                
                if user['login_attempts'] >= 2:
                    self.db.lock_user_account(user['username'])
                    messagebox.showerror("Gagal", "Akun Anda dikunci setelah 3 kali gagal login")
                else:
                    messagebox.showerror("Gagal", f"Password salah. Sisa percobaan: {attempts_left}")
                return False
        else:
            messagebox.showerror("Gagal", "Username/email tidak ditemukan.")
            return False

    def proses_register(self, username, email, password, confirm_password):
        username = username.strip()
        email = email.strip()

        if not all([username, email, password, confirm_password]):
            messagebox.showwarning("Peringatan", "Semua field wajib diisi!")
            return False

        if password != confirm_password:
            messagebox.showerror("Error", "Password dan konfirmasi tidak cocok!")
            return False

        try:
            hashed = self.hash_password(password)
            self.db.register_user(username, hashed, email)
            messagebox.showinfo("Sukses", "Registrasi berhasil! Silakan login.")
            return True
        except Exception as e:
            messagebox.showerror("Gagal", f"Username atau email sudah terdaftar. Error: {str(e)}")
            return False

    def reset_password(self, email):
        email = email.strip()
        if not email:
            messagebox.showwarning("Peringatan", "Masukkan email terlebih dahulu!")
            return None

        user = self.db.get_user_by_email(email)
        if user:
            return user['email']
        else:
            messagebox.showerror("Gagal", "Email tidak ditemukan!")
            return None

    def save_new_password(self, email, new_password, confirm_password):
        if not new_password or not confirm_password:
            messagebox.showwarning("Peringatan", "Semua field harus diisi!")
            return False

        if new_password != confirm_password:
            messagebox.showerror("Error", "Password tidak cocok!")
            return False

        try:
            hashed_new_password = self.hash_password(new_password)
            self.db.update_user_password(email, hashed_new_password)
            messagebox.showinfo("Sukses", "Password berhasil diperbarui! Silakan login.")
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Gagal memperbarui password: {str(e)}")
            return False