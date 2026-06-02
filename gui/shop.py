import os
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image

from database.product_db import get_all_products, get_product_stock
from database.cart_db import add_to_cart


BG = "#fff1c7"
CARD = "#fffaf0"
TEXT = "#4a2c1a"
MUTED = "#8a6246"
PRIMARY = "#ff8a2a"
PRIMARY_HOVER = "#f97316"
GREEN = "#35c985"
GREEN_HOVER = "#16a765"
RED = "#ef4444"
BLUE = "#42bdf5"


DOG_CATEGORIES = [
    "Tất cả cho chó",
    "Thức ăn cho chó",
    "Hạt cho chó",
    "Pate cho chó",
    "Đồ ăn vặt cho chó",
    "Sữa cho chó",
    "Phụ kiện cho chó",
]

CAT_CATEGORIES = [
    "Tất cả cho mèo",
    "Thức ăn cho mèo",
    "Hạt cho mèo",
    "Pate cho mèo",
    "Đồ ăn vặt cho mèo",
    "Sữa cho mèo",
    "Phụ kiện cho mèo",
]


def make_fullscreen(win, title):
    win.title(title)

    try:
        win.state("zoomed")
    except Exception:
        win.geometry("1200x760")

    win.configure(fg_color=BG)

    win.after(80, lambda: bring_front(win))


def bring_front(win):
    try:
        win.lift()
        win.focus_force()
        win.attributes("-topmost", True)
        win.after(300, lambda: win.attributes("-topmost", False))
    except Exception:
        pass


def shop_screen(username="guest"):
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    win = ctk.CTkToplevel()
    make_fullscreen(win, "Cửa hàng Pet")

    # ===== HEADER =====
    header = ctk.CTkFrame(win, height=88, corner_radius=0, fg_color=PRIMARY)
    header.pack(fill="x")
    header.pack_propagate(False)

    ctk.CTkLabel(
        header,
        text="Cửa hàng Pet",
        font=ctk.CTkFont(size=28, weight="bold"),
        text_color="white"
    ).pack(side="left", padx=26)

    def open_cart():
        from gui.cart import cart_screen
        cart_screen(username)

    ctk.CTkButton(
        header,
        text="Giỏ hàng",
        width=150,
        height=44,
        corner_radius=18,
        fg_color="white",
        hover_color="#fff7ed",
        text_color=PRIMARY,
        font=ctk.CTkFont(size=15, weight="bold"),
        command=open_cart
    ).pack(side="right", padx=28)

    # ===== SEARCH BAR =====
    toolbar = ctk.CTkFrame(win, height=78, corner_radius=0, fg_color="#fff7e6")
    toolbar.pack(fill="x")
    toolbar.pack_propagate(False)

    search_entry = ctk.CTkEntry(
        toolbar,
        width=420,
        height=44,
        corner_radius=14,
        placeholder_text="Tìm sản phẩm...",
        border_color="#ffc56e",
        fg_color="white",
        text_color=TEXT
    )
    search_entry.pack(side="left", padx=(26, 14), pady=16)

    animal_var = ctk.StringVar(value="dog")
    category_var = ctk.StringVar(value="Tất cả cho chó")

    animal_bar = ctk.CTkFrame(toolbar, fg_color="transparent")
    animal_bar.pack(side="left", padx=8)

    dog_btn = None
    cat_btn = None
    category_buttons = {}

    # ===== CATEGORY BAR =====
    category_bar = ctk.CTkScrollableFrame(
        win,
        height=78,
        orientation="horizontal",
        fg_color="#ffe1a6"
    )
    category_bar.pack(fill="x")

    # ===== PRODUCT LIST =====
    content = ctk.CTkScrollableFrame(win, fg_color=BG)
    content.pack(fill="both", expand=True, padx=18, pady=18)

    def normalize_category(category):
        if category in ("Tất cả cho chó", "Tất cả cho mèo"):
            return ""
        return category

    def set_animal(animal):
        animal_var.set(animal)

        if animal == "dog":
            category_var.set("Tất cả cho chó")
            dog_btn.configure(fg_color=PRIMARY, text_color="white")
            cat_btn.configure(fg_color="transparent", text_color=TEXT)
        else:
            category_var.set("Tất cả cho mèo")
            dog_btn.configure(fg_color="transparent", text_color=TEXT)
            cat_btn.configure(fg_color=PRIMARY, text_color="white")

        render_categories()
        render()

    def set_category(category):
        category_var.set(category)

        for name, btn in category_buttons.items():
            if name == category:
                btn.configure(fg_color=PRIMARY, text_color="white")
            else:
                btn.configure(fg_color="transparent", text_color=TEXT)

        render()

    def render_categories():
        for w in category_bar.winfo_children():
            w.destroy()

        category_buttons.clear()

        categories = DOG_CATEGORIES if animal_var.get() == "dog" else CAT_CATEGORIES

        for category in categories:
            active = category == category_var.get()

            btn = ctk.CTkButton(
                category_bar,
                text=category,
                width=170,
                height=40,
                corner_radius=18,
                fg_color=PRIMARY if active else "transparent",
                hover_color="#ffd08a",
                text_color="white" if active else TEXT,
                font=ctk.CTkFont(size=14, weight="bold"),
                command=lambda c=category: set_category(c)
            )
            btn.pack(side="left", padx=7, pady=16)
            category_buttons[category] = btn

    def render():
        for w in content.winfo_children():
            w.destroy()

        keyword = search_entry.get().strip()
        category = normalize_category(category_var.get())

        products = get_all_products(keyword, category)

        # Nếu chọn "Tất cả cho chó/mèo", lọc theo chữ chó/mèo trong category
        if not category:
            keyword_animal = "chó" if animal_var.get() == "dog" else "mèo"
            products = [
                p for p in products
                if keyword_animal.lower() in str(p[4]).lower()
            ]

        if not products:
            ctk.CTkLabel(
                content,
                text="Không tìm thấy sản phẩm nào",
                font=ctk.CTkFont(size=17, weight="bold"),
                text_color=MUTED
            ).pack(pady=70)
            return

        grid = ctk.CTkFrame(content, fg_color="transparent")
        grid.pack(fill="both", expand=True)

        for col in range(4):
            grid.grid_columnconfigure(col, weight=1)

        for idx, (pid, name, price, qty, cat, img_path) in enumerate(products):
            row, col = divmod(idx, 4)

            card = ctk.CTkFrame(
                grid,
                corner_radius=22,
                fg_color=CARD,
                border_width=2,
                border_color="#ffc56e"
            )
            card.grid(row=row, column=col, sticky="nsew", padx=10, pady=10)

            image_loaded = False

            if img_path and os.path.exists(img_path):
                try:
                    img = Image.open(img_path).resize((190, 135))
                    photo = ctk.CTkImage(light_image=img, dark_image=img, size=(190, 135))
                    image_label = ctk.CTkLabel(card, image=photo, text="")
                    image_label.image = photo
                    image_label.pack(pady=(16, 8))
                    image_loaded = True
                except Exception:
                    image_loaded = False

            if not image_loaded:
                placeholder = ctk.CTkFrame(
                    card,
                    width=190,
                    height=135,
                    corner_radius=18,
                    fg_color="#ffe1a6"
                )
                placeholder.pack(pady=(16, 8))
                placeholder.pack_propagate(False)

                ctk.CTkLabel(
                    placeholder,
                    text="Pet",
                    font=ctk.CTkFont(size=24, weight="bold"),
                    text_color=MUTED
                ).pack(expand=True)

            ctk.CTkLabel(
                card,
                text=name,
                font=ctk.CTkFont(size=15, weight="bold"),
                text_color=TEXT,
                wraplength=220,
                justify="left"
            ).pack(anchor="w", padx=18, pady=(6, 4))

            ctk.CTkLabel(
                card,
                text=f"{price:,}đ",
                font=ctk.CTkFont(size=17, weight="bold"),
                text_color=RED
            ).pack(anchor="w", padx=18, pady=(2, 0))

            ctk.CTkLabel(
                card,
                text=f"Còn: {qty} | {cat}",
                font=ctk.CTkFont(size=13),
                text_color=MUTED
            ).pack(anchor="w", padx=18, pady=(6, 12))

            def buy(p_id=pid, p_name=name):
                if username == "guest":
                    messagebox.showwarning("Thông báo", "Vui lòng đăng nhập để thêm vào giỏ hàng.", parent=win)
                    return

                stock_now = get_product_stock(p_id)
                if stock_now <= 0:
                    messagebox.showwarning("Hết hàng", f"'{p_name}' đã hết hàng.", parent=win)
                    render()
                    return

                add_to_cart(username, p_id)
                messagebox.showinfo("Giỏ hàng", f"Đã thêm '{p_name}' vào giỏ hàng.", parent=win)

            ctk.CTkButton(
                card,
                text="Thêm vào giỏ" if qty > 0 else "Hết hàng",
                height=42,
                corner_radius=18,
                fg_color=GREEN if qty > 0 else MUTED,
                hover_color=GREEN_HOVER if qty > 0 else MUTED,
                font=ctk.CTkFont(size=14, weight="bold"),
                command=buy
            ).pack(fill="x", padx=18, pady=(0, 18))

    dog_btn = ctk.CTkButton(
        animal_bar,
        text="Chó",
        width=84,
        height=42,
        corner_radius=18,
        fg_color=PRIMARY,
        hover_color=PRIMARY_HOVER,
        text_color="white",
        font=ctk.CTkFont(size=15, weight="bold"),
        command=lambda: set_animal("dog")
    )
    dog_btn.pack(side="left", padx=(0, 8))

    cat_btn = ctk.CTkButton(
        animal_bar,
        text="Mèo",
        width=84,
        height=42,
        corner_radius=18,
        fg_color="transparent",
        hover_color="#ffd08a",
        text_color=TEXT,
        font=ctk.CTkFont(size=15, weight="bold"),
        command=lambda: set_animal("cat")
    )
    cat_btn.pack(side="left")

    ctk.CTkButton(
        toolbar,
        text="Tìm kiếm",
        width=130,
        height=44,
        corner_radius=18,
        fg_color=PRIMARY,
        hover_color=PRIMARY_HOVER,
        font=ctk.CTkFont(size=15, weight="bold"),
        command=render
    ).pack(side="left", padx=16)

    search_entry.bind("<Return>", lambda e: render())

    render_categories()
    render()