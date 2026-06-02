import re
import customtkinter as ctk
from tkinter import messagebox

from database.db import add_user, check_login, reset_password
from gui.app_style import BG, CARD, TEXT, MUTED, GREEN, make_popup_front


def valid_contact(contact):
    email = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    phone = r"^0\d{9}$"
    return re.match(email, contact) or re.match(phone, contact)


def login_screen():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("Pet Care System - Đăng nhập")
    root.geometry("460x560")
    root.resizable(False, False)
    root.configure(fg_color=BG)

    card = ctk.CTkFrame(
        root,
        corner_radius=24,
        fg_color=CARD,
        border_width=2,
        border_color="#ffc66d"
    )
    card.pack(fill="both", expand=True, padx=36, pady=36)

    ctk.CTkLabel(
        card,
        text="Pet Care System",
        font=ctk.CTkFont(size=28, weight="bold"),
        text_color=TEXT
    ).pack(pady=(30, 4))

    ctk.CTkLabel(
        card,
        text="Đăng nhập hoặc tạo tài khoản mới",
        font=ctk.CTkFont(size=13),
        text_color=MUTED
    ).pack(pady=(0, 24))

    entry_user = ctk.CTkEntry(card, width=330, height=42, placeholder_text="Tên đăng nhập")
    entry_user.pack(pady=7)

    entry_pass = ctk.CTkEntry(card, width=330, height=42, placeholder_text="Mật khẩu", show="*")
    entry_pass.pack(pady=7)

    entry_contact = ctk.CTkEntry(card, width=330, height=42, placeholder_text="Gmail hoặc SĐT")
    entry_contact.pack(pady=7)

    entry_address = ctk.CTkEntry(card, width=330, height=42, placeholder_text="Địa chỉ")
    entry_address.pack(pady=7)

    def login():
        user = check_login(entry_user.get().strip(), entry_pass.get())
        if user:
            root.withdraw()
            from gui.home import home_screen
            home_screen(user[1], user[2], root)
        else:
            messagebox.showerror("Lỗi", "Sai tài khoản hoặc mật khẩu", parent=root)

    def register():
        username = entry_user.get().strip()
        password = entry_pass.get()
        contact = entry_contact.get().strip()
        address = entry_address.get().strip()

        if not username or not password:
            messagebox.showerror("Lỗi", "Vui lòng nhập tên đăng nhập và mật khẩu", parent=root)
            return

        if len(password) < 6:
            messagebox.showerror("Lỗi", "Mật khẩu phải từ 6 ký tự", parent=root)
            return

        if not valid_contact(contact):
            messagebox.showerror("Lỗi", "Gmail hoặc SĐT không hợp lệ", parent=root)
            return

        if not address:
            messagebox.showerror("Lỗi", "Vui lòng nhập địa chỉ", parent=root)
            return

        if add_user(username, password, contact, address):
            messagebox.showinfo("Thành công", "Đăng ký thành công! Hãy đăng nhập.", parent=root)
        else:
            messagebox.showerror("Lỗi", "Tên đăng nhập đã tồn tại", parent=root)

    def forgot_password():
        username = entry_user.get().strip()
        contact = entry_contact.get().strip()

        if not username or not contact:
            messagebox.showerror("Lỗi", "Nhập tên đăng nhập và Gmail/SĐT để xác minh", parent=root)
            return

        fw = ctk.CTkToplevel(root)
        fw.title("Đổi mật khẩu")
        fw.geometry("360x230")
        fw.resizable(False, False)
        make_popup_front(fw, "Đổi mật khẩu")
        fw.grab_set()

        ctk.CTkLabel(
            fw,
            text="Đổi mật khẩu",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=TEXT
        ).pack(pady=(24, 8))

        new_entry = ctk.CTkEntry(fw, width=280, height=40, placeholder_text="Mật khẩu mới", show="*")
        new_entry.pack(pady=10)

        def do_reset():
            new_pw = new_entry.get()
            if len(new_pw) < 6:
                messagebox.showerror("Lỗi", "Mật khẩu mới phải từ 6 ký tự", parent=fw)
                return

            if reset_password(username, contact, new_pw):
                messagebox.showinfo("OK", "Đổi mật khẩu thành công!", parent=fw)
                fw.destroy()
            else:
                messagebox.showerror("Lỗi", "Thông tin không khớp", parent=fw)

        ctk.CTkButton(fw, text="Xác nhận", height=40, command=do_reset).pack(pady=12)

    ctk.CTkButton(
        card,
        text="Đăng nhập",
        width=330,
        height=44,
        corner_radius=12,
        font=ctk.CTkFont(size=14, weight="bold"),
        command=login
    ).pack(pady=(20, 8))

    ctk.CTkButton(
        card,
        text="Đăng ký",
        width=330,
        height=44,
        corner_radius=12,
        fg_color=GREEN,
        hover_color="#16a765",
        font=ctk.CTkFont(size=14, weight="bold"),
        command=register
    ).pack(pady=8)

    ctk.CTkButton(
        card,
        text="Quên mật khẩu?",
        width=170,
        height=34,
        fg_color="transparent",
        hover_color="#ffe6b8",
        text_color=MUTED,
        command=forgot_password
    ).pack(pady=(8, 0))

    root.mainloop()