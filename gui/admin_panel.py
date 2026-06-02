import os
import shutil
import tkinter as tk
from tkinter import messagebox, filedialog

import customtkinter as ctk

from database.product_db import (
    get_all_products,
    add_product,
    update_product,
    delete_product,
)
from database.service_db import get_bookings, update_booking_status,cancel_booking
from database.cart_db import get_orders, update_order_status, delete_order
from database.db import get_all_users
from gui.app_style import make_fullscreen, make_popup_front



CATEGORIES = [
    "Thức ăn cho chó",
    "Hạt cho chó",
    "Pate cho chó",
    "Đồ ăn vặt cho chó",
    "Sữa cho chó",
    "Phụ kiện cho chó",
    "Thức ăn cho mèo",
    "Hạt cho mèo",
    "Pate cho mèo",
    "Đồ ăn vặt cho mèo",
    "Sữa cho mèo",
    "Phụ kiện cho mèo",
    "Áo quần",
    "Phụ kiện",
    "Khác",
]

BG = "#ffd18a"
CARD = "#fff8ea"
TEXT = "#5a2d14"
MUTED = "#9b6743"
PRIMARY = "#ff8a2a"
GREEN = "#35c985"
RED = "#ef4444"
YELLOW = "#facc15"
BORDER = "#ffc66d"


def admin_panel_screen():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    win = ctk.CTkToplevel()
    win.title("Quản trị Admin")
    win.geometry("1120x680")
    win.configure(fg_color=BG)
    make_fullscreen(win, "Quản trị Admin")

    header = ctk.CTkFrame(win, height=62, corner_radius=0, fg_color=PRIMARY)
    header.pack(fill="x")
    header.pack_propagate(False)

    ctk.CTkLabel(
        header,
        text="Admin Panel",
        font=ctk.CTkFont(size=22, weight="bold"),
        text_color="white"
    ).pack(side="left", padx=22)

    tabs = ctk.CTkTabview(win, fg_color=BG, segmented_button_selected_color=PRIMARY)
    tabs.pack(fill="both", expand=True, padx=16, pady=16)

    tab_products = tabs.add("Sản phẩm")
    tab_bookings = tabs.add("Đặt lịch Spa/Hotel")
    tab_orders = tabs.add("Đơn hàng")
    tab_users = tabs.add("Người dùng")

    _product_tab(tab_products)
    _bookings_tab(tab_bookings)
    _orders_tab(tab_orders)
    _users_tab(tab_users)


def _section_title(parent, text):
    ctk.CTkLabel(
        parent,
        text=text,
        font=ctk.CTkFont(size=18, weight="bold"),
        text_color=TEXT
    ).pack(anchor="w", padx=12, pady=(12, 8))


def _make_row(parent):
    return ctk.CTkFrame(
        parent,
        corner_radius=14,
        fg_color=CARD,
        border_width=2,
        border_color=BORDER
    )


def _product_tab(parent):
    _section_title(parent, "Quản lý sản phẩm")

    toolbar = ctk.CTkFrame(parent, fg_color="transparent")
    toolbar.pack(fill="x", padx=12, pady=(0, 8))

    list_frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
    list_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def refresh():
        for w in list_frame.winfo_children():
            w.destroy()

        products = get_all_products()

        if not products:
            ctk.CTkLabel(
                list_frame,
                text="Chưa có sản phẩm nào.",
                text_color=MUTED,
                font=ctk.CTkFont(size=14)
            ).pack(pady=40)
            return

        for pid, name, price, qty, cat, img in products:
            row = _make_row(list_frame)
            row.pack(fill="x", pady=6, padx=2)

            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", fill="both", expand=True, padx=14, pady=12)

            ctk.CTkLabel(
                info,
                text=f"#{pid} - {name}",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=TEXT
            ).pack(anchor="w")

            ctk.CTkLabel(
                info,
                text=f"Giá: {price:,}đ  |  Tồn kho: {qty}  |  Danh mục: {cat}",
                font=ctk.CTkFont(size=12),
                text_color=MUTED
            ).pack(anchor="w", pady=(3, 0))

            if img:
                ctk.CTkLabel(
                    info,
                    text=f"Ảnh: {img}",
                    font=ctk.CTkFont(size=11),
                    text_color=MUTED
                ).pack(anchor="w", pady=(3, 0))

            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.pack(side="right", padx=14, pady=12)

            ctk.CTkButton(
                actions,
                text="Sửa",
                width=96,
                height=34,
                corner_radius=10,
                fg_color=YELLOW,
                hover_color="#eab308",
                command=lambda p=(pid, name, price, qty, cat, img): _product_form(
                    parent, "Sửa sản phẩm", p, refresh
                )
            ).pack(pady=(0, 8))

            def del_p(p_id=pid, p_name=name):
                if messagebox.askyesno("Xoá", f"Xoá sản phẩm '{p_name}'?", parent=parent):
                    delete_product(p_id)
                    refresh()

            ctk.CTkButton(
                actions,
                text="Xoá",
                width=96,
                height=34,
                corner_radius=10,
                fg_color=RED,
                hover_color="#dc2626",
                command=del_p
            ).pack()

    ctk.CTkButton(
        toolbar,
        text="+ Thêm sản phẩm",
        height=38,
        corner_radius=12,
        fg_color=PRIMARY,
        hover_color="#f97316",
        command=lambda: _product_form(parent, "Thêm sản phẩm", None, refresh)
    ).pack(side="left", padx=(0, 8))

    ctk.CTkButton(
        toolbar,
        text="Làm mới",
        height=38,
        corner_radius=12,
        fg_color=GREEN,
        hover_color="#16a765",
        command=refresh
    ).pack(side="left")

    refresh()


