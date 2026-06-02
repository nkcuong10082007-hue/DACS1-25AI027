import os
import shutil
import customtkinter as ctk
from tkinter import messagebox, filedialog
from PIL import Image

from database.pet_db import get_pets, add_pet, update_pet, delete_pet
from gui.app_style import make_fullscreen, make_popup_front


BG = "#ffd18a"
CARD = "#fff8ea"
TEXT = "#5a2d14"
MUTED = "#9b6743"
PRIMARY = "#ff8a2a"
GREEN = "#35c985"
RED = "#ef4444"
YELLOW = "#facc15"


def my_pets_screen(username):
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    win = ctk.CTkToplevel()
    win.title("Thú cưng của tôi")
    win.geometry("900x640")
    win.configure(fg_color=BG)
    make_fullscreen(win, "Thú cưng của tôi")

    header = ctk.CTkFrame(win, height=72, corner_radius=0, fg_color=PRIMARY)
    header.pack(fill="x")
    header.pack_propagate(False)

    ctk.CTkLabel(
        header,
        text="Thú cưng của tôi",
        font=ctk.CTkFont(size=23, weight="bold"),
        text_color="white"
    ).pack(side="left", padx=24)

    ctk.CTkButton(
        header,
        text="+ Thêm thú cưng",
        width=150,
        height=40,
        corner_radius=12,
        fg_color="white",
        hover_color="#ffe6b8",
        text_color=PRIMARY,
        command=lambda: _add_pet(win, username, refresh)
    ).pack(side="right", padx=24)

    content = ctk.CTkScrollableFrame(win, fg_color="transparent")
    content.pack(fill="both", expand=True, padx=18, pady=18)

    images = []

    def refresh():
        for w in content.winfo_children():
            w.destroy()
        images.clear()

        pets = get_pets(username)

        if not pets:
            ctk.CTkLabel(
                content,
                text="Bạn chưa thêm thú cưng nào",
                font=ctk.CTkFont(size=15),
                text_color=MUTED
            ).pack(pady=60)
            return

        for pid, name, species, breed, age, weight, notes, img_path in pets:
            card = ctk.CTkFrame(
                content,
                corner_radius=16,
                fg_color=CARD,
                border_width=2,
                border_color="#ffc66d"
            )
            card.pack(fill="x", pady=7, padx=2)

            avatar_box = ctk.CTkFrame(card, width=92, height=92, corner_radius=16, fg_color="#ffe6b8")
            avatar_box.pack(side="left", padx=16, pady=14)
            avatar_box.pack_propagate(False)

            image_loaded = False
            if img_path and os.path.exists(img_path):
                try:
                    img = Image.open(img_path).resize((82, 82))
                    photo = ctk.CTkImage(light_image=img, dark_image=img, size=(82, 82))
                    images.append(photo)
                    ctk.CTkLabel(avatar_box, image=photo, text="").pack(expand=True)
                    image_loaded = True
                except Exception:
                    image_loaded = False

            if not image_loaded:
                ctk.CTkLabel(
                    avatar_box,
                    text="Pet",
                    font=ctk.CTkFont(size=18, weight="bold"),
                    text_color=MUTED
                ).pack(expand=True)

            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="both", expand=True, padx=(0, 12), pady=14)

            ctk.CTkLabel(
                info,
                text=name,
                font=ctk.CTkFont(size=17, weight="bold"),
                text_color=TEXT
            ).pack(anchor="w")

            ctk.CTkLabel(
                info,
                text=f"{species} | {breed} | {age} tuổi | {weight} kg",
                font=ctk.CTkFont(size=13),
                text_color=MUTED
            ).pack(anchor="w", pady=(4, 0))

            if notes:
                ctk.CTkLabel(
                    info,
                    text=f"Ghi chú: {notes}",
                    font=ctk.CTkFont(size=12),
                    text_color=MUTED,
                    wraplength=520,
                    justify="left"
                ).pack(anchor="w", pady=(4, 0))

            actions = ctk.CTkFrame(card, fg_color="transparent")
            actions.pack(side="right", padx=16, pady=14)

            ctk.CTkButton(
                actions,
                text="Sửa",
                width=100,
                height=34,
                corner_radius=10,
                fg_color=YELLOW,
                hover_color="#eab308",
                command=lambda p=(pid, name, species, breed, age, weight, notes, img_path): _edit_pet(win, username, p, refresh)
            ).pack(pady=(0, 8))

            def rm(p_id=pid, p_name=name):
                if messagebox.askyesno("Xác nhận", f"Xoá thú cưng '{p_name}'?", parent=win):
                    delete_pet(p_id, username)
                    refresh()

            ctk.CTkButton(
                actions,
                text="Xoá",
                width=100,
                height=34,
                corner_radius=10,
                fg_color=RED,
                hover_color="#dc2626",
                command=rm
            ).pack()

    refresh()


