import json
import customtkinter as ctk
from tkinter import messagebox

from database.cart_db import get_orders, cancel_order as db_cancel_order
from gui.app_style import make_fullscreen


BG = "#ffd18a"
CARD = "#fff8ea"
TEXT = "#5a2d14"
MUTED = "#9b6743"
PRIMARY = "#ff8a2a"
GREEN = "#35c985"
RED = "#ef4444"
YELLOW = "#facc15"


STATUS_LIST = [
    "Tất cả",
    "Đang xử lý",
    "Đã xác nhận",
    "Đang vận chuyển",
    "Hoàn tất đơn hàng"
]


def my_orders_screen(username):
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    win = ctk.CTkToplevel()
    win.title("Đơn đã mua")
    win.geometry("940x650")
    win.configure(fg_color=BG)
    make_fullscreen(win, "Đơn đã mua")

    header = ctk.CTkFrame(win, height=74, corner_radius=0, fg_color=PRIMARY)
    header.pack(fill="x")
    header.pack_propagate(False)

    ctk.CTkLabel(
        header,
        text="Đơn đã mua",
        font=ctk.CTkFont(size=23, weight="bold"),
        text_color="white"
    ).pack(side="left", padx=24)

    search_var = ctk.StringVar()

    ctk.CTkLabel(
        header,
        text="Tìm kiếm",
        font=ctk.CTkFont(size=23, weight="bold"),
        text_color="white"
    ).pack(side="right", padx=24)

    search_entry = ctk.CTkEntry(
        header,
        width=260,
        height=38,
        placeholder_text="Tìm theo mã hoặc trạng thái",
        textvariable=search_var
    )
    search_entry.pack(side="right", padx=24)

    tab_bar = ctk.CTkScrollableFrame(win, height=68, orientation="horizontal", fg_color=CARD)
    tab_bar.pack(fill="x")

    content = ctk.CTkScrollableFrame(win, fg_color="transparent")
    content.pack(fill="both", expand=True, padx=18, pady=18)

    current_status = ctk.StringVar(value="Tất cả")
    tab_buttons = {}

    def status_color(status):
        if status == "Đang xử lý":
            return YELLOW
        if status == "Hoàn tất đơn hàng":
            return GREEN
        if status == "Đã xác nhận":
            return PRIMARY
        return MUTED

    def set_status(status):
        current_status.set(status)

        for key, btn in tab_buttons.items():
            if key == status:
                btn.configure(fg_color=PRIMARY, text_color="white")
            else:
                btn.configure(fg_color="transparent", text_color=TEXT)

        render()

    def render(*_):
        for w in content.winfo_children():
            w.destroy()

        orders = get_orders(username)
        keyword = search_var.get().strip().lower()
        visible = []

        for oid, uname, items_json, total, status, created in orders:
            status_db = status.strip().lower()
            status_filter = current_status.get().strip().lower()

            if status_filter != "tất cả" and status_db != status_filter:
                continue

            if keyword:
                match_product = False # ban đầu chưa thấy sản phẩm khớp

                # ✅ kiểm tra tên sản phẩm
                try:
                    items = json.loads(items_json)
                    for item in items:
                        if keyword in item['name'].lower(): # tìm thấy sản phẩm
                            match_product = True
                            break
                except:
                    pass

                if (keyword not in status_db
                        and keyword not in str(oid)
                        and not match_product):
                    continue

            visible.append((oid, uname, items_json, total, status, created))

        if not visible:
            ctk.CTkLabel(
                content,
                text="Không có đơn hàng phù hợp",
                font=ctk.CTkFont(size=15),
                text_color=MUTED
            ).pack(pady=60)
            return

        for oid, uname, items_json, total, status, created in visible:
            card = ctk.CTkFrame(
                content,
                corner_radius=16,
                fg_color=CARD,
                border_width=2,
                border_color="#ffc66d"
            )
            card.pack(fill="x", pady=7, padx=2)

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=16, pady=(14, 6))

            ctk.CTkLabel(
                top,
                text=f"Đơn #{oid}",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color=TEXT
            ).pack(side="left")

            ctk.CTkLabel(
                top,
                text=status,
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=status_color(status)
            ).pack(side="right")

            ctk.CTkLabel(
                card,
                text=f"Tổng tiền: {total:,}đ",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=RED
            ).pack(anchor="w", padx=16)

            ctk.CTkLabel(
                card,
                text=f"Ngày: {created}",
                font=ctk.CTkFont(size=12),
                text_color=MUTED
            ).pack(anchor="w", padx=16, pady=(3, 8))

            try:
                items = json.loads(items_json)
            except Exception:
                items = []

            for item in items:
                ctk.CTkLabel(
                    card,
                    text=f"- {item['name']} x{item['qty']} ({item['price']:,}đ)",
                    font=ctk.CTkFont(size=12),
                    text_color=MUTED,
                    wraplength=760,
                    justify="left"
                ).pack(anchor="w", padx=28, pady=1)

            if status.strip() == "Đang xử lý":
                def cancel_user_order(o_id=oid):
                    confirm = messagebox.askyesno(
                        "Xác nhận",
                        f"Bạn có chắc muốn huỷ đơn #{o_id} không?",
                        parent=win
                    )
                    if confirm:
                        db_cancel_order(o_id, username)
                        render()

                ctk.CTkButton(
                    card,
                    text="Huỷ đơn hàng",
                    width=130,
                    height=38,
                    corner_radius=12,
                    fg_color=RED,
                    hover_color="#dc2626",
                    command=cancel_user_order
                ).pack(anchor="e", padx=16, pady=(8, 14))
            else:
                ctk.CTkFrame(card, height=12, fg_color="transparent").pack()

    for status in STATUS_LIST:
        btn = ctk.CTkButton(
            tab_bar,
            text=status,
            width=145,
            height=38,
            corner_radius=12,
            command=lambda s=status: set_status(s)
        )
        btn.pack(side="left", padx=6, pady=12)
        tab_buttons[status] = btn

    search_var.trace_add("write", render)

    set_status("Tất cả")