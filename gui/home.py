import customtkinter as ctk
from gui.app_style import *

BG = "#ffd18a"
CARD = "#fff8ea"
TEXT = "#5a2d14"
MUTED = "#9b6743"
PRIMARY = "#ff8a2a"
GREEN = "#35c985"
RED = "#ef4444"
YELLOW = "#facc15"
PURPLE = "#8b5cf6"


def home_screen(username="guest", role="user", master=None):
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    apply_app_theme()

    if master is None:
        root = ctk.CTk()
        is_main_window = True
    else:
        root = ctk.CTkToplevel(master)
        is_main_window = False
    make_fullscreen(root, "Pet Care System")
    root.title("Pet Care System")
    root.geometry("1040x680")
    root.configure(fg_color=BG)

    sidebar = ctk.CTkFrame(root, width=240, corner_radius=0, fg_color=SIDEBAR)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    main = ctk.CTkFrame(root, corner_radius=0, fg_color=BG)
    main.pack(side="left", fill="both", expand=True)

    ctk.CTkLabel(
        sidebar,
        text="Pet Care",
        font=ctk.CTkFont(size=26, weight="bold"),
        text_color="white"
    ).pack(anchor="w", padx=22, pady=(28, 2))

    ctk.CTkLabel(
        sidebar,
        text=f"{username} | {role}",
        font=ctk.CTkFont(size=13),
        text_color="#ffe6b8"
    ).pack(anchor="w", padx=22, pady=(0, 22))

    def logout():
        root.destroy()
        if master is not None:
            master.deiconify()
            master.lift()
            master.focus_force()
        else:
            from gui.login import login_screen
            login_screen()
    def open_shop():
        from gui.shop import shop_screen
        shop_screen(username)

    def open_spa():
        from gui.spa import spa_screen
        spa_screen(username)

    def open_hotel():
        from gui.hotel import hotel_screen
        hotel_screen(username)

    def open_cart():
        from gui.cart import cart_screen
        cart_screen(username)

    def open_orders():
        from gui.my_orders import my_orders_screen
        my_orders_screen(username)

    def open_services():
        from gui.my_services import my_services_screen
        my_services_screen(username)

    def open_pets():
        from gui.my_pets import my_pets_screen
        my_pets_screen(username)

    def open_health():
        from gui.health import health_screen
        health_screen(username)

    def open_admin():
        from gui.admin_panel import admin_panel_screen
        admin_panel_screen()

    def nav_button(text, command, color="#7c3a12"):
        btn = ctk.CTkButton(
            sidebar,
            text=text,
            height=42,
            corner_radius=10,
            anchor="w",
            fg_color=color,
            hover_color="#a64f18",
            text_color="white",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=command
        )
        btn.pack(fill="x", padx=16, pady=5)
        return btn

    nav_button("Trang chủ", lambda: None, PRIMARY)
    nav_button("Cửa hàng", open_shop)
    nav_button("Spa", open_spa)
    nav_button("Hotel", open_hotel)
    nav_button("Giỏ hàng", open_cart)
    nav_button("Lịch đặt", open_services)
    nav_button("Đơn đã mua", open_orders)
    nav_button("Thú cưng", open_pets)
    nav_button("Sức khỏe", open_health)

    if role == "admin":
        nav_button("Quản trị", open_admin, "#8b5cf6")

    ctk.CTkButton(
        sidebar,
        text="Đăng xuất",
        height=42,
        corner_radius=10,
        fg_color=RED,
        hover_color="#dc2626",
        font=ctk.CTkFont(size=14, weight="bold"),
        command=logout
    ).pack(fill="x", padx=16, pady=(24, 5), side="bottom")

    header = ctk.CTkFrame(main, height=96, fg_color=BG, corner_radius=0)
    header.pack(fill="x")
    header.pack_propagate(False)

    ctk.CTkLabel(
        header,
        text=f"Xin chào, {username}",
        font=ctk.CTkFont(size=28, weight="bold"),
        text_color=TEXT
    ).pack(anchor="w", padx=28, pady=(24, 2))

    ctk.CTkLabel(
        header,
        text="Chọn nhanh chức năng cần sử dụng",
        font=ctk.CTkFont(size=14),
        text_color=MUTED
    ).pack(anchor="w", padx=28)

    grid = ctk.CTkFrame(main, fg_color="transparent")
    grid.pack(fill="both", expand=True, padx=24, pady=16)

    for i in range(3):
        grid.grid_columnconfigure(i, weight=1)
    for i in range(2):
        grid.grid_rowconfigure(i, weight=1)

    cards = [
        ("Cửa hàng", "Mua thức ăn và phụ kiện", PRIMARY, open_shop),
        ("Spa", "Đặt lịch làm đẹp cho pet", GREEN, open_spa),
        ("Hotel", "Gửi thú cưng theo ngày", PURPLE, open_hotel),
        ("Giỏ hàng", "Xem và thanh toán đơn hàng", YELLOW, open_cart),
        ("Thú cưng", "Quản lý hồ sơ thú cưng", "#42bdf5", open_pets),
        ("Sức khỏe", "Theo dõi triệu chứng và lịch sử", RED, open_health),
    ]

    for idx, (title, desc, color, command) in enumerate(cards):
        row, col = divmod(idx, 3)

        card = ctk.CTkFrame(
            grid,
            corner_radius=18,
            fg_color=CARD,
            border_width=2,
            border_color=BORDER
        )
        card.grid(row=row, column=col, sticky="nsew", padx=10, pady=10)

        accent = ctk.CTkFrame(card, height=6, corner_radius=8, fg_color=color)
        accent.pack(fill="x", padx=16, pady=(16, 10))

        ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=18, pady=(10, 2))

        ctk.CTkLabel(
            card,
            text=desc,
            font=ctk.CTkFont(size=13),
            text_color=MUTED,
            wraplength=220,
            justify="left"
        ).pack(anchor="w", padx=18, pady=(0, 18))

        ctk.CTkButton(
            card,
            text="Mở",
            width=110,
            height=36,
            corner_radius=10,
            fg_color=color,
            hover_color=color,
            command=command
        ).pack(anchor="w", padx=18, pady=(0, 18))

    root.mainloop()