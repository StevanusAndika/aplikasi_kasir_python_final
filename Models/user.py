import bcrypt
from Config.db_manager import DBManager

class User:
    def __init__(self):
        self.db = DBManager()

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

    def get_all(self):
        try:
            query = "SELECT id_user, username, email, is_lock FROM tb_users ORDER BY username"
            self.db.cursor.execute(query)
            return self.db.cursor.fetchall()
        except Exception as e:
            print(f"Error get_all user: {e}")
            return []

    def get_by_username(self, username):
        try:
            query = """
            SELECT id_user, username, password, email, is_lock, login_attempts 
            FROM tb_users 
            WHERE username = %s
            """
            self.db.cursor.execute(query, (username,))
            return self.db.cursor.fetchone()
        except Exception as e:
            print(f"Error get_by_username user: {e}")
            return None

    def get_by_email(self, email):
        try:
            query = """
            SELECT id_user, username, password, email, is_lock, login_attempts 
            FROM tb_users 
            WHERE email = %s
            """
            self.db.cursor.execute(query, (email,))
            return self.db.cursor.fetchone()
        except Exception as e:
            print(f"Error get_by_email user: {e}")
            return None

    def create(self, username, password, email, is_lock='ACTIVE'):
        try:
            hashed_password = self.hash_password(password)
            query = """
            INSERT INTO tb_users (username, password, email, is_lock)
            VALUES (%s, %s, %s, %s)
            """
            self.db.cursor.execute(query, (username, hashed_password, email, is_lock))
            self.db.conn.commit()
            return self.db.cursor.lastrowid
        except Exception as e:
            print(f"Error create user: {e}")
            self.db.conn.rollback()
            return None

    def update_password(self, email, new_password):
        try:
            hashed_password = self.hash_password(new_password)
            query = """
            UPDATE tb_users 
            SET password = %s, login_attempts = 0, is_lock = 'ACTIVE' 
            WHERE email = %s
            """
            self.db.cursor.execute(query, (hashed_password, email))
            self.db.conn.commit()
            return True
        except Exception as e:
            print(f"Error update_password user: {e}")
            self.db.conn.rollback()
            return False

    def increment_login_attempt(self, username):
        try:
            query = """
            UPDATE tb_users 
            SET login_attempts = login_attempts + 1 
            WHERE username = %s
            """
            self.db.cursor.execute(query, (username,))
            self.db.conn.commit()
            return True
        except Exception as e:
            print(f"Error increment_login_attempt user: {e}")
            self.db.conn.rollback()
            return False

    def lock_account(self, username):
        try:
            query = """
            UPDATE tb_users 
            SET is_lock = 'NONACTIVE' 
            WHERE username = %s
            """
            self.db.cursor.execute(query, (username,))
            self.db.conn.commit()
            return True
        except Exception as e:
            print(f"Error lock_account user: {e}")
            self.db.conn.rollback()
            return False

    def unlock_account(self, username):
        try:
            query = """
            UPDATE tb_users 
            SET is_lock = 'ACTIVE', login_attempts = 0 
            WHERE username = %s
            """
            self.db.cursor.execute(query, (username,))
            self.db.conn.commit()
            return True
        except Exception as e:
            print(f"Error unlock_account user: {e}")
            self.db.conn.rollback()
            return False