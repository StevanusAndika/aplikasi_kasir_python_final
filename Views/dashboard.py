import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime, timedelta
from PIL import Image, ImageTk
import os
import sys
import threading
from tkinter import filedialog

# Add path to Models directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from Models.barang import Barang
from Models.pelanggan import Pelanggan
from Models.penjualan import Penjualan, DetailPenjualan
from Models.utils import (
    format_rupiah,
    hitung_diskon,
    hitung_pajak,
    hitung_grand_total,
    hitung_kembalian,
    hanya_angka,
    buat_data_penjualan,
    parse_rupiah
)

class ScrollableDashboard(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        self.canvas = tk.Canvas(self, borderwidth=0, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ctk.CTkFrame(self.canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )  # This closing parenthesis was missing
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

class DashboardKasir:
    def __init__(self, master, user_data=None):
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.master = master
        self.master.title("Dashboard Kasir Minimarket IPWUA")
        self.master.geometry("1366x768")
        self.master.minsize(1000, 700)
        
        self.container = ScrollableDashboard(self.master)
        self.container.pack(fill="both", expand=True)
        self.main_frame = self.container.scrollable_frame
        
        self.barang_model = Barang()
        self.pelanggan_model = Pelanggan()
        self.penjualan_model = Penjualan()
        self.detail_model = DetailPenjualan()

        self.cart = []
        self.user_data = user_data
        self.subtotal = 0
        self.diskon = 0
        self.pajak = 0
        self.grand_total = 0

        self.load_images()
        self.create_widgets()
        self.main_frame.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_mousewheel(self, event):
        self.container.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def load_images(self):
        try:
            logo_path = os.path.join(os.path.dirname(__file__), '..', 'static', 'logo.png')
            self.logo_image = Image.open(logo_path)
            self.logo_image = self.logo_image.resize((150, 50), Image.LANCZOS)
            self.logo_photo = ImageTk.PhotoImage(self.logo_image)
        except Exception as e:
            print(f"Failed to load images: {e}")
            self.logo_photo = None

    def create_widgets(self):
        self.create_header()
        self.create_transaction_form()
        self.create_product_table()
        self.create_payment_footer()
        
        self.master.bind("<F2>", lambda event: self.toggle_customer_search())
        self.master.bind("<F3>", lambda event: self.entry_kode.focus())
        self.master.bind("<F5>", lambda event: self.reset_transaction())

    def create_header(self):
        header_frame = ctk.CTkFrame(self.main_frame, fg_color="white", height=80)
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        header_frame.grid_columnconfigure(1, weight=1)

        if self.logo_photo:
            logo_label = tk.Label(header_frame, image=self.logo_photo, bg="white")
            logo_label.grid(row=0, column=0, rowspan=2, padx=10, sticky="w")

        title_label = ctk.CTkLabel(
            header_frame,
            text="SISTEM KASIR MINIMARKET IPWUA",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#2B7EC1"
        )
        title_label.grid(row=0, column=1, sticky="w", padx=10)

        user_info = f"User: {self.user_data.get('username', 'Guest')}"
        date_info = datetime.now().strftime("%d/%m/%Y %H:%M")
        
        info_label = ctk.CTkLabel(
            header_frame,
            text=f"{user_info} | {date_info}",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        info_label.grid(row=1, column=1, sticky="w", padx=10)

        logout_btn = ctk.CTkButton(
            header_frame,
            text="Logout",
            command=self.logout,
            width=100,
            fg_color="#F44336",
            hover_color="#D32F2F"
        )
        logout_btn.grid(row=0, column=3, padx=10, pady=5, sticky="e")

    def create_transaction_form(self):
        form_frame = ctk.CTkFrame(self.main_frame, fg_color="white")
        form_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
        form_frame.grid_columnconfigure(3, weight=1)

        # Date
        ctk.CTkLabel(form_frame, text="Tanggal:").grid(
            row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry_tanggal = ctk.CTkEntry(form_frame, width=150)
        self.entry_tanggal.insert(0, datetime.now().strftime("%d/%m/%Y %H:%M"))
        self.entry_tanggal.configure(state="readonly")
        self.entry_tanggal.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        # Customer
        ctk.CTkLabel(form_frame, text="Pelanggan:").grid(
            row=0, column=2, padx=5, pady=5, sticky="e")
        
        self.customer_input_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        self.customer_input_frame.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
        self.customer_input_frame.grid_columnconfigure(0, weight=1)
        
        self.entry_pelanggan = ctk.CTkEntry(self.customer_input_frame)
        self.entry_pelanggan.grid(row=0, column=0, sticky="ew")
        
        # Customer search button
        self.btn_cari_pelanggan = ctk.CTkButton(
            form_frame,
            text="Cari (F2)",
            command=self.toggle_customer_search,
            width=120,
            fg_color="#2196F3",
            hover_color="#1976D2"
        )
        self.btn_cari_pelanggan.grid(row=0, column=4, padx=5, pady=5)

        # Payment method
        ctk.CTkLabel(form_frame, text="Pembayaran:").grid(
            row=1, column=0, padx=5, pady=5, sticky="w")
        self.combo_pembayaran = ctk.CTkComboBox(
            form_frame,
            values=["TUNAI", "KREDIT"],
            width=150
        )
        self.combo_pembayaran.set("TUNAI")
        self.combo_pembayaran.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        # Cashier
        ctk.CTkLabel(form_frame, text="Kasir:").grid(
            row=1, column=2, padx=5, pady=5, sticky="e")
        self.entry_kasir = ctk.CTkEntry(form_frame, width=250)
        if self.user_data:
            self.entry_kasir.insert(0, self.user_data.get("username", ""))
        self.entry_kasir.configure(state="readonly")
        self.entry_kasir.grid(row=1, column=3, padx=5, pady=5, sticky="ew")

        # Customer search frame
        self.customer_search_frame = ctk.CTkFrame(self.main_frame)
        self.customer_search_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=5)
        self.customer_search_frame.grid_remove()

        # Search options
        self.search_option = tk.StringVar(value="nama")
        
        search_option_frame = ctk.CTkFrame(self.customer_search_frame, fg_color="transparent")
        search_option_frame.pack(fill="x", padx=5, pady=5)
        
        ctk.CTkRadioButton(
            search_option_frame,
            text="Cari berdasarkan Nama",
            variable=self.search_option,
            value="nama",
            command=self.update_search_placeholder
        ).pack(side="left", padx=5)
        
        ctk.CTkRadioButton(
            search_option_frame,
            text="Cari berdasarkan No. HP",
            variable=self.search_option,
            value="no_hp",
            command=self.update_search_placeholder
        ).pack(side="left", padx=5)

        # Search components
        search_entry_frame = ctk.CTkFrame(self.customer_search_frame, fg_color="transparent")
        search_entry_frame.pack(fill="x", padx=5, pady=5)
        
        self.entry_search = ctk.CTkEntry(
            search_entry_frame,
            placeholder_text="Masukkan nama pelanggan"
        )
        self.entry_search.pack(side="left", fill="x", expand=True, padx=5)
        
        self.btn_search = ctk.CTkButton(
            search_entry_frame,
            text="Cari",
            command=self.search_customer,
            width=80
        )
        self.btn_search.pack(side="left", padx=5)

        # Customer list
        self.listbox_pelanggan = tk.Listbox(
            self.customer_search_frame,
            height=5,
            font=("Arial", 12)
        )
        self.listbox_pelanggan.pack(fill="x", padx=5, pady=5)
        self.listbox_pelanggan.bind("<Double-Button-1>", self.select_customer)

        # Product input frame
        product_input_frame = ctk.CTkFrame(self.main_frame, fg_color="white")
        product_input_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=10)
        
        # Grid configuration
        for i in range(5):
            product_input_frame.grid_columnconfigure(i, weight=1 if i in [1, 3] else 0)

        # Product code input
        ctk.CTkLabel(product_input_frame, text="Kode Barang:").grid(
            row=0, column=0, padx=5, sticky="w")
        self.entry_kode = ctk.CTkEntry(product_input_frame)
        self.entry_kode.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        self.entry_kode.bind("<KeyRelease>", self.show_product_suggestions)
        self.entry_kode.bind("<Return>", lambda e: self.entry_jumlah.focus())

        # Quantity input
        ctk.CTkLabel(product_input_frame, text="Jumlah:").grid(
            row=0, column=2, padx=5, sticky="e")
        self.entry_jumlah = ctk.CTkEntry(product_input_frame, width=100)
        self.entry_jumlah.insert(0, "1")
        self.entry_jumlah.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
        self.entry_jumlah.bind("<KeyPress>", hanya_angka)
        self.entry_jumlah.bind("<Return>", lambda e: self.add_product())

        # Add button
        self.btn_tambah = ctk.CTkButton(
            product_input_frame,
            text="Tambah (Enter)",
            command=self.add_product,
            width=120,
            fg_color="#4CAF50",
            hover_color="#388E3C"
        )
        self.btn_tambah.grid(row=0, column=4, padx=5, pady=5)

        # Product suggestions listbox
        self.listbox_suggest = tk.Listbox(
            product_input_frame,
            height=4,
            font=("Arial", 11)
        )
        self.listbox_suggest.grid(
            row=1, column=0, columnspan=5,
            sticky="ew", padx=5, pady=5
        )
        self.listbox_suggest.bind("<Double-Button-1>", self.select_suggestion)

    def update_search_placeholder(self):
        if self.search_option.get() == "nama":
            self.entry_search.configure(placeholder_text="Masukkan nama pelanggan")
        else:
            self.entry_search.configure(placeholder_text="Masukkan nomor HP")

    def create_product_table(self):
        table_frame = ctk.CTkFrame(self.main_frame, fg_color="white")
        table_frame.grid(row=4, column=0, sticky="nsew", padx=10, pady=5)
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        style = ttk.Style()
        style.theme_use("default")
        
        style.configure("Treeview",
            background="#ffffff",
            foreground="black",
            rowheight=30,
            fieldbackground="#ffffff",
            borderwidth=0,
            highlightthickness=0
        )
        style.configure("Treeview.Heading",
            background="#2B7EC1",
            foreground="white",
            font=('Arial', 10, 'bold'),
            padding=5,
            relief="flat"
        )
        style.map("Treeview.Heading",
            background=[('active', '#1A5276')]
        )

        columns = ("Kode Barang", "Nama Barang", "Jumlah", "Harga", "Total")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=10,
            style="Treeview"
        )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        col_widths = [120, 300, 80, 120, 150]
        for idx, col in enumerate(columns):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=col_widths[idx], anchor='center')

        self.tree.grid(row=0, column=0, sticky="nsew")
        self.setup_context_menu()

    def setup_context_menu(self):
        self.context_menu = tk.Menu(self.master, tearoff=0)
        self.context_menu.add_command(
            label="Hapus Barang",
            command=self.confirm_remove_product
        )
        
        self.tree.bind("<Button-3>", self.show_context_menu)

    def show_context_menu(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)

    def confirm_remove_product(self):
        selected_item = self.tree.selection()
        if not selected_item:
            return

        item_values = self.tree.item(selected_item)['values']
        nama_barang = item_values[1]
        
        if messagebox.askyesno(
            "Konfirmasi Hapus",
            f"Apakah Anda yakin ingin menghapus {nama_barang} dari keranjang?"
        ):
            self.remove_selected_product(selected_item)

    def remove_selected_product(self, selected_item=None):
        if not selected_item:
            selected_item = self.tree.selection()
            if not selected_item:
                return

        item_values = self.tree.item(selected_item)['values']
        kode_barang = item_values[0]
        
        self.tree.delete(selected_item)
        self.cart = [item for item in self.cart if item[0] != kode_barang]
        self.update_totals()

    def create_payment_footer(self):
        footer_frame = ctk.CTkFrame(self.main_frame, fg_color="#f5f5f5", height=180)
        footer_frame.grid(row=5, column=0, sticky="ew", padx=10, pady=(5,10))
        
        for i in range(4):
            footer_frame.grid_columnconfigure(i, weight=1)

        ctk.CTkLabel(footer_frame, text="SUB TOTAL").grid(
            row=0, column=0, padx=5, pady=2, sticky="ew")
        ctk.CTkLabel(footer_frame, text="DISKON").grid(
            row=0, column=1, padx=5, pady=2, sticky="ew")
        ctk.CTkLabel(footer_frame, text="PAJAK (11%)").grid(
            row=0, column=2, padx=5, pady=2, sticky="ew")
        ctk.CTkLabel(footer_frame, text="TOTAL", 
                    font=ctk.CTkFont(weight="bold")).grid(
            row=0, column=3, padx=5, pady=2, sticky="ew")

        self.label_subtotal = ctk.CTkLabel(
            footer_frame, 
            text="Rp 0",
            font=ctk.CTkFont(size=12)
        )
        self.label_subtotal.grid(
            row=1, column=0, padx=5, pady=2, sticky="ew")

        self.label_diskon = ctk.CTkLabel(
            footer_frame, 
            text="Rp 0",
            font=ctk.CTkFont(size=12)
        )
        self.label_diskon.grid(
            row=1, column=1, padx=5, pady=2, sticky="ew")

        self.label_pajak = ctk.CTkLabel(
            footer_frame, 
            text="Rp 0",
            font=ctk.CTkFont(size=12)
        )
        self.label_pajak.grid(
            row=1, column=2, padx=5, pady=2, sticky="ew")

        self.label_grandtotal = ctk.CTkLabel(
            footer_frame, 
            text="Rp 0",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.label_grandtotal.grid(
            row=1, column=3, padx=5, pady=2, sticky="ew")

        payment_frame = ctk.CTkFrame(footer_frame, fg_color="transparent")
        payment_frame.grid(
            row=2, column=0, columnspan=4, 
            sticky="ew", pady=(5,0), padx=5
        )
        payment_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(payment_frame, text="PEMBAYARAN:").grid(
            row=0, column=0, padx=5, sticky="e")
        self.entry_bayar = ctk.CTkEntry(payment_frame)
        self.entry_bayar.grid(
            row=0, column=1, padx=5, sticky="ew")
        self.entry_bayar.bind("<KeyRelease>", self.calculate_change)
        self.entry_bayar.bind("<Return>", self.calculate_change)
        self.entry_bayar.bind("<KeyPress>", hanya_angka)

        ctk.CTkLabel(payment_frame, text="KEMBALIAN:").grid(
            row=0, column=2, padx=10, sticky="e")
        self.label_kembali = ctk.CTkLabel(
            payment_frame, 
            text="Rp 0",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.label_kembali.grid(
            row=0, column=3, padx=5, sticky="w")

        self.button_frame = ctk.CTkFrame(footer_frame, fg_color="transparent")
        self.button_frame.grid(
            row=3, column=0, columnspan=4, 
            sticky="e", pady=5
        )

        self.btn_simpan = ctk.CTkButton(
            self.button_frame,
            text="Simpan Transaksi",
            command=self.save_transaction,
            width=150,
            fg_color="#4CAF50",
            hover_color="#388E3C"
        )
        self.btn_simpan.grid(
            row=0, column=0, padx=5, pady=5)

        self.btn_batal = ctk.CTkButton(
            self.button_frame,
            text="Batal (F5)",
            command=self.reset_transaction,
            width=150,
            fg_color="#F44336",
            hover_color="#D32F2F"
        )
        self.btn_batal.grid(
            row=0, column=1, padx=5, pady=5)

    def update_totals(self):
        subtotal = sum(item[-1] for item in self.cart) if self.cart else 0
        is_pelanggan = bool(self.entry_pelanggan.get().strip())
        diskon = hitung_diskon(subtotal, is_pelanggan)
        pajak = hitung_pajak(subtotal, diskon)
        grand_total = hitung_grand_total(subtotal, diskon, pajak)

        self.subtotal = subtotal
        self.diskon = diskon
        self.pajak = pajak
        self.grand_total = grand_total

        self.label_subtotal.configure(text=format_rupiah(subtotal))
        self.label_diskon.configure(text=format_rupiah(diskon))
        self.label_pajak.configure(text=format_rupiah(pajak))
        self.label_grandtotal.configure(text=format_rupiah(grand_total))

        if self.entry_bayar.get():
            self.calculate_change()

    def calculate_change(self, event=None):
        try:
            bayar = parse_rupiah(self.entry_bayar.get())
        except ValueError:
            bayar = 0
        
        kembali = hitung_kembalian(bayar, self.grand_total if hasattr(self, 'grand_total') else 0)
        self.label_kembali.configure(text=format_rupiah(kembali))

    def save_transaction(self):
        if not self.cart:
            messagebox.showwarning("Kosong", "Tidak ada item untuk disimpan.")
            return

        try:
            bayar = parse_rupiah(self.entry_bayar.get())
        except ValueError:
            messagebox.showerror("Error", "Masukkan jumlah bayar yang valid.")
            return

        if bayar < self.grand_total and self.combo_pembayaran.get() == "TUNAI":
            messagebox.showerror("Error", "Jumlah bayar kurang dari total.")
            return

        data_penjualan = buat_data_penjualan(
            self.entry_pelanggan,
            self.entry_kasir,
            self.combo_pembayaran.get(),
            self.grand_total,
            self.diskon,
            bayar
        )

        data_detail = []
        for (kode, nama, jumlah, satuan, harga, total_item) in self.cart:
            data_detail.append((kode, nama, jumlah, satuan, harga, total_item))

        penjualan_id = self.penjualan_model.create(data_penjualan, data_detail)
        if penjualan_id:
            messagebox.showinfo(
                "Berhasil", 
                f"Transaksi #{penjualan_id} berhasil disimpan!\n"
                f"Kembalian: {format_rupiah(bayar - self.grand_total)}"
            )
            self.reset_transaction()
        else:
            messagebox.showerror("Gagal", "Gagal menyimpan transaksi.")

    def reset_transaction(self, clear_form=True):
        self.tree.delete(*self.tree.get_children())
        self.cart = []
        self.update_totals()
        self.entry_kode.delete(0, tk.END)
        self.entry_jumlah.delete(0, tk.END)
        self.entry_jumlah.insert(0, "1")
        self.label_kembali.configure(text="Rp 0")
        if clear_form:
            self.entry_pelanggan.delete(0, tk.END)
            self.entry_bayar.delete(0, tk.END)
            self.combo_pembayaran.set("TUNAI")
        self.entry_kode.focus()

    def toggle_customer_search(self):
        if self.customer_search_frame.winfo_ismapped():
            self.customer_search_frame.grid_remove()
        else:
            self.customer_search_frame.grid()
            self.entry_search.focus()

    def search_customer(self):
        keyword = self.entry_search.get().strip()
        mode = "Nama" if self.search_option.get() == "nama" else "No Telepon"

        self.listbox_pelanggan.delete(0, tk.END)
        if keyword:
            results = self.pelanggan_model.search(keyword, mode)
            for row in results:
                self.listbox_pelanggan.insert(
                    tk.END, 
                    f"{row['nama_pelanggan']} - {row['no_hp_pelanggan']}"
                )

    def select_customer(self, event):
        selection = self.listbox_pelanggan.get(self.listbox_pelanggan.curselection())
        nama = selection.split(" - ")[0]
        self.entry_pelanggan.delete(0, tk.END)
        self.entry_pelanggan.insert(0, nama)
        self.customer_search_frame.grid_remove()
        self.update_totals()

    def show_product_suggestions(self, event=None):
        keyword = self.entry_kode.get().strip()
        self.listbox_suggest.delete(0, tk.END)
        
        if keyword:
            try:
                results = self.barang_model.search(keyword)
                if not results:
                    self.listbox_suggest.insert(tk.END, "Tidak ditemukan")
                else:
                    for row in results:
                        self.listbox_suggest.insert(
                            tk.END, 
                            f"{row['kode_barang']} - {row['nama_barang']} ({format_rupiah(row['harga_barang'])})"
                        )
            except Exception as e:
                messagebox.showerror("Error", f"Error saat mengambil saran barang:\n{str(e)}")

    def select_suggestion(self, event=None):
        try:
            if self.listbox_suggest.curselection():
                selection = self.listbox_suggest.get(self.listbox_suggest.curselection())
                if " - " in selection:
                    kode = selection.split(" - ")[0]
                    self.entry_kode.delete(0, tk.END)
                    self.entry_kode.insert(0, kode)
                    self.listbox_suggest.delete(0, tk.END)
                    self.entry_jumlah.focus()
        except Exception as e:
            print("Gagal memilih kode barang:", e)

    def add_product(self):
        kode = self.entry_kode.get().strip()
        
        try:
            jumlah = int(self.entry_jumlah.get())
            if jumlah <= 0:
                messagebox.showwarning("Peringatan", "Jumlah harus lebih dari 0")
                return
        except ValueError:
            jumlah = 1

        if not kode:
            messagebox.showwarning("Peringatan", "Masukkan kode barang terlebih dahulu!")
            return

        barang = self.barang_model.get_by_kode(kode)
        if not barang:
            messagebox.showerror("Tidak ditemukan", f"Barang dengan kode {kode} tidak ditemukan.")
            return

        try:
            kode = barang['kode_barang']
            nama = barang['nama_barang']
            satuan = barang['satuan_barang']
            harga = int(barang['harga_barang'])
        except Exception:
            messagebox.showerror("Error", f"Data barang '{nama}' tidak valid.")
            return

        total = harga * jumlah
        
        for i, item in enumerate(self.cart):
            if item[0] == kode:
                new_jumlah = item[2] + jumlah
                new_total = new_jumlah * harga
                
                for child in self.tree.get_children():
                    if self.tree.item(child)['values'][0] == kode:
                        self.tree.item(child, values=(
                            kode, nama, new_jumlah, 
                            format_rupiah(harga), 
                            format_rupiah(new_total)
                        ))
                        break
                
                self.cart[i] = (kode, nama, new_jumlah, satuan, harga, new_total)
                self.update_totals()
                return

        self.tree.insert("", tk.END, values=(
            kode, nama, jumlah, 
            format_rupiah(harga), 
            format_rupiah(total)
        ))
        self.cart.append((kode, nama, jumlah, satuan, harga, total))
        self.update_totals()
        
        self.entry_kode.delete(0, tk.END)
        self.entry_jumlah.delete(0, tk.END)
        self.entry_jumlah.insert(0, "1")
        self.entry_kode.focus()

    def logout(self):
        if messagebox.askyesno("Konfirmasi", "Apakah Anda yakin ingin logout?"):
            self.master.destroy()
            from main import main
            main()

if __name__ == "__main__":
    root = ctk.CTk()
    app = DashboardKasir(root, {"username": "Admin"})
    root.mainloop()