from Config.db_manager import DBManager
from datetime import datetime  
class Barang:
    def __init__(self):
        self.db = DBManager()

    def get_all(self):
        """Get all items from tb_barang sorted by name"""
        try:
            query = "SELECT * FROM tb_barang ORDER BY nama_barang"
            self.db.cursor.execute(query)
            return self.db.cursor.fetchall()
        except Exception as e:
            print(f"Error get_all barang: {e}")
            return []

    def get_by_kode(self, kode):
        """Get single item by its code"""
        try:
            query = """
            SELECT kode_barang, nama_barang, satuan_barang, harga_barang 
            FROM tb_barang 
            WHERE kode_barang = %s
            """
            self.db.cursor.execute(query, (kode,))
            return self.db.cursor.fetchone()
        except Exception as e:
            print(f"Error get_by_kode barang: {e}")
            return None

    def search(self, keyword):
        """Search items by code or name"""
        try:
            query = """
            SELECT kode_barang, nama_barang, satuan_barang, harga_barang 
            FROM tb_barang 
            WHERE kode_barang LIKE %s OR nama_barang LIKE %s 
            ORDER BY nama_barang
            LIMIT 10
            """
            self.db.cursor.execute(query, (f"%{keyword}%", f"%{keyword}%"))
            return self.db.cursor.fetchall()
        except Exception as e:
            print(f"Error search barang: {e}")
            return []

    def create(self, data):
        """Create new item in tb_barang"""
        try:
            query = """
            INSERT INTO tb_barang (kode_barang, nama_barang, satuan_barang, harga_barang)
            VALUES (%s, %s, %s, %s)
            """
            self.db.cursor.execute(query, data)
            self.db.conn.commit()
            return True
        except Exception as e:
            print(f"Error create barang: {e}")
            self.db.conn.rollback()
            return False

    def update(self, kode, data):
        """Update existing item by its code"""
        try:
            query = """
            UPDATE tb_barang 
            SET nama_barang = %s, satuan_barang = %s, harga_barang = %s 
            WHERE kode_barang = %s
            """
            self.db.cursor.execute(query, (*data, kode))
            self.db.conn.commit()
            return True
        except Exception as e:
            print(f"Error update barang: {e}")
            self.db.conn.rollback()
            return False

    def delete(self, kode):
        """Delete item by its code"""
        try:
            # First check if item exists in any transaction
            check_query = """
            SELECT COUNT(*) as count 
            FROM tb_detail_penjualan 
            WHERE kode_barang = %s
            """
            self.db.cursor.execute(check_query, (kode,))
            result = self.db.cursor.fetchone()
            
            if result['count'] > 0:
                return False, "Barang tidak dapat dihapus karena sudah tercatat dalam transaksi"
            
            # If not used in any transaction, proceed with deletion
            delete_query = "DELETE FROM tb_barang WHERE kode_barang = %s"
            self.db.cursor.execute(delete_query, (kode,))
            self.db.conn.commit()
            return True, "Barang berhasil dihapus"
        except Exception as e:
            print(f"Error delete barang: {e}")
            self.db.conn.rollback()
            return False, f"Error: {str(e)}"

    def get_with_stock(self):
        """Get all items with their stock information"""
        try:
            query = """
            SELECT b.*, COALESCE(SUM(s.jumlah), 0) as stok
            FROM tb_barang b
            LEFT JOIN tb_stok s ON b.kode_barang = s.kode_barang
            GROUP BY b.kode_barang
            ORDER BY b.nama_barang
            """
            self.db.cursor.execute(query)
            return self.db.cursor.fetchall()
        except Exception as e:
            print(f"Error get_with_stock: {e}")
            return []

    def update_stock(self, kode_barang, jumlah, operation='in'):
        """Update item stock (in/out)"""
        try:
            # Check if item exists
            item = self.get_by_kode(kode_barang)
            if not item:
                return False, "Barang tidak ditemukan"
            
            # Determine the operation
            if operation not in ['in', 'out']:
                return False, "Operasi stok tidak valid"
            
            # Prepare data for stock transaction
            current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            user = "system"  # You should replace this with actual user from session
            
            if operation == 'in':
                query = """
                INSERT INTO tb_stok (kode_barang, jumlah, tipe, tanggal, user)
                VALUES (%s, %s, 'masuk', %s, %s)
                """
            else:
                # For stock out, check available stock first
                current_stock = self.get_current_stock(kode_barang)
                if current_stock < jumlah:
                    return False, "Stok tidak mencukupi"
                
                query = """
                INSERT INTO tb_stok (kode_barang, jumlah, tipe, tanggal, user)
                VALUES (%s, %s, 'keluar', %s, %s)
                """
            
            self.db.cursor.execute(query, (kode_barang, jumlah, current_datetime, user))
            self.db.conn.commit()
            return True, "Stok berhasil diperbarui"
        except Exception as e:
            self.db.conn.rollback()
            print(f"Error update_stock: {e}")
            return False, f"Error: {str(e)}"

    def get_current_stock(self, kode_barang):
        """Get current stock for an item"""
        try:
            query = """
            SELECT 
                (SELECT COALESCE(SUM(jumlah), 0) FROM tb_stok WHERE kode_barang = %s AND tipe = 'masuk') -
                (SELECT COALESCE(SUM(jumlah), 0) FROM tb_stok WHERE kode_barang = %s AND tipe = 'keluar') as stok
            """
            self.db.cursor.execute(query, (kode_barang, kode_barang))
            result = self.db.cursor.fetchone()
            return result['stok'] if result else 0
        except Exception as e:
            print(f"Error get_current_stock: {e}")
            return 0