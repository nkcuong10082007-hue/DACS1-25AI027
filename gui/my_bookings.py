import customtkinter as ctk
from tkinter import messagebox

from database.service_db import get_bookings, cancel_booking
from gui.app_style import make_fullscreen


BG = "#ffd18a"
CARD = "#fff8ea"
TEXT = "#5a2d14"
MUTED = "#9b6743"
PRIMARY = "#ff8a2a"
GREEN = "#35c985"
RED = "#ef4444"
PURPLE = "#8b5cf6"


def my_bookings_screen(username):
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    win = ctk.CTkToplevel()
    win.title("Lịch đặt dịch vụ")
    win.geometry("920x620")
    win.configure(fg_color=BG)
    make_fullscreen(win, "Lịch đặt dịch vụ")

    header = ctk.CTkFrame(win, height=72, corner_radius=0, fg_color=PRIMARY)
    header.pack(fill="x")
    header.pack_propagate(False)

    ctk.CTkLabel(
        header,
        text="Lịch đặt dịch vụ",
        font=ctk.CTkFont(size=23, weight="bold"),
        text_color="white"
    ).pack(side="left", padx=24)

    tab_bar = ctk.CTkFrame(win, fg_color=CARD, corner_radius=0)
    tab_bar.pack(fill="x")

    content = ctk.CTkScrollableFrame(win, fg_color="transparent")
    content.pack(fill="both", expand=True, padx=18, pady=18)

    filter_var = ctk.StringVar(value="all")
    tab_buttons = {}

    def set_filter(value):
        filter_var.set(value)

        for key, btn in tab_buttons.items():
            if key == value:
                btn.configure(fg_color=PRIMARY, text_color="white")
            else:
                btn.configure(fg_color="transparent", text_color=TEXT)

        refresh()

    def refresh():
        for w in content.winfo_children():
            w.destroy()

        booking_type = None if filter_var.get() == "all" else filter_var.get()
        rows = get_bookings(username, booking_type)

        if not rows:
            if filter_var.get() == "hotel":
                msg = "Chưa có thông tin đặt phòng"
            elif filter_var.get() == "spa":
                msg = "Chưa có lịch spa"
            else:
                msg = "Chưa có lịch đặt nào"

            ctk.CTkLabel(
                content,
                text=msg,
                font=ctk.CTkFont(size=15),
                text_color=MUTED
            ).pack(pady=60)
            return

        for bid, uname, btype, service, date, days, total, status, created in rows:
            card = ctk.CTkFrame(
                content,
                corner_radius=16,
                fg_color=CARD,
                border_width=2,
                border_color="#ffc66d"
            )
            card.pack(fill="x", pady=7, padx=2)

            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="both", expand=True, padx=16, pady=14)

            title = "Spa" if btype == "spa" else "Hotel"
            status_color = GREEN if status.strip() == "Đã xác nhận" else PRIMARY

            ctk.CTkLabel(
                info,
                text=f"{title}: {service}",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color=TEXT
            ).pack(anchor="w")

            ctk.CTkLabel(
                info,
                text=f"Ngày: {date or '-'} | Số ngày: {days}",
                font=ctk.CTkFont(size=13),
                text_color=MUTED
            ).pack(anchor="w", pady=(4, 0))

            ctk.CTkLabel(
                info,
                text=f"Tổng tiền: {total:,}đ",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=RED
            ).pack(anchor="w", pady=(4, 0))

            ctk.CTkLabel(
                info,
                text=f"Trạng thái: {status}",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=status_color
            ).pack(anchor="w", pady=(4, 0))

            ctk.CTkLabel(
                info,
                text=f"Đặt lúc: {created}",
                font=ctk.CTkFont(size=12),
                text_color=MUTED
            ).pack(anchor="w", pady=(4, 0))

            if status.strip() == "Chờ xác nhận":
                def cancel(b_id=bid):
                    if messagebox.askyesno("Huỷ dịch vụ", "Bạn có chắc muốn huỷ?", parent=win):
                        cancel_booking(b_id, username)
                        refresh()

                ctk.CTkButton(
                    card,
                    text="Huỷ",
                    width=110,
                    height=38,
                    corner_radius=12,
                    fg_color=RED,
                    hover_color="#dc2626",
                    command=cancel
                ).pack(side="right", padx=16, pady=14)

    tabs = [
        ("Tất cả", "all"),
        ("Spa", "spa"),
        ("Hotel", "hotel"),
    ]

    for text, value in tabs:
        btn = ctk.CTkButton(
            tab_bar,
            text=text,
            width=120,
            height=38,
            corner_radius=12,
            command=lambda v=value: set_filter(v)
        )
        btn.pack(side="left", padx=8, pady=12)
        tab_buttons[value] = btn

    set_filter("all")