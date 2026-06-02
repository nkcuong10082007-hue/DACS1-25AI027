import customtkinter as ctk
from tkinter import messagebox

from database.cart_db import (
    get_cart,
    update_cart_qty,
    remove_from_cart,
    clear_cart,
    checkout as db_checkout,
)
from database.product_db import get_product_stock
from gui.app_style import make_fullscreen
from gui.my_orders import my_orders_screen



BG = "#ffd18a"
CARD = "#fff8ea"
TEXT = "#5a2d14"
MUTED = "#9b6743"
PRIMARY = "#ff8a2a"
GREEN = "#35c985"
RED = "#ef4444"


def cart_screen(username):
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    win = ctk.CTkToplevel()
    win.title("Giỏ hàng")
    win.geometry("820x620")
    win.configure(fg_color=BG)
    make_fullscreen(win, "Giỏ hàng")

    header = ctk.CTkFrame(win, height=64, corner_radius=0, fg_color=PRIMARY)
    header.pack(fill="x")
    header.pack_propagate(False)

    ctk.CTkLabel(
        header,
        text="Giỏ hàng của bạn",
        font=ctk.CTkFont(size=22, weight="bold"),
        text_color="white"
    ).pack(side="left", padx=22)

    content = ctk.CTkScrollableFrame(win, fg_color="transparent")
    content.pack(fill="both", expand=True, padx=18, pady=18)

    footer = ctk.CTkFrame(win, height=78, corner_radius=0, fg_color=CARD)
    footer.pack(fill="x", side="bottom")
    footer.pack_propagate(False)

    total_var = ctk.StringVar(value="0đ")

    ctk.CTkLabel(
        footer,
        text="Tổng cộng:",
        font=ctk.CTkFont(size=15),
        text_color=TEXT
    ).pack(side="left", padx=(22, 6))

    ctk.CTkLabel(
        footer,
        textvariable=total_var,
        font=ctk.CTkFont(size=20, weight="bold"),
        text_color=RED
    ).pack(side="left")

    def refresh():
        for w in content.winfo_children():
            w.destroy()

        items = get_cart(username)
        total = 0

        if not items:
            total_var.set("0đ")
            ctk.CTkLabel(
                content,
                text="Giỏ hàng đang trống",
                font=ctk.CTkFont(size=15),
                text_color=MUTED
            ).pack(pady=60)
            return

        for cart_id, prod_id, name, price, qty, img in items:
            stock = get_product_stock(prod_id)
            subtotal = price * qty
            total += subtotal

            row = ctk.CTkFrame(
                content,
                corner_radius=16,
                fg_color=CARD,
                border_width=2,
                border_color="#ffc66d"
            )
            row.pack(fill="x", pady=7, padx=2)

            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", fill="both", expand=True, padx=16, pady=14)

            ctk.CTkLabel(
                info,
                text=name,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=TEXT,
                wraplength=420,
                justify="left"
            ).pack(anchor="w")

            ctk.CTkLabel(
                info,
                text=f"Đơn giá: {price:,}đ  |  Còn trong kho: {stock}",
                font=ctk.CTkFont(size=12),
                text_color=MUTED
            ).pack(anchor="w", pady=(4, 0))

            ctk.CTkLabel(
                info,
                text=f"Thành tiền: {subtotal:,}đ",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=RED
            ).pack(anchor="w", pady=(4, 0))

            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.pack(side="right", padx=16, pady=14)

            qty_row = ctk.CTkFrame(actions, fg_color="transparent")
            qty_row.pack(pady=(0, 8))

            def dec(cid=cart_id, current_qty=qty):
                update_cart_qty(cid, current_qty - 1)
                refresh()

            def inc(cid=cart_id, current_qty=qty, product_id=prod_id):
                stock_now = get_product_stock(product_id)
                if current_qty + 1 > stock_now:
                    messagebox.showwarning("Không đủ hàng", "Số lượng vượt quá tồn kho", parent=win)
                    return
                update_cart_qty(cid, current_qty + 1)
                refresh()

            ctk.CTkButton(qty_row, text="-", width=34, height=32, command=dec).pack(side="left")

            ctk.CTkLabel(
                qty_row,
                text=str(qty),
                width=42,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=TEXT
            ).pack(side="left", padx=6)

            ctk.CTkButton(qty_row, text="+", width=34, height=32, command=inc).pack(side="left")

            def remove(cid=cart_id):
                remove_from_cart(cid)
                refresh()

            ctk.CTkButton(
                actions,
                text="Xoá",
                width=120,
                height=34,
                corner_radius=10,
                fg_color=RED,
                hover_color="#dc2626",
                command=remove
            ).pack()

        total_var.set(f"{total:,}đ")

    def checkout():
        if username == "guest":
            messagebox.showwarning("Thông báo", "Vui lòng đăng nhập để thanh toán!", parent=win)
            return

        items = get_cart(username)
        if not items:
            messagebox.showwarning("Trống", "Giỏ hàng đang trống!", parent=win)
            return

        for _, prod_id, name, _, qty, _ in items:
            stock = get_product_stock(prod_id)
            if qty > stock:
                messagebox.showerror(
                    "Không đủ hàng",
                    f"Sản phẩm '{name}' chỉ còn {stock} món.",
                    parent=win
                )
                refresh()
                return

        total = sum(price * qty for _, _, _, price, qty, _ in items)

        confirm = messagebox.askyesno(
            "Xác nhận đặt hàng",
            f"Tổng đơn hàng: {total:,}đ\n\nXác nhận thanh toán?",
            parent=win
        )

        if not confirm:
            return

        success, message = db_checkout(username)
        if not success:
            messagebox.showerror("Lỗi", message, parent=win)
            refresh()
            return

        messagebox.showinfo(
            "Thành công",
            f"Đặt hàng thành công!\nTổng: {total:,}đ",
            parent=win
        )

        #  ĐÓNG GIỎ HÀNG
        win.destroy()

        #  MỞ MÀN ĐƠN ĐÃ MUA
        my_orders_screen(username)

    def clear_all():
        if messagebox.askyesno("Xoá giỏ hàng", "Bạn có chắc muốn xoá toàn bộ giỏ hàng?", parent=win):
            clear_cart(username)
            refresh()

    ctk.CTkButton(
        footer,
        text="Thanh toán",
        width=140,
        height=42,
        corner_radius=12,
        fg_color=GREEN,
        hover_color="#16a765",
        font=ctk.CTkFont(size=14, weight="bold"),
        command=checkout
    ).pack(side="right", padx=(8, 22))

    ctk.CTkButton(
        footer,
        text="Xoá giỏ",
        width=110,
        height=42,
        corner_radius=12,
        fg_color=RED,
        hover_color="#dc2626",
        command=clear_all
    ).pack(side="right", padx=8)

    refresh()