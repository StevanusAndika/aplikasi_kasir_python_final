from datetime import datetime
import re

def format_rupiah(angka):
    """Format angka menjadi string Rupiah"""
    if angka is None:
        return "Rp 0"
    return f"Rp {int(angka):,}".replace(",", ".")

def parse_rupiah(rupiah_str):
    """Parse string Rupiah menjadi integer"""
    if not rupiah_str:
        return 0
    try:
        return int(re.sub(r"[^\d]", "", rupiah_str))
    except:
        return 0

def hitung_diskon(subtotal, is_pelanggan=False):
    """Hitung diskon 5% jika pelanggan"""
    return subtotal * 0.05 if is_pelanggan else 0

def hitung_pajak(subtotal, diskon=0):
    """Hitung pajak 11% dari (subtotal - diskon)"""
    return (subtotal - diskon) * 0.11

def hitung_grand_total(subtotal, diskon=0, pajak=0):
    """Hitung grand total"""
    return subtotal - diskon + pajak

def hitung_kembalian(bayar, grand_total):
    """Hitung kembalian"""
    return max(bayar - grand_total, 0)

def validate_email(email):
    """Validasi format email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def format_tanggal(tanggal, format_output="%d/%m/%Y %H:%M"):
    """Format tanggal ke string"""
    if isinstance(tanggal, str):
        try:
            tanggal = datetime.strptime(tanggal, "%Y-%m-%d %H:%M:%S")
        except:
            return tanggal
    return tanggal.strftime(format_output)

def hanya_angka(event):
    """Validasi input hanya angka"""
    if not event.char.isdigit() and event.keysym not in ("BackSpace", "Delete", "Left", "Right"):
        return "break"
    return None

def buat_data_penjualan(entry_pelanggan, entry_kasir, metode, total, diskon, bayar):
    """Buat data penjualan untuk disimpan ke database"""
    kembali = hitung_kembalian(bayar, total)
    return (
        datetime.now(),
        entry_pelanggan.get(),
        entry_kasir.get(),
        metode,
        total,
        diskon,
        bayar,
        kembali
    )