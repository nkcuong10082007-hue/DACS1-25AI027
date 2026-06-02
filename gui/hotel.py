from datetime import date
import customtkinter as ctk
from tkinter import messagebox

try:
    from tkcalendar import DateEntry
except Exception:
    DateEntry = None

from database.service_db import add_booking
from gui.app_style import make_fullscreen
from gui.my_bookings import my_bookings_screen

BG = "#ffd18a"
CARD = "#fff8ea"
TEXT = "#5a2d14"
MUTED = "#9b6743"
PRIMARY = "#ff8a2a"
GREEN = "#35c985"
RED = "#ef4444"
PURPLE = "#8b5cf6"


ROOMS = [
    ("Phòng thường", 100_000, "Phòng tiêu chuẩn, thoáng mát, sạch sẽ"),
    ("Phòng VIP", 200_000, "Phòng riêng, điều hòa, camera theo dõi"),
    ("Phòng cao cấp", 350_000, "Suite sang trọng, kèm chăm sóc mỗi ngày"),
]


def hotel_screen(username="guest"):
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    win = ctk.CTkToplevel()
    win.title("Hotel thú cưng")
    win.geometry("860x620")
    win.configure(fg_color=BG)
    make_fullscreen(win, "Hotel thú cưng")

    header = ctk.CTkFrame(win, height=82, corner_radius=0, fg_color=PURPLE)
    header.pack(fill="x")
    header.pack_propagate(False)

    ctk.CTkLabel(
        header,
        text="Hotel thú cưng",
        font=ctk.CTkFont(size=24, weight="bold"),
        text_color="white"
    ).pack(side="left", padx=24)

    input_box = ctk.CTkFrame(
        win,
        corner_radius=18,
        fg_color=CARD,
        border_width=2,
        border_color="#ffc66d"
    )
    input_box.pack(fill="x", padx=22, pady=22)

    ctk.CTkLabel(
        input_box,
        text="Số ngày gửi",
        font=ctk.CTkFont(size=13, weight="bold"),
        text_color=TEXT
    ).pack(side="left", padx=(18, 8), pady=18)

    days_entry = ctk.CTkEntry(input_box, width=90, height=38)
    days_entry.insert(0, "1")
    days_entry.pack(side="left", padx=(0, 18), pady=18)

    ctk.CTkLabel(
        input_box,
        text="Ngày gửi",
        font=ctk.CTkFont(size=13, weight="bold"),
        text_color=TEXT
    ).pack(side="left", padx=(0, 8), pady=18)

    if DateEntry:
        date_entry = DateEntry(
            input_box,
            width=14,
            date_pattern="dd/mm/yyyy",
            mindate=date.today()
        )
        date_entry.set_date(date.today())
        date_entry.pack(side="left", padx=(0, 18), pady=18)
    else:
        date_entry = ctk.CTkEntry(input_box, width=140, height=38, placeholder_text="dd/mm/yyyy")
        date_entry.pack(side="left", padx=(0, 18), pady=18)

    # NÚT LỊCH ĐÃ ĐẶT
    ctk.CTkButton(
        header,
        text="📅 Lịch đã đặt",
        width=150,
        height=36,
        corner_radius=10,
        fg_color="white",
        text_color=PRIMARY,
        hover_color="#ffe0b2",
        command=lambda: my_bookings_screen(username)
    ).pack(side="right", padx=24)

    list_frame = ctk.CTkFrame(win, fg_color="transparent")
    list_frame.pack(fill="both", expand=True, padx=22, pady=(0, 22))

    def get_selected_date():
        if DateEntry and hasattr(date_entry, "get_date"):
            return date_entry.get_date().strftime("%Y-%m-%d")
        return date_entry.get().strip()

    def book(room_name, price_per_day):
        if username == "guest":
            messagebox.showwarning("Thông báo", "Vui lòng đăng nhập để đặt phòng.", parent=win)
            return

        try:
            days = int(days_entry.get())
            if days <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Lỗi", "Nhập số ngày hợp lệ (> 0).", parent=win)
            return

        selected_date = get_selected_date()
        if not selected_date:
            messagebox.showerror("Lỗi", "Vui lòng chọn ngày gửi.", parent=win)
            return

        total = days * price_per_day

        confirm = messagebox.askyesno(
            "Xác nhận đặt phòng",
            f"{room_name}\nNgày gửi: {selected_date}\nSố ngày: {days}\nTổng: {total:,}đ\n\nXác nhận đặt phòng?",
            parent=win
        )

        if not confirm:
            return

        add_booking(username, "hotel", room_name, selected_date, days=days, total=total)

        messagebox.showinfo(
            "Thành công",
            f"Đặt phòng thành công!\n{room_name}\n{selected_date} - {days} ngày\n{total:,}đ",
            parent=win
        )

    for room_name, price_per_day, desc in ROOMS:
        card = ctk.CTkFrame(
            list_frame,
            corner_radius=18,
            fg_color=CARD,
            border_width=2,
            border_color="#ffc66d"
        )
        card.pack(fill="x", pady=8)

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True, padx=18, pady=16)

        ctk.CTkLabel(
            info,
            text=room_name,
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=TEXT
        ).pack(anchor="w")

        ctk.CTkLabel(
            info,
            text=desc,
            font=ctk.CTkFont(size=13),
            text_color=MUTED
        ).pack(anchor="w", pady=(3, 0))

        ctk.CTkLabel(
            info,
            text=f"{price_per_day:,}đ / ngày",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=RED
        ).pack(anchor="w", pady=(6, 0))

        ctk.CTkButton(
            card,
            text="Đặt phòng",
            width=130,
            height=40,
            corner_radius=12,
            fg_color=GREEN,
            hover_color="#16a765",
            command=lambda r=room_name, p=price_per_day: book(r, p)
        ).pack(side="right", padx=18)