from Config.db_manager import DBManager

class Pelanggan:
    def __init__(self):
        self.db = DBManager()

    def get_all(self):
        try:
            query = "SELECT * FROM tb_pelanggan ORDER BY nama_pelanggan"
            self.db.cursor.execute(query)
            return self.db.cursor.fetchall()
        except Exception as e:
            print(f"Error get_all pelanggan: {e}")
            return []

    def get_by_id(self, id_pelanggan):
        try:
            query = "SELECT * FROM tb_pelanggan WHERE id_pelanggan = %s"
            self.db.cursor.execute(query, (id_pelanggan,))
            return self.db.cursor.fetchone()
        except Exception as e:
            print(f"Error get_by_id pelanggan: {e}")
            return None

    def search(self, keyword, mode="Nama"):
        try:
            if mode == "Nama":
                query = """
                SELECT id_pelanggan, nama_pelanggan, no_hp_pelanggan 
                FROM tb_pelanggan 
                WHERE nama_pelanggan LIKE %s
                ORDER BY nama_pelanggan
                """
            else:
                query = """
                SELECT id_pelanggan, nama_pelanggan, no_hp_pelanggan 
                FROM tb_pelanggan 
                WHERE no_hp_pelanggan LIKE %s
                ORDER BY nama_pelanggan
                """
            self.db.cursor.execute(query, (f"%{keyword}%",))
            return self.db.cursor.fetchall()
        except Exception as e:
            print(f"Error search pelanggan: {e}")
            return []

    def create(self, data):
        try:
            query = """
            INSERT INTO tb_pelanggan (nama_pelanggan, no_hp_pelanggan)
            VALUES (%s, %s)
            """
            self.db.cursor.execute(query, data)
            self.db.conn.commit()
            return True
        except Exception as e:
            print(f"Error create pelanggan: {e}")
            self.db.conn.rollback()
            return False

    def update(self, id_pelanggan, data):
        try:
            query = """
            UPDATE tb_pelanggan 
            SET nama_pelanggan = %s, no_hp_pelanggan = %s 
            WHERE id_pelanggan = %s
            """
            self.db.cursor.execute(query, (*data, id_pelanggan))
            self.db.conn.commit()
            return True
        except Exception as e:
            print(f"Error update pelanggan: {e}")
            self.db.conn.rollback()
            return False

    def delete(self, id_pelanggan):
        try:
            query = "DELETE FROM tb_pelanggan WHERE id_pelanggan = %s"
            self.db.cursor.execute(query, (id_pelanggan,))
            self.db.conn.commit()
            return True
        except Exception as e:
            print(f"Error delete pelanggan: {e}")
            self.db.conn.rollback()
            return False