def _product_form(parent, title, data, refresh):
    popup = ctk.CTkToplevel(parent)
    popup.title(title)
    popup.geometry("460x500")
    popup.resizable(False, False)
    popup.configure(fg_color=BG)
    make_popup_front(popup, title)
    popup.grab_set()

    ctk.CTkLabel(
        popup,
        text=title,
        font=ctk.CTkFont(size=22, weight="bold"),
        text_color=TEXT
    ).pack(pady=(24, 16))

    form = ctk.CTkFrame(
        popup,
        corner_radius=18,
        fg_color=CARD,
        border_width=2,
        border_color=BORDER
    )
    form.pack(fill="both", expand=True, padx=24, pady=(0, 24))

    d = data or (None, "", 0, 0, "Khác", "")

    name_e = ctk.CTkEntry(form, width=340, height=40, placeholder_text="Tên sản phẩm")
    name_e.insert(0, str(d[1]))
    name_e.pack(pady=(24, 8))

    price_e = ctk.CTkEntry(form, width=340, height=40, placeholder_text="Giá")
    price_e.insert(0, str(d[2]))
    price_e.pack(pady=8)

    qty_e = ctk.CTkEntry(form, width=340, height=40, placeholder_text="Tồn kho")
    qty_e.insert(0, str(d[3]))
    qty_e.pack(pady=8)

    cat_var = tk.StringVar(value=d[4] if d[4] in CATEGORIES else "Khác")
    ctk.CTkOptionMenu(form, width=340, height=40, values=CATEGORIES, variable=cat_var).pack(pady=8)

    img_var = tk.StringVar(value=d[5] or "")

    img_row = ctk.CTkFrame(form, fg_color="transparent")
    img_row.pack(pady=8)

    img_e = ctk.CTkEntry(img_row, width=244, height=40, textvariable=img_var, state="readonly")
    img_e.pack(side="left", padx=(0, 8))

    def browse():
        path = filedialog.askopenfilename(filetypes=[("Image", "*.png *.jpg *.jpeg")])
        if not path:
            return

        os.makedirs("assets/products", exist_ok=True)
        dest = os.path.join("assets/products", os.path.basename(path))
        shutil.copy(path, dest)
        img_var.set(dest)

    ctk.CTkButton(img_row, text="Chọn ảnh", width=88, height=40, command=browse).pack(side="left")

    def save():
        name = name_e.get().strip()

        try:
            price = int(price_e.get())
            qty = int(qty_e.get())
        except ValueError:
            messagebox.showerror("Lỗi", "Giá và tồn kho phải là số", parent=popup)
            return

        if not name:
            messagebox.showerror("Lỗi", "Nhập tên sản phẩm", parent=popup)
            return

        if price < 0 or qty < 0:
            messagebox.showerror("Lỗi", "Giá và tồn kho không được âm", parent=popup)
            return

        if data:
            update_product(data[0], name, price, qty, cat_var.get(), img_var.get())
        else:
            add_product(name, price, qty, img_var.get(), cat_var.get())

        messagebox.showinfo("OK", "Lưu thành công!", parent=popup)
        popup.destroy()
        refresh()

    ctk.CTkButton(
        form,
        text="Lưu",
        width=340,
        height=42,
        corner_radius=12,
        fg_color=GREEN,
        hover_color="#16a765",
        command=save
    ).pack(pady=(18, 10))


