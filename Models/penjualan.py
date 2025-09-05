from datetime import datetime
from Config.db_manager import DBManager
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
import os

class Penjualan:
    def __init__(self):
        self.db = DBManager()

    def get_all(self):
        try:
            query = """
            SELECT p.*, SUM(dp.jumlah_barang) as total_item 
            FROM tb_penjualan p
            LEFT JOIN tb_detail_penjualan dp ON p.id_penjualan = dp.id_penjualan
            GROUP BY p.id_penjualan
            ORDER BY p.tanggal_penjualan DESC
            """
            self.db.cursor.execute(query)
            return self.db.cursor.fetchall()
        except Exception as e:
            print(f"Error get_all penjualan: {e}")
            return []

    def get_by_id(self, id_penjualan):
        try:
            query = """
            SELECT p.*, SUM(dp.jumlah_barang) as total_item 
            FROM tb_penjualan p
            LEFT JOIN tb_detail_penjualan dp ON p.id_penjualan = dp.id_penjualan
            WHERE p.id_penjualan = %s
            GROUP BY p.id_penjualan
            """
            self.db.cursor.execute(query, (id_penjualan,))
            return self.db.cursor.fetchone()
        except Exception as e:
            print(f"Error get_by_id penjualan: {e}")
            return None

    def get_by_date_range(self, start_date, end_date):
        try:
            query = """
            SELECT p.*, SUM(dp.jumlah_barang) as total_item 
            FROM tb_penjualan p
            LEFT JOIN tb_detail_penjualan dp ON p.id_penjualan = dp.id_penjualan
            WHERE p.tanggal_penjualan BETWEEN %s AND %s
            GROUP BY p.id_penjualan
            ORDER BY p.tanggal_penjualan DESC
            """
            self.db.cursor.execute(query, (start_date, end_date))
            return self.db.cursor.fetchall()
        except Exception as e:
            print(f"Error get_by_date_range penjualan: {e}")
            return []

    def create(self, data_penjualan, data_detail):
        try:
            # Simpan data penjualan
            query_penjualan = """
            INSERT INTO tb_penjualan (
                tanggal_penjualan, nama_pelanggan, nama_kasir, jenis_pembayaran, 
                total_penjualan, diskon, bayar, kembali
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            self.db.cursor.execute(query_penjualan, data_penjualan)
            penjualan_id = self.db.cursor.lastrowid

            # Simpan detail penjualan
            for detail in data_detail:
                query_detail = """
                INSERT INTO tb_detail_penjualan (
                    id_penjualan, kode_barang, nama_barang, jumlah_barang, 
                    satuan_barang, harga_barang, total
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                self.db.cursor.execute(query_detail, (penjualan_id, *detail))

            self.db.conn.commit()
            return penjualan_id
        except Exception as e:
            self.db.conn.rollback()
            print(f"Error create penjualan: {e}")
            return None

    def get_detail(self, id_penjualan):
        try:
            query = """
            SELECT * FROM tb_detail_penjualan 
            WHERE id_penjualan = %s
            ORDER BY id_detail_penjualan
            """
            self.db.cursor.execute(query, (id_penjualan,))
            return self.db.cursor.fetchall()
        except Exception as e:
            print(f"Error get_detail penjualan: {e}")
            return []

    def export_to_excel(self, start_date, end_date, output_path=None):
        """Export data penjualan ke Excel berdasarkan rentang tanggal"""
        try:
            # Get data penjualan
            penjualan_data = self.get_by_date_range(start_date, end_date)
            
            if not penjualan_data:
                return False, "Tidak ada data penjualan pada rentang tanggal tersebut"

            # Create workbook and worksheet
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Data Penjualan"

            # Styling
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")
            header_alignment = Alignment(horizontal="center", vertical="center")
            thin_border = Border(left=Side(style='thin'), 
                                right=Side(style='thin'), 
                                top=Side(style='thin'), 
                                bottom=Side(style='thin'))

            # Write headers
            headers = [
                "No", "ID Penjualan", "Tanggal", "Pelanggan", "Kasir",
                "Jenis Pembayaran", "Total Item", "Subtotal", 
                "Diskon", "Pajak", "Total", "Bayar", "Kembali"
            ]
            
            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col_num, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
                cell.border = thin_border
                ws.column_dimensions[openpyxl.utils.get_column_letter(col_num)].width = 15

            # Write data
            for row_num, penjualan in enumerate(penjualan_data, 2):
                ws.cell(row=row_num, column=1, value=row_num-1).border = thin_border
                ws.cell(row=row_num, column=2, value=penjualan['id_penjualan']).border = thin_border
                ws.cell(row=row_num, column=3, value=penjualan['tanggal_penjualan'].strftime("%d/%m/%Y %H:%M")).border = thin_border
                ws.cell(row=row_num, column=4, value=penjualan['nama_pelanggan'] or "-").border = thin_border
                ws.cell(row=row_num, column=5, value=penjualan['nama_kasir']).border = thin_border
                ws.cell(row=row_num, column=6, value=penjualan['jenis_pembayaran']).border = thin_border
                ws.cell(row=row_num, column=7, value=penjualan['total_item']).border = thin_border
                ws.cell(row=row_num, column=8, value=penjualan['total_penjualan']).border = thin_border
                ws.cell(row=row_num, column=9, value=penjualan['diskon']).border = thin_border
                ws.cell(row=row_num, column=10, value=float(penjualan['total_penjualan']) * 0.11).border = thin_border  # Pajak 11%
                ws.cell(row=row_num, column=11, value=float(penjualan['total_penjualan']) * 1.11).border = thin_border  # Total + Pajak
                ws.cell(row=row_num, column=12, value=penjualan['bayar']).border = thin_border
                ws.cell(row=row_num, column=13, value=penjualan['kembali']).border = thin_border

            # Format numbers
            for row in ws.iter_rows(min_row=2, max_col=13, max_row=len(penjualan_data)+1):
                for cell in row[7:]:  # Column H (8) onwards
                    if isinstance(cell.value, (int, float)):
                        cell.number_format = '#,##0'

            # Auto-fit columns
            for col in ws.columns:
                max_length = 0
                column = col[0].column_letter
                for cell in col:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = (max_length + 2)
                ws.column_dimensions[column].width = adjusted_width if adjusted_width > 15 else 15

            # Save file
            if not output_path:
                output_path = f"Laporan_Penjualan_{start_date}_to_{end_date}.xlsx"
            
            wb.save(output_path)
            return True, output_path

        except Exception as e:
            print(f"Error exporting to Excel: {e}")
            return False, str(e)

class DetailPenjualan:
    def __init__(self):
        self.db = DBManager()

    def get_by_penjualan(self, id_penjualan):
        try:
            query = """
            SELECT dp.*, b.satuan_barang 
            FROM tb_detail_penjualan dp
            LEFT JOIN tb_barang b ON dp.kode_barang = b.kode_barang
            WHERE dp.id_penjualan = %s
            """
            self.db.cursor.execute(query, (id_penjualan,))
            return self.db.cursor.fetchall()
        except Exception as e:
            print(f"Error get_by_penjualan detail: {e}")
            return []