def _pet_form(parent, title, on_save, defaults=None):
    d = defaults or {}

    popup = ctk.CTkToplevel(parent)
    popup.title(title)
    popup.geometry("480x580")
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
        border_color="#ffc66d"
    )
    form.pack(fill="both", expand=True, padx=24, pady=(0, 24))

    name_e = ctk.CTkEntry(form, width=360, height=40, placeholder_text="Tên thú cưng")
    name_e.insert(0, str(d.get("name", "")))
    name_e.pack(pady=(24, 8))

    species_e = ctk.CTkEntry(form, width=360, height=40, placeholder_text="Loài")
    species_e.insert(0, str(d.get("species", "")))
    species_e.pack(pady=8)

    breed_e = ctk.CTkEntry(form, width=360, height=40, placeholder_text="Giống")
    breed_e.insert(0, str(d.get("breed", "")))
    breed_e.pack(pady=8)

    age_e = ctk.CTkEntry(form, width=360, height=40, placeholder_text="Tuổi")
    age_e.insert(0, str(d.get("age", "")))
    age_e.pack(pady=8)

    weight_e = ctk.CTkEntry(form, width=360, height=40, placeholder_text="Cân nặng kg")
    weight_e.insert(0, str(d.get("weight", "")))
    weight_e.pack(pady=8)

    notes_e = ctk.CTkEntry(form, width=360, height=40, placeholder_text="Ghi chú")
    notes_e.insert(0, str(d.get("notes", "")))
    notes_e.pack(pady=8)

    img_var = ctk.StringVar(value=d.get("image", ""))

    img_row = ctk.CTkFrame(form, fg_color="transparent")
    img_row.pack(pady=8)

    img_e = ctk.CTkEntry(img_row, width=250, height=40, textvariable=img_var, state="readonly")
    img_e.pack(side="left", padx=(0, 8))

    def browse():
        path = filedialog.askopenfilename(filetypes=[("Image", "*.png *.jpg *.jpeg")])
        if not path:
            return

        os.makedirs("assets/pets", exist_ok=True)
        dest = os.path.join("assets/pets", os.path.basename(path))
        shutil.copy(path, dest)
        img_var.set(dest)

    ctk.CTkButton(img_row, text="Chọn ảnh", width=100, height=40, command=browse).pack(side="left")

    def save():
        name = name_e.get().strip()
        species = species_e.get().strip()
        breed = breed_e.get().strip()

        try:
            age = int(age_e.get())
            weight = float(weight_e.get())
        except ValueError:
            messagebox.showerror("Lỗi", "Tuổi phải là số nguyên, cân nặng là số thực", parent=popup)
            return

        if not name:
            messagebox.showerror("Lỗi", "Nhập tên thú cưng", parent=popup)
            return

        if age < 0 or weight <= 0:
            messagebox.showerror("Lỗi", "Tuổi và cân nặng không hợp lệ", parent=popup)
            return

        on_save(
            name,
            species,
            breed,
            age,
            weight,
            notes_e.get().strip(),
            img_var.get()
        )
        popup.destroy()

    ctk.CTkButton(
        form,
        text="Lưu",
        width=360,
        height=42,
        corner_radius=12,
        fg_color=GREEN,
        hover_color="#16a765",
        command=save
    ).pack(pady=(18, 10))


def _add_pet(parent, username, refresh):
    def on_save(name, species, breed, age, weight, notes, image):
        add_pet(username, name, species, breed, age, weight, notes, image)
        refresh()

    _pet_form(parent, "Thêm thú cưng", on_save)


def _edit_pet(parent, username, pet_data, refresh):
    pid, name, species, breed, age, weight, notes, image = pet_data

    defaults = {
        "name": name,
        "species": species,
        "breed": breed,
        "age": age,
        "weight": weight,
        "notes": notes,
        "image": image,
    }

    def on_save(n, s, b, a, w, no, img):
        update_pet(pid, n, s, b, a, w, no, img)
        refresh()

    _pet_form(parent, f"Sửa {name}", on_save, defaults)