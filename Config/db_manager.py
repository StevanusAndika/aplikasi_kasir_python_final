import mysql.connector
from mysql.connector import Error
import bcrypt

class DBManager:
    def __init__(self):
        try:
            self.conn = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                database="DB_S_Kasir"
            )
            self.cursor = self.conn.cursor(dictionary=True)
            print("Koneksi database berhasil dibuat")
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            raise

    # ==================== FUNGSI UNTUK USER ====================
    def register_user(self, username, password, email, is_lock='ACTIVE'):
        try:
            query = "INSERT INTO tb_users (username, password, email, is_lock) VALUES (%s, %s, %s, %s)"
            self.cursor.execute(query, (username, password, email, is_lock))
            self.conn.commit()
            return self.cursor.lastrowid
        except Exception as e:
            self.conn.rollback()
            print(f"Error register_user: {e}")
            raise

    def get_user_by_username(self, username):
        try:
            query = "SELECT id_user, username, password, email, is_lock, login_attempts FROM tb_users WHERE username = %s"
            self.cursor.execute(query, (username,))
            return self.cursor.fetchone()
        except Exception as e:
            print(f"Error get_user_by_username: {e}")
            return None

    def get_user_by_email(self, email):
        try:
            query = "SELECT id_user, username, password, email, is_lock, login_attempts FROM tb_users WHERE email = %s"
            self.cursor.execute(query, (email,))
            return self.cursor.fetchone()
        except Exception as e:
            print(f"Error get_user_by_email: {e}")
            return None

    def update_user_password(self, email, new_password):
        try:
            query = "UPDATE tb_users SET password = %s, login_attempts = 0, is_lock = 'ACTIVE' WHERE email = %s"
            self.cursor.execute(query, (new_password, email))
            self.conn.commit()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Error update_user_password: {e}")
            return False

    def increment_login_attempt(self, username):
        try:
            if not username:
                raise ValueError("Username tidak boleh kosong")
                
            query = "UPDATE tb_users SET login_attempts = login_attempts + 1 WHERE username = %s"
            self.cursor.execute(query, (username,))
            self.conn.commit()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Error increment_login_attempt: {e}")
            return False

    def reset_login_attempts(self, username):
        try:
            query = "UPDATE tb_users SET login_attempts = 0, is_lock = 'ACTIVE' WHERE username = %s"
            self.cursor.execute(query, (username,))
            self.conn.commit()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Error reset_login_attempts: {e}")
            return False

    def lock_user_account(self, username):
        try:
            query = "UPDATE tb_users SET is_lock = 'NONACTIVE' WHERE username = %s"
            self.cursor.execute(query, (username,))
            self.conn.commit()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Error lock_user_account: {e}")
            return False

    # ==================== FUNGSI UNTUK BARANG ====================
    def search_barang(self, keyword):
        try:
            query = """
            SELECT kode_barang, nama_barang, satuan_barang, harga_barang 
            FROM tb_barang 
            WHERE kode_barang LIKE %s OR nama_barang LIKE %s 
            LIMIT 10
            """
            self.cursor.execute(query, (f"%{keyword}%", f"%{keyword}%"))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error pada search_barang: {e}")
            return []

    def get_barang_by_kode(self, kode):
        try:
            query = "SELECT kode_barang, nama_barang, satuan_barang, harga_barang FROM tb_barang WHERE kode_barang = %s"
            self.cursor.execute(query, (kode,))
            return self.cursor.fetchone()
        except Exception as e:
            print(f"Error get_barang_by_kode: {e}")
            return None

    # ==================== FUNGSI UNTUK PELANGGAN ====================
    def search_pelanggan(self, keyword, mode="Nama"):
        try:
            cursor = self.conn.cursor(dictionary=True)
            if mode == "Nama":
                cursor.execute("SELECT id_pelanggan, nama_pelanggan, no_hp_pelanggan FROM tb_pelanggan WHERE nama_pelanggan LIKE %s", (f"%{keyword}%",))
            else:
                cursor.execute("SELECT id_pelanggan, nama_pelanggan, no_hp_pelanggan FROM tb_pelanggan WHERE no_hp_pelanggan LIKE %s", (f"%{keyword}%",))
            return cursor.fetchall()
        except Exception as e:
            print(f"Error search_pelanggan: {e}")
            return []

            # Dalam class DBManager
        def update_barang(self, kode_barang, nama_barang, satuan_barang, harga_barang):
            try:
                query = """
                UPDATE tb_barang 
                SET nama_barang = %s, satuan_barang = %s, harga_barang = %s 
                WHERE kode_barang = %s
                """
                self.cursor.execute(query, (nama_barang, satuan_barang, harga_barang, kode_barang))
                self.conn.commit()
                return True
            except Exception as e:
                self.conn.rollback()
                print(f"Error update_barang: {e}")
                return False

    # ==================== FUNGSI UNTUK PENJUALAN ====================
    def simpan_transaksi(self, data_penjualan, data_detail):
        try:
            # Simpan data penjualan
            query_penjualan = """
            INSERT INTO tb_penjualan (
                tanggal_penjualan, nama_pelanggan, nama_kasir, jenis_pembayaran, 
                total_penjualan, diskon, bayar, kembali
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            self.cursor.execute(query_penjualan, data_penjualan)
            penjualan_id = self.cursor.lastrowid

            # Simpan detail penjualan
            for detail in data_detail:
                query_detail = """
                INSERT INTO tb_detail_penjualan (
                    id_penjualan, kode_barang, nama_barang, jumlah_barang, 
                    satuan_barang, harga_barang, total
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                self.cursor.execute(query_detail, (penjualan_id, *detail))

            self.conn.commit()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Error simpan_transaksi: {e}")
            return False

    def close_connection(self):
        try:
            if self.conn.is_connected():
                self.cursor.close()
                self.conn.close()
                print("Koneksi database ditutup")
        except Exception as e:
            print(f"Error close_connection: {e}")