def _bookings_tab(parent):
    _section_title(parent, "Tất cả lịch đặt dịch vụ")

    frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
    frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def refresh():
        for w in frame.winfo_children():
            w.destroy()

        rows = get_bookings()

        if not rows:
            ctk.CTkLabel(
                frame,
                text="Chưa có lịch đặt nào.",
                text_color=MUTED,
                font=ctk.CTkFont(size=14)
            ).pack(pady=40)
            return

        for bid, uname, btype, service, date, days, total, status, created in rows:
            row = _make_row(frame)
            row.pack(fill="x", pady=6, padx=2)

            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", fill="both", expand=True, padx=14, pady=12)

            label_type = "Spa" if btype == "spa" else "Hotel"

            ctk.CTkLabel(
                info,
                text=f"#{bid} - {label_type}: {service}",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=TEXT
            ).pack(anchor="w")

            ctk.CTkLabel(
                info,
                text=f"User: {uname}  |  Ngày: {date}  |  Số ngày: {days}",
                font=ctk.CTkFont(size=12),
                text_color=MUTED
            ).pack(anchor="w", pady=(3, 0))

            ctk.CTkLabel(
                info,
                text=f"Tổng: {total:,}đ  |  Trạng thái: {status}  |  Đặt lúc: {created}",
                font=ctk.CTkFont(size=12),
                text_color=MUTED
            ).pack(anchor="w", pady=(3, 0))

            # ✅ GROUP BUTTON (CHO ĐẸP)
            action = ctk.CTkFrame(row, fg_color="transparent")
            action.pack(side="right", padx=14, pady=12)

            # ====== XÁC NHẬN ======
            def confirm(b_id=bid):
                update_booking_status(b_id, "Đã xác nhận")
                messagebox.showinfo("OK", "Đã xác nhận lịch!", parent=parent)
                refresh()

            ctk.CTkButton(
                action,
                text="Xác nhận",
                width=120,
                height=36,
                corner_radius=10,
                fg_color=GREEN,
                hover_color="#16a765",
                command=confirm
            ).pack(pady=(0, 6))

            # ====== XOÁ ======
            def del_booking(b_id=bid, user=uname):
                if messagebox.askyesno("Xoá", f"Xoá lịch #{b_id} của {user}?", parent=parent):
                    cancel_booking(b_id, user)  #
                    messagebox.showinfo("OK", "Đã xoá lịch!", parent=parent)
                    refresh()

            ctk.CTkButton(
                action,
                text="Xoá",
                width=120,
                height=36,
                corner_radius=10,
                fg_color=RED,
                hover_color="#dc2626",
                command=del_booking
            ).pack()

    refresh()


def _orders_tab(parent):
    status_list = [
        "Đang xử lý",
        "Đã xác nhận",
        "Đang vận chuyển",
        "Hoàn tất đơn hàng"
    ]

    _section_title(parent, "Tất cả đơn hàng")

    frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
    frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def refresh():
        for w in frame.winfo_children():
            w.destroy()

        orders = get_orders()

        if not orders:
            ctk.CTkLabel(
                frame,
                text="Chưa có đơn hàng nào.",
                text_color=MUTED,
                font=ctk.CTkFont(size=14)
            ).pack(pady=40)
            return

        for oid, uname, items_json, total, status, created in orders:
            row = _make_row(frame)
            row.pack(fill="x", pady=6, padx=2)

            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", fill="both", expand=True, padx=14, pady=12)

            ctk.CTkLabel(
                info,
                text=f"Đơn #{oid} - {uname}",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=TEXT
            ).pack(anchor="w")

            ctk.CTkLabel(
                info,
                text=f"Tổng tiền: {total:,}đ",
                font=ctk.CTkFont(size=13),
                text_color=RED
            ).pack(anchor="w", pady=(3, 0))

            ctk.CTkLabel(
                info,
                text=f"Thời gian: {created}",
                font=ctk.CTkFont(size=12),
                text_color=MUTED
            ).pack(anchor="w", pady=(3, 0))

            action = ctk.CTkFrame(row, fg_color="transparent")
            action.pack(side="right", padx=14, pady=12)

            status_var = tk.StringVar(value=status)

            ctk.CTkOptionMenu(
                action,
                values=status_list,
                variable=status_var,
                width=170,
                height=34
            ).pack(pady=(0, 8))

            def update_st(o_id=oid, var=status_var):
                update_order_status(o_id, var.get())
                messagebox.showinfo("OK", "Cập nhật trạng thái thành công!", parent=parent)
                refresh()

            ctk.CTkButton(
                action,
                text="Cập nhật",
                width=170,
                height=34,
                corner_radius=10,
                fg_color=GREEN,
                hover_color="#16a765",
                command=update_st
            ).pack(pady=(0, 8))

            def del_order(o_id=oid):
                if messagebox.askyesno("Xoá", f"Xoá đơn hàng ID {o_id}?", parent=parent):
                    delete_order(o_id)
                    refresh()

            ctk.CTkButton(
                action,
                text="Xoá đơn",
                width=170,
                height=34,
                corner_radius=10,
                fg_color=RED,
                hover_color="#dc2626",
                command=del_order
            ).pack()

    refresh()


def _users_tab(parent):
    _section_title(parent, "Danh sách người dùng")

    frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
    frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    users = get_all_users()

    if not users:
        ctk.CTkLabel(
            frame,
            text="Chưa có người dùng nào.",
            text_color=MUTED,
            font=ctk.CTkFont(size=14)
        ).pack(pady=40)
        return

    for uid, uname, contact, address, role in users:
        row = _make_row(frame)
        row.pack(fill="x", pady=6, padx=2)

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(fill="x", padx=14, pady=12)

        ctk.CTkLabel(
            info,
            text=f"#{uid} - {uname}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=TEXT
        ).pack(anchor="w")

        ctk.CTkLabel(
            info,
            text=f"Liên hệ: {contact}  |  Địa chỉ: {address or 'Chưa có'}  |  Vai trò: {role}",
            font=ctk.CTkFont(size=12),
            text_color=MUTED
        ).pack(anchor="w", pady=(3, 0))