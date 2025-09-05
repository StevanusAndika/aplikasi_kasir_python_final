import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageTk
import os
from Controller.auth_controller import AuthController

class LoginView:
    def __init__(self, master, controller, db_manager, launch_dashboard_callback):
        self.master = master
        self.controller = controller
        self.db_manager = db_manager
        self.launch_dashboard = launch_dashboard_callback
        self.current_email = None

        # Konfigurasi window
        self.master.title("Login Kasir Minimarket IPWUA")
        self.master.geometry("800x700")
        self.master.resizable(False, False)
        self.master.configure(bg="#f5f5f5")
        
        # Set tema
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("green")

        # Frame utama dengan shadow effect
        self.main_frame = ctk.CTkFrame(
            master=self.master, 
            corner_radius=15,
            border_width=1,
            border_color="#e0e0e0"
        )
        self.main_frame.pack(padx=40, pady=40, fill="both", expand=True)

        # Load logo
        self.load_logo()

        # Bind tombol keyboard
        self.master.bind('<Control-r>', lambda event: self.build_register())
        self.master.bind('<Return>', lambda event: self.handle_login())

        # Bangun tampilan login awal
        self.build_login()

    def load_logo(self):
        try:
            # Try to load logo from static folder
            logo_path = os.path.join("static", "logo.png")
            self.logo_image = Image.open(logo_path)
            
            # Resize logo while maintaining aspect ratio
            max_size = (200, 200)
            self.logo_image.thumbnail(max_size, Image.LANCZOS)
            
            self.logo_photo = ImageTk.PhotoImage(self.logo_image)
        except Exception as e:
            print(f"Error loading logo: {e}")
            # Create a placeholder if logo not found
            self.logo_photo = None

    def clear_widgets(self, frame=None):
        """Clear all widgets from the given frame (defaults to main_frame)"""
        if frame is None:
            frame = self.main_frame
        
        # Destroy all widgets in the frame
        for widget in frame.winfo_children():
            widget.destroy()
            
        # If frame is a CTkFrame with grid configuration, reset it
        if isinstance(frame, (ctk.CTkFrame, ctk.CTk)):
            for i in range(frame.grid_size()[0]):
                frame.grid_columnconfigure(i, weight=0)
            for i in range(frame.grid_size()[1]):
                frame.grid_rowconfigure(i, weight=0)

    def clear_frame(self):
        """Alias for clear_widgets for backward compatibility"""
        self.clear_widgets()

    def build_login(self):
        self.clear_widgets()
        
        # Configure grid layout
        self.main_frame.grid_columnconfigure(0, weight=1)
        for i in range(7):
            self.main_frame.grid_rowconfigure(i, weight=1)
        
        # Logo display
        if self.logo_photo:
            logo_label = ctk.CTkLabel(
                self.main_frame, 
                image=self.logo_photo,
                text=""
            )
            logo_label.grid(row=0, column=0, pady=(20, 10), sticky="n")
        
        # Judul dengan font yang lebih modern
        title = ctk.CTkLabel(
            self.main_frame, 
            text="Login Kasir", 
            font=ctk.CTkFont(size=24, weight="bold", family="Helvetica"),
            text_color="#2c3e50"
        )
        title.grid(row=1, column=0, pady=(0, 20), sticky="n")

        # Input username dengan ikon
        self.username_entry = ctk.CTkEntry(
            self.main_frame, 
            placeholder_text="Input Username atau Email terdaftar anda",
            width=300,
            height=45,
            corner_radius=10,
            border_width=1,
            border_color="#ddd",
            fg_color="#ffffff",
            text_color="#333333",
            placeholder_text_color="#95a5a6",
            font=ctk.CTkFont(size=14)
        )
        self.username_entry.grid(row=2, column=0, padx=20, pady=5, sticky="ew")

        # Input password dengan ikon
        self.password_entry = ctk.CTkEntry(
            self.main_frame, 
            placeholder_text="Password", 
            show="•",
            width=300,
            height=45,
            corner_radius=10,
            border_width=1,
            border_color="#ddd",
            fg_color="#ffffff",
            text_color="#333333",
            placeholder_text_color="#95a5a6",
            font=ctk.CTkFont(size=14)
        )
        self.password_entry.grid(row=3, column=0, padx=20, pady=5, sticky="ew")

        # Checkbox untuk show password
        self.show_password_var = ctk.BooleanVar(value=False)
        show_password_check = ctk.CTkCheckBox(
            self.main_frame,
            text="Tampilkan Password",
            variable=self.show_password_var,
            command=self.toggle_password_visibility,
            checkbox_width=18,
            checkbox_height=18,
            border_width=2,
            fg_color="#27ae60",
            hover_color="#219653",
            font=ctk.CTkFont(size=12)
        )
        show_password_check.grid(row=4, column=0, padx=20, pady=(5, 10), sticky="w")

        # Tombol login dengan hover effect
        login_button = ctk.CTkButton(
            self.main_frame, 
            text="Login", 
            command=self.handle_login,
            width=300,
            height=45,
            corner_radius=10,
            fg_color="#27ae60",
            hover_color="#219653",
            font=ctk.CTkFont(size=14, weight="bold"),
            border_spacing=10
        )
        login_button.grid(row=5, column=0, padx=20, pady=10, sticky="ew")

        # Frame untuk tombol tambahan
        bottom_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        bottom_frame.grid(row=6, column=0, padx=20, pady=(10, 20), sticky="ew")
        bottom_frame.grid_columnconfigure(0, weight=1)
        bottom_frame.grid_columnconfigure(1, weight=1)

        # Tombol daftar
        register_button = ctk.CTkButton(
            bottom_frame, 
            text="Daftar", 
            command=self.build_register, 
            fg_color="#3498db",
            hover_color="#2980b9",
            width=140,
            height=35,
            corner_radius=8,
            font=ctk.CTkFont(size=12)
        )
        register_button.grid(row=0, column=0, padx=5, sticky="ew")

        # Tombol lupa password
        forgot_button = ctk.CTkButton(
            bottom_frame, 
            text="Lupa Password", 
            command=self.build_forget_password,
            fg_color="#e74c3c",
            hover_color="#c0392b",
            width=140,
            height=35,
            corner_radius=8,
            font=ctk.CTkFont(size=12)
        )
        forgot_button.grid(row=0, column=1, padx=5, sticky="ew")

    def toggle_password_visibility(self):
        if self.show_password_var.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="•")

    def build_register(self):
        self.clear_widgets()
        
        # Configure grid layout
        self.main_frame.grid_columnconfigure(0, weight=1)
        for i in range(9):  # Increased from 8 to 9 to accommodate the new checkbox
            self.main_frame.grid_rowconfigure(i, weight=1)
        
        # Logo display
        if self.logo_photo:
            logo_label = ctk.CTkLabel(
                self.main_frame, 
                image=self.logo_photo,
                text=""
            )
            logo_label.grid(row=0, column=0, pady=(20, 10), sticky="n")
        
        # Judul
        title = ctk.CTkLabel(
            self.main_frame, 
            text="Registrasi Akun", 
            font=ctk.CTkFont(size=24, weight="bold", family="Helvetica"),
            text_color="#2c3e50"
        )
        title.grid(row=1, column=0, pady=(0, 20), sticky="n")

        # Input fields
        entry_config = {
            "width": 300,
            "height": 40,
            "corner_radius": 10,
            "border_width": 1,
            "border_color": "#ddd",
            "fg_color": "#ffffff",
            "text_color": "#333333",
            "placeholder_text_color": "#95a5a6",
            "font": ctk.CTkFont(size=14)
        }

        self.reg_username_entry = ctk.CTkEntry(
            self.main_frame, 
            placeholder_text="Username",
            **entry_config
        )
        self.reg_username_entry.grid(row=2, column=0, padx=20, pady=5, sticky="ew")

        self.reg_email_entry = ctk.CTkEntry(
            self.main_frame, 
            placeholder_text="Email",
            **entry_config
        )
        self.reg_email_entry.grid(row=3, column=0, padx=20, pady=5, sticky="ew")

        self.reg_password_entry = ctk.CTkEntry(
            self.main_frame, 
            placeholder_text="Password", 
            show="•",
            **entry_config
        )
        self.reg_password_entry.grid(row=4, column=0, padx=20, pady=5, sticky="ew")

        self.reg_confirm_entry = ctk.CTkEntry(
            self.main_frame, 
            placeholder_text="Konfirmasi Password", 
            show="•",
            **entry_config
        )
        self.reg_confirm_entry.grid(row=5, column=0, padx=20, pady=5, sticky="ew")

        # Checkbox untuk show password pada registrasi
        self.show_reg_password_var = ctk.BooleanVar(value=False)
        show_reg_password_check = ctk.CTkCheckBox(
            self.main_frame,
            text="Tampilkan Password",
            variable=self.show_reg_password_var,
            command=self.toggle_reg_password_visibility,
            checkbox_width=18,
            checkbox_height=18,
            border_width=2,
            fg_color="#27ae60",
            hover_color="#219653",
            font=ctk.CTkFont(size=12)
        )
        show_reg_password_check.grid(row=6, column=0, padx=20, pady=(5, 10), sticky="w")

        # Tombol daftar
        register_button = ctk.CTkButton(
            self.main_frame, 
            text="Daftar Sekarang", 
            command=self.handle_register,
            width=300,
            height=45,
            corner_radius=10,
            fg_color="#27ae60",
            hover_color="#219653",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        register_button.grid(row=7, column=0, padx=20, pady=15, sticky="ew")

        # Tombol kembali
        back_button = ctk.CTkButton(
            self.main_frame, 
            text="Kembali ke Login", 
            command=self.build_login,
            width=300,
            height=35,
            corner_radius=8,
            fg_color="#95a5a6",
            hover_color="#7f8c8d",
            font=ctk.CTkFont(size=12)
        )
        back_button.grid(row=8, column=0, padx=20, pady=(0, 10), sticky="ew")

    def toggle_reg_password_visibility(self):
        if self.show_reg_password_var.get():
            self.reg_password_entry.configure(show="")
            self.reg_confirm_entry.configure(show="")
        else:
            self.reg_password_entry.configure(show="•")
            self.reg_confirm_entry.configure(show="•")

    def build_forget_password(self):
        self.clear_widgets()
        
        # Configure grid layout
        self.main_frame.grid_columnconfigure(0, weight=1)
        for i in range(5):
            self.main_frame.grid_rowconfigure(i, weight=1)
        
        # Logo display
        if self.logo_photo:
            logo_label = ctk.CTkLabel(
                self.main_frame, 
                image=self.logo_photo,
                text=""
            )
            logo_label.grid(row=0, column=0, pady=(20, 10), sticky="n")
        
        # Judul
        title = ctk.CTkLabel(
            self.main_frame, 
            text="Reset Password", 
            font=ctk.CTkFont(size=24, weight="bold", family="Helvetica"),
            text_color="#2c3e50"
        )
        title.grid(row=1, column=0, pady=(0, 20), sticky="n")

        # Deskripsi
        desc = ctk.CTkLabel(
            self.main_frame, 
            text="Masukkan email Anda untuk menerima link reset password",
            font=ctk.CTkFont(size=12),
            text_color="#7f8c8d",
            wraplength=300
        )
        desc.grid(row=2, column=0, pady=(0, 10), sticky="n")

        # Input email
        self.forget_email_entry = ctk.CTkEntry(
            self.main_frame, 
            placeholder_text="Alamat Email",
            width=300,
            height=45,
            corner_radius=10,
            border_width=1,
            border_color="#ddd",
            fg_color="#ffffff",
            text_color="#333333",
            placeholder_text_color="#95a5a6",
            font=ctk.CTkFont(size=14)
        )
        self.forget_email_entry.grid(row=3, column=0, padx=20, pady=10, sticky="ew")

        # Frame untuk tombol
        button_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        button_frame.grid(row=4, column=0, padx=20, pady=(10, 20), sticky="ew")
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)

        # Tombol lanjut
        submit_button = ctk.CTkButton(
            button_frame, 
            text="Kirim Link", 
            command=self.handle_forget_password,
            width=140,
            height=40,
            corner_radius=8,
            fg_color="#3498db",
            hover_color="#2980b9",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        submit_button.grid(row=0, column=0, padx=5, sticky="ew")

        # Tombol kembali
        back_button = ctk.CTkButton(
            button_frame, 
            text="Kembali", 
            command=self.build_login,
            width=140,
            height=40,
            corner_radius=8,
            fg_color="#95a5a6",
            hover_color="#7f8c8d",
            font=ctk.CTkFont(size=12)
        )
        back_button.grid(row=0, column=1, padx=5, sticky="ew")

    def build_reset_password(self):
        self.clear_widgets()
        
        # Configure grid layout
        self.main_frame.grid_columnconfigure(0, weight=1)
        for i in range(7):  # Changed from 6 to 7 to accommodate the login button
            self.main_frame.grid_rowconfigure(i, weight=1)
        
        # Logo display
        if self.logo_photo:
            logo_label = ctk.CTkLabel(
                self.main_frame, 
                image=self.logo_photo,
                text=""
            )
            logo_label.grid(row=0, column=0, pady=(20, 10), sticky="n")
        
        # Judul
        title = ctk.CTkLabel(
            self.main_frame, 
            text="Password Baru", 
            font=ctk.CTkFont(size=24, weight="bold", family="Helvetica"),
            text_color="#2c3e50"
        )
        title.grid(row=1, column=0, pady=(0, 20), sticky="n")

        # Input fields
        entry_config = {
            "width": 300,
            "height": 45,
            "corner_radius": 10,
            "border_width": 1,
            "border_color": "#ddd",
            "fg_color": "#ffffff",
            "text_color": "#333333",
            "placeholder_text_color": "#95a5a6",
            "font": ctk.CTkFont(size=14)
        }

        self.reset_new_entry = ctk.CTkEntry(
            self.main_frame, 
            placeholder_text="Password Baru", 
            show="•",
            **entry_config
        )
        self.reset_new_entry.grid(row=2, column=0, padx=20, pady=5, sticky="ew")

        self.reset_confirm_entry = ctk.CTkEntry(
            self.main_frame, 
            placeholder_text="Konfirmasi Password", 
            show="•",
            **entry_config
        )
        self.reset_confirm_entry.grid(row=3, column=0, padx=20, pady=5, sticky="ew")

        # Checkbox untuk show password
        self.show_reset_password_var = ctk.BooleanVar(value=False)
        show_password_check = ctk.CTkCheckBox(
            self.main_frame,
            text="Tampilkan Password",
            variable=self.show_reset_password_var,
            command=self.toggle_reset_password_visibility,
            checkbox_width=18,
            checkbox_height=18,
            border_width=2,
            fg_color="#27ae60",
            hover_color="#219653",
            font=ctk.CTkFont(size=12)
        )
        show_password_check.grid(row=4, column=0, padx=20, pady=(5, 10), sticky="w")

        # Tombol simpan
        save_button = ctk.CTkButton(
            self.main_frame, 
            text="Simpan Password", 
            command=self.handle_reset_password,
            width=300,
            height=45,
            corner_radius=10,
            fg_color="#27ae60",
            hover_color="#219653",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        save_button.grid(row=5, column=0, padx=20, pady=15, sticky="ew")

        # Tombol login
        login_button = ctk.CTkButton(
            self.main_frame, 
            text="Kembali ke Login", 
            command=self.build_login,
            width=300,
            height=35,
            corner_radius=8,
            fg_color="#3498db",
            hover_color="#2980b9",
            font=ctk.CTkFont(size=12)
        )
        login_button.grid(row=6, column=0, padx=20, pady=(0, 10), sticky="ew")

    def toggle_reset_password_visibility(self):
        if self.show_reset_password_var.get():
            self.reset_new_entry.configure(show="")
            self.reset_confirm_entry.configure(show="")
        else:
            self.reset_new_entry.configure(show="•")
            self.reset_confirm_entry.configure(show="•")

    def handle_login(self):
        username_or_email = self.username_entry.get()  # Ubah nama variabel
        password = self.password_entry.get()
        
        auth_controller = AuthController(self.db_manager)
        auth_controller.proses_login(username_or_email, password, self.launch_dashboard)

    def handle_register(self):
        username = self.reg_username_entry.get()
        email = self.reg_email_entry.get()
        password = self.reg_password_entry.get()
        confirm = self.reg_confirm_entry.get()
        
        auth_controller = AuthController(self.db_manager)
        if auth_controller.proses_register(username, email, password, confirm):
            self.build_login()

    def handle_forget_password(self):
        email = self.forget_email_entry.get()
        
        auth_controller = AuthController(self.db_manager)
        self.current_email = auth_controller.reset_password(email)
        if self.current_email:
            self.build_reset_password()

    def handle_reset_password(self):
        new_password = self.reset_new_entry.get()
        confirm_password = self.reset_confirm_entry.get()
        
        auth_controller = AuthController(self.db_manager)
        if auth_controller.save_new_password(self.current_email, new_password, confirm_password):
            self.build_login()