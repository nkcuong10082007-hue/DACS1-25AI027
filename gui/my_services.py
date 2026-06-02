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


def my_services_screen(username):
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    win = ctk.CTkToplevel()
    win.title("Dịch vụ của tôi")
    win.geometry("920x620")
    win.configure(fg_color=BG)
    make_fullscreen(win, "Dịch vụ của tôi")

    header = ctk.CTkFrame(win, height=72, corner_radius=0, fg_color=PRIMARY)
    header.pack(fill="x")
    header.pack_propagate(False)

    ctk.CTkLabel(
        header,
        text="Dịch vụ của tôi",
        font=ctk.CTkFont(size=23, weight="bold"),
        text_color="white"
    ).pack(side="left", padx=24)

    tab_bar = ctk.CTkFrame(win, fg_color=CARD, corner_radius=0)
    tab_bar.pack(fill="x")

    content = ctk.CTkScrollableFrame(win, fg_color="transparent")
    content.pack(fill="both", expand=True, padx=18, pady=18)

    current_tab = ctk.StringVar(value="spa")
    tab_buttons = {}

    def set_tab(tab):
        current_tab.set(tab)

        for key, btn in tab_buttons.items():
            if key == tab:
                btn.configure(fg_color=PRIMARY, text_color="white")
            else:
                btn.configure(fg_color="transparent", text_color=TEXT)

        render()

    def render():
        for w in content.winfo_children():
            w.destroy()

        bookings = get_bookings(username, current_tab.get())

        if not bookings:
            msg = "Chưa có lịch spa nào" if current_tab.get() == "spa" else "Chưa có lịch hotel nào"
            ctk.CTkLabel(
                content,
                text=msg,
                font=ctk.CTkFont(size=15),
                text_color=MUTED
            ).pack(pady=60)
            return

        for bid, uname, btype, service, date, days, total, status, created in bookings:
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

            ctk.CTkLabel(
                info,
                text=f"{title}: {service}",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color=TEXT
            ).pack(anchor="w")

            detail = f"Ngày: {date}"
            if btype == "hotel":
                detail += f"  |  Số ngày: {days}"

            ctk.CTkLabel(
                info,
                text=detail,
                font=ctk.CTkFont(size=13),
                text_color=MUTED
            ).pack(anchor="w", pady=(4, 0))

            ctk.CTkLabel(
                info,
                text=f"Tổng tiền: {total:,}đ",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=RED
            ).pack(anchor="w", pady=(4, 0))

            status_color = GREEN if status.strip() == "Đã xác nhận" else PRIMARY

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
                def cancel_service(b_id=bid):
                    confirm = messagebox.askyesno(
                        "Xác nhận",
                        f"Bạn có chắc muốn hủy dịch vụ #{b_id} không?",
                        parent=win
                    )
                    if confirm:
                        cancel_booking(b_id, username)
                        render()

                ctk.CTkButton(
                    card,
                    text="Hủy dịch vụ",
                    width=130,
                    height=38,
                    corner_radius=12,
                    fg_color=RED,
                    hover_color="#dc2626",
                    command=cancel_service
                ).pack(side="right", padx=16, pady=14)

    btn_spa = ctk.CTkButton(
        tab_bar,
        text="Spa",
        width=120,
        height=38,
        corner_radius=12,
        command=lambda: set_tab("spa")
    )
    btn_spa.pack(side="left", padx=(18, 8), pady=12)

    btn_hotel = ctk.CTkButton(
        tab_bar,
        text="Hotel",
        width=120,
        height=38,
        corner_radius=12,
        command=lambda: set_tab("hotel")
    )
    btn_hotel.pack(side="left", padx=8, pady=12)

    tab_buttons["spa"] = btn_spa
    tab_buttons["hotel"] = btn_hotel

    set_tab("spa")