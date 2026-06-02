import os
from datetime import date
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image

try:
    from tkcalendar import DateEntry
except Exception:
    DateEntry = None

from database.service_db import add_booking


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICE_IMG_DIR = os.path.join(BASE_DIR, "assets", "spa")

BG = "#fff1c7"
CARD = "#fffaf0"
TEXT = "#4a2c1a"
MUTED = "#8a6246"
PRIMARY = "#ff8a2a"
GREEN = "#35c985"
GREEN_HOVER = "#16a765"
RED = "#ef4444"


WEIGHT_TIERS = [
    ("mini", "Dưới 2kg", 2, "#42bdf5"),
    ("small", "Dưới 5kg", 5, "#35c985"),
    ("medium", "Dưới 10kg", 10, "#f59e0b"),
    ("large", "Dưới 20kg", 20, "#ff6f91"),
    ("giant", "Trên 20kg", 999, "#8b5cf6"),
]


SERVICES = [
    {
        "name": "Cắt lông",
        "desc": "Tạo kiểu gọn gàng, sạch sẽ",
        "img": "cat_long.png",
        "icon": "✂",
        "color": "#42bdf5",
        "hot": True,
        "prices": {
            "mini": 90_000,
            "small": 140_000,
            "medium": 220_000,
            "large": 320_000,
            "giant": 430_000,
        },
    },
    {
        "name": "Tắm gội",
        "desc": "Làm sạch lông, khử mùi, sấy khô",
        "img": "tam_goi.png",
        "icon": "🛁",
        "color": "#35c985",
        "hot": True,
        "prices": {
            "mini": 70_000,
            "small": 110_000,
            "medium": 170_000,
            "large": 240_000,
            "giant": 330_000,
        },
    },
    {
        "name": "Cắt móng",
        "desc": "Cắt móng an toàn cho pet",
        "img": "cat_mong.png",
        "icon": "🐾",
        "color": "#f59e0b",
        "hot": False,
        "prices": {
            "mini": 35_000,
            "small": 45_000,
            "medium": 60_000,
            "large": 80_000,
            "giant": 100_000,
        },
    },
    {
        "name": "Nhuộm & làm tóc fashion",
        "desc": "Nhuộm màu, tạo kiểu và làm đẹp phong cách",
        "img": "nhuom_toc.png",
        "icon": "🌈",
        "color": "#ff6f91",
        "hot": True,
        "prices": {
            "mini": 220_000,
            "small": 320_000,
            "medium": 460_000,
            "large": 650_000,
            "giant": 850_000,
        },
    },
    {
        "name": "Làm đẹp toàn thân",
        "desc": "Combo tắm, cắt tỉa, tai, móng",
        "img": "lam_dep.png",
        "icon": "✨",
        "color": "#a78bfa",
        "hot": True,
        "prices": {
            "mini": 180_000,
            "small": 280_000,
            "medium": 420_000,
            "large": 600_000,
            "giant": 780_000,
        },
    },
    {
        "name": "Kiểm tra sức khỏe",
        "desc": "Kiểm tra cơ bản trước khi chăm sóc",
        "img": "kiemtradalongF.png",
        "icon": "💊",
        "color": "#ef4444",
        "hot": False,
        "prices": {
            "mini": 100_000,
            "small": 130_000,
            "medium": 170_000,
            "large": 220_000,
            "giant": 280_000,
        },
    },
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


def get_tier_by_weight(weight):
    for key, label, max_weight, color in WEIGHT_TIERS:
        if weight <= max_weight:
            return key, label, color

    return WEIGHT_TIERS[-1][0], WEIGHT_TIERS[-1][1], WEIGHT_TIERS[-1][3]


def spa_screen(username="guest"):
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    win = ctk.CTkToplevel()
    make_fullscreen(win, "Spa & Làm đẹp thú cưng")

    images = []

    header = ctk.CTkFrame(win, height=92, corner_radius=0, fg_color=PRIMARY)
    header.pack(fill="x")
    header.pack_propagate(False)

    ctk.CTkLabel(
        header,
        text="Spa & Làm đẹp thú cưng",
        font=ctk.CTkFont(size=30, weight="bold"),
        text_color="white"
    ).pack(side="left", padx=28)

    def open_services():
        from gui.my_services import my_services_screen
        my_services_screen(username)

    ctk.CTkButton(
        header,
        text="Lịch đã đặt",
        width=170,
        height=44,
        corner_radius=18,
        fg_color="white",
        hover_color="#fff7ed",
        text_color=PRIMARY,
        font=ctk.CTkFont(size=15, weight="bold"),
        command=open_services
    ).pack(side="right", padx=28)

    content = ctk.CTkScrollableFrame(win, fg_color=BG)
    content.pack(fill="both", expand=True, padx=28, pady=28)

    def clear_content():
        for w in content.winfo_children():
            w.destroy()

    def submit_weight_from_entry(entry):
        try:
            weight = float(entry.get())
            if weight <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Lỗi", "Vui lòng nhập cân nặng hợp lệ.", parent=win)
            return

        tier_key, tier_label, tier_color = get_tier_by_weight(weight)
        render_services(weight, tier_key, tier_label, tier_color)

    def render_weight_picker():
        clear_content()

        hero = ctk.CTkFrame(
            content,
            corner_radius=30,
            fg_color=PRIMARY,
            border_width=0
        )
        hero.pack(fill="x", padx=18, pady=(8, 26))

        hero_left = ctk.CTkFrame(hero, fg_color="transparent")
        hero_left.pack(side="left", fill="both", expand=True, padx=34, pady=30)

        ctk.CTkLabel(
            hero_left,
            text="Spa xinh cho boss yêu",
            font=ctk.CTkFont(size=38, weight="bold"),
            text_color="white"
        ).pack(anchor="w")

        ctk.CTkLabel(
            hero_left,
            text="Nhập cân nặng để hệ thống tự tính giá từng dịch vụ theo size thú cưng.",
            font=ctk.CTkFont(size=17),
            text_color="#fff7ed",
            wraplength=720,
            justify="left"
        ).pack(anchor="w", pady=(8, 22))

        input_box = ctk.CTkFrame(
            hero_left,
            corner_radius=24,
            fg_color=CARD,
            border_width=2,
            border_color="#ffd08a"
        )
        input_box.pack(anchor="w", fill="x", pady=(0, 18))

        input_row = ctk.CTkFrame(input_box, fg_color="transparent")
        input_row.pack(anchor="w", padx=20, pady=18)

        weight_entry = ctk.CTkEntry(
            input_row,
            width=250,
            height=52,
            corner_radius=18,
            placeholder_text="Ví dụ: 5",
            border_color="#ffc56e",
            fg_color="white",
            text_color=TEXT,
            font=ctk.CTkFont(size=16)
        )
        weight_entry.pack(side="left", padx=(0, 10))

        ctk.CTkLabel(
            input_row,
            text="kg",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=TEXT
        ).pack(side="left", padx=(0, 18))

        ctk.CTkButton(
            input_row,
            text="Xem dịch vụ",
            width=180,
            height=52,
            corner_radius=18,
            fg_color=GREEN,
            hover_color=GREEN_HOVER,
            font=ctk.CTkFont(size=16, weight="bold"),
            command=lambda: submit_weight_from_entry(weight_entry)
        ).pack(side="left")

        weight_entry.bind("<Return>", lambda e: submit_weight_from_entry(weight_entry))

        quick_row = ctk.CTkFrame(hero_left, fg_color="transparent")
        quick_row.pack(anchor="w", pady=(2, 0))

        quick_items = [
            ("Tắm gội", "#35c985"),
            ("Cắt lông", "#42bdf5"),
            ("Nhuộm fashion", "#ff6f91"),
            ("Combo làm đẹp", "#a78bfa"),
        ]

        for text, color in quick_items:
            ctk.CTkLabel(
                quick_row,
                text=text,
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color="white",
                fg_color=color,
                corner_radius=14,
                padx=14,
                pady=7
            ).pack(side="left", padx=(0, 8))

        hero_right = ctk.CTkFrame(
            hero,
            width=360,
            height=250,
            corner_radius=30,
            fg_color="#fff1c7"
        )
        hero_right.pack(side="right", padx=34, pady=30)
        hero_right.pack_propagate(False)

        banner_path = os.path.join(SERVICE_IMG_DIR, "")
        banner_loaded = False

        if os.path.exists(banner_path):
            try:
                banner_img = Image.open(banner_path).resize((340, 230))
                banner_photo = ctk.CTkImage(
                    light_image=banner_img,
                    dark_image=banner_img,
                    size=(340, 230)
                )
                images.append(banner_photo)

                banner_label = ctk.CTkLabel(hero_right, image=banner_photo, text="")
                banner_label.image = banner_photo
                banner_label.pack(expand=True)
                banner_loaded = True
            except Exception:
                banner_loaded = False

        if not banner_loaded:
            ctk.CTkLabel(
                hero_right,
                text="Thêm ảnh\nspa_banner.png",
                font=ctk.CTkFont(size=26, weight="bold"),
                text_color=TEXT,
                justify="center"
            ).pack(expand=True)

            ctk.CTkLabel(
                hero_right,
                text="assets/spa/spa_banner.png",
                font=ctk.CTkFont(size=12),
                text_color=MUTED
            ).pack(pady=(0, 22))

        section_head = ctk.CTkFrame(content, fg_color="transparent")
        section_head.pack(fill="x", padx=22, pady=(0, 10))

        ctk.CTkLabel(
            section_head,
            text="Dịch vụ hot",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=TEXT
        ).pack(side="left")

        ctk.CTkLabel(
            section_head,
            text="Nhập kg để xem giá chính xác",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=MUTED
        ).pack(side="right", padx=8)

        hot_grid = ctk.CTkFrame(content, fg_color="transparent")
        hot_grid.pack(fill="x", padx=18, pady=(0, 18))

        for col in range(3):
            hot_grid.grid_columnconfigure(col, weight=1)

        hot_services = [s for s in SERVICES if s.get("hot")]

        for idx, service in enumerate(hot_services[:6]):
            row, col = divmod(idx, 3)

            card = ctk.CTkFrame(
                hot_grid,
                corner_radius=26,
                fg_color=CARD,
                border_width=2,
                border_color="#ffc56e"
            )
            card.grid(row=row, column=col, sticky="nsew", padx=12, pady=12)

            banner = ctk.CTkFrame(
                card,
                height=150,
                corner_radius=24,
                fg_color=service["color"]
            )
            banner.pack(fill="x", padx=16, pady=(16, 10))
            banner.pack_propagate(False)

            img_path = os.path.join(SERVICE_IMG_DIR, service["img"])
            image_loaded = False

            if os.path.exists(img_path):
                try:
                    img = Image.open(img_path).resize((260, 140))
                    photo = ctk.CTkImage(light_image=img, dark_image=img, size=(260, 140))
                    images.append(photo)

                    label = ctk.CTkLabel(banner, image=photo, text="")
                    label.image = photo
                    label.pack(expand=True)
                    image_loaded = True
                except Exception:
                    image_loaded = False

            if not image_loaded:
                ctk.CTkLabel(
                    banner,
                    text=service["icon"],
                    font=ctk.CTkFont(size=58, weight="bold"),
                    text_color="white"
                ).pack(expand=True)

            ctk.CTkLabel(
                card,
                text=service["name"],
                font=ctk.CTkFont(size=20, weight="bold"),
                text_color=TEXT,
                wraplength=280,
                justify="center"
            ).pack(padx=16, pady=(6, 4))

            ctk.CTkLabel(
                card,
                text=service["desc"],
                font=ctk.CTkFont(size=13),
                text_color=MUTED,
                wraplength=280,
                justify="center"
            ).pack(padx=16, pady=(0, 10))

            lowest_price = min(service["prices"].values())

            ctk.CTkLabel(
                card,
                text=f"Từ {lowest_price:,}đ",
                font=ctk.CTkFont(size=18, weight="bold"),
                text_color=RED
            ).pack(pady=(0, 16))

    def render_services(weight, tier_key, tier_label, tier_color):
        clear_content()

        selected = ctk.CTkFrame(
            content,
            corner_radius=24,
            fg_color=tier_color,
            border_width=2,
            border_color="white"
        )
        selected.pack(fill="x", padx=18, pady=(4, 20))

        ctk.CTkLabel(
            selected,
            text=f"Đã chọn thú cưng {weight:g}kg - nhóm giá: {tier_label}",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="white"
        ).pack(side="left", padx=24, pady=18)

        ctk.CTkButton(
            selected,
            text="Chọn lại cân nặng",
            width=170,
            height=42,
            corner_radius=18,
            fg_color="white",
            hover_color="#fff7ed",
            text_color=tier_color,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=render_weight_picker
        ).pack(side="right", padx=24)

        grid = ctk.CTkFrame(content, fg_color="transparent")
        grid.pack(fill="both", expand=True)

        for col in range(3):
            grid.grid_columnconfigure(col, weight=1)

        for idx, service in enumerate(SERVICES):
            row, col = divmod(idx, 3)
            price = service["prices"][tier_key]

            card = ctk.CTkFrame(
                grid,
                corner_radius=24,
                fg_color=CARD,
                border_width=2,
                border_color="#ffc56e"
            )
            card.grid(row=row, column=col, sticky="nsew", padx=14, pady=14)

            img_path = os.path.join(SERVICE_IMG_DIR, service["img"])
            image_loaded = False

            if os.path.exists(img_path):
                try:
                    img = Image.open(img_path).resize((260, 145))
                    photo = ctk.CTkImage(light_image=img, dark_image=img, size=(260, 145))
                    images.append(photo)

                    image_label = ctk.CTkLabel(card, image=photo, text="")
                    image_label.image = photo
                    image_label.pack(pady=(18, 8))
                    image_loaded = True
                except Exception:
                    image_loaded = False

            if not image_loaded:
                img_box = ctk.CTkFrame(
                    card,
                    width=260,
                    height=145,
                    corner_radius=22,
                    fg_color=service["color"]
                )
                img_box.pack(pady=(18, 8))
                img_box.pack_propagate(False)

                ctk.CTkLabel(
                    img_box,
                    text=service["icon"],
                    font=ctk.CTkFont(size=54, weight="bold"),
                    text_color="white"
                ).pack(expand=True)

            ctk.CTkLabel(
                card,
                text=service["name"],
                font=ctk.CTkFont(size=22, weight="bold"),
                text_color=TEXT,
                wraplength=300,
                justify="left"
            ).pack(anchor="w", padx=22, pady=(10, 4))

            ctk.CTkLabel(
                card,
                text=service["desc"],
                font=ctk.CTkFont(size=14),
                text_color=MUTED,
                wraplength=320,
                justify="left"
            ).pack(anchor="w", padx=22, pady=(0, 18))

            ctk.CTkLabel(
                card,
                text=f"{price:,}đ / lần",
                font=ctk.CTkFont(size=20, weight="bold"),
                text_color=RED
            ).pack(anchor="w", padx=22, pady=(0, 20))

            ctk.CTkButton(
                card,
                text="Đặt lịch",
                height=44,
                corner_radius=18,
                fg_color=GREEN,
                hover_color=GREEN_HOVER,
                font=ctk.CTkFont(size=15, weight="bold"),
                command=lambda svc=service["name"], p=price, tl=tier_label, w=weight: _booking_popup(
                    win, username, svc, p, tl, w
                )
            ).pack(fill="x", padx=22, pady=(0, 22))

    render_weight_picker()


def _booking_popup(parent, username, service, price, tier_label, weight):
    if username == "guest":
        messagebox.showwarning("Thông báo", "Vui lòng đăng nhập để đặt lịch.", parent=parent)
        return

    popup = ctk.CTkToplevel(parent)
    popup.title("Đặt lịch Spa")
    popup.geometry("460x400")
    popup.resizable(False, False)
    popup.configure(fg_color=BG)
    popup.grab_set()
    popup.after(80, lambda: bring_front(popup))

    ctk.CTkLabel(
        popup,
        text="Đặt lịch Spa",
        font=ctk.CTkFont(size=24, weight="bold"),
        text_color=TEXT
    ).pack(pady=(26, 4))

    ctk.CTkLabel(
        popup,
        text=service,
        font=ctk.CTkFont(size=16, weight="bold"),
        text_color=MUTED
    ).pack()

    ctk.CTkLabel(
        popup,
        text=f"{weight:g}kg - {tier_label}",
        font=ctk.CTkFont(size=14, weight="bold"),
        text_color=PRIMARY
    ).pack(pady=(6, 0))

    ctk.CTkLabel(
        popup,
        text=f"Giá: {price:,}đ",
        font=ctk.CTkFont(size=18, weight="bold"),
        text_color=RED
    ).pack(pady=(8, 18))

    box = ctk.CTkFrame(
        popup,
        corner_radius=18,
        fg_color=CARD,
        border_width=2,
        border_color="#ffc56e"
    )
    box.pack(fill="x", padx=28, pady=4)

    ctk.CTkLabel(
        box,
        text="Chọn ngày",
        font=ctk.CTkFont(size=14, weight="bold"),
        text_color=TEXT
    ).pack(anchor="w", padx=18, pady=(16, 6))

    if DateEntry:
        date_entry = DateEntry(
            box,
            width=18,
            date_pattern="dd/mm/yyyy",
            mindate=date.today()
        )
        date_entry.pack(anchor="w", padx=18, pady=(0, 16))
    else:
        date_entry = ctk.CTkEntry(box, width=230, height=38, placeholder_text="dd/mm/yyyy")
        date_entry.pack(anchor="w", padx=18, pady=(0, 16))

    def get_date_value():
        if DateEntry and hasattr(date_entry, "get_date"):
            return date_entry.get_date().strftime("%Y-%m-%d")
        return date_entry.get().strip()

    def confirm():
        date_val = get_date_value()

        if not date_val:
            messagebox.showerror("Lỗi", "Vui lòng chọn ngày.", parent=popup)
            return

        service_name = f"{service} - {weight:g}kg ({tier_label})"
        add_booking(username, "spa", service_name, date_val, days=1, total=price)

        messagebox.showinfo(
            "Thành công",
            f"Đã đặt lịch {service}\nCân nặng: {weight:g}kg\nNgày: {date_val}\nGiá: {price:,}đ",
            parent=popup
        )
        popup.destroy()

    ctk.CTkButton(
        popup,
        text="Xác nhận đặt lịch",
        width=340,
        height=44,
        corner_radius=18,
        fg_color=GREEN,
        hover_color=GREEN_HOVER,
        font=ctk.CTkFont(size=15, weight="bold"),
        command=confirm
    ).pack(pady=24)