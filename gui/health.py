import customtkinter as ctk
from tkinter import messagebox

from database.health_db import save_health, get_history
from gui.app_style import make_fullscreen


BG = "#ffd18a"
CARD = "#fff8ea"
TEXT = "#5a2d14"
MUTED = "#9b6743"
PRIMARY = "#ff8a2a"
GREEN = "#35c985"
RED = "#ef4444"
YELLOW = "#facc15"


SYMPTOMS = [
    "Bỏ ăn",
    "Mệt mỏi",
    "Rụng lông",
    "Ngứa da",
    "Ít vận động",
    "Nôn mửa",
    "Tiêu chảy",
    "Khó thở",
]


def health_screen(username="guest"):
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    win = ctk.CTkToplevel()
    win.title("Sức khỏe thú cưng")
    win.geometry("860x680")
    win.configure(fg_color=BG)
    make_fullscreen(win, "Sức khỏe thú cưng")

    header = ctk.CTkFrame(win, height=72, corner_radius=0, fg_color=PRIMARY)
    header.pack(fill="x")
    header.pack_propagate(False)

    ctk.CTkLabel(
        header,
        text="Theo dõi sức khỏe pet",
        font=ctk.CTkFont(size=23, weight="bold"),
        text_color="white"
    ).pack(side="left", padx=24)

    body = ctk.CTkFrame(win, fg_color="transparent")
    body.pack(fill="both", expand=True, padx=20, pady=20)

    form = ctk.CTkFrame(
        body,
        corner_radius=18,
        fg_color=CARD,
        border_width=2,
        border_color="#ffc66d"
    )
    form.pack(fill="x", pady=(0, 16))

    pet_entry = ctk.CTkEntry(form, width=340, height=40, placeholder_text="Tên thú cưng")
    pet_entry.grid(row=0, column=0, padx=18, pady=(20, 8), sticky="w")

    weight_entry = ctk.CTkEntry(form, width=180, height=40, placeholder_text="Cân nặng kg")
    weight_entry.grid(row=1, column=0, padx=18, pady=8, sticky="w")

    age_entry = ctk.CTkEntry(form, width=180, height=40, placeholder_text="Tuổi")
    age_entry.grid(row=1, column=1, padx=18, pady=8, sticky="w")

    ctk.CTkLabel(
        form,
        text="Triệu chứng",
        font=ctk.CTkFont(size=14, weight="bold"),
        text_color=TEXT
    ).grid(row=2, column=0, padx=18, pady=(14, 4), sticky="w")

    symptoms = {s: ctk.IntVar(value=0) for s in SYMPTOMS}

    sym_box = ctk.CTkFrame(form, fg_color="transparent")
    sym_box.grid(row=3, column=0, columnspan=2, padx=18, pady=(0, 18), sticky="w")

    for idx, (name, var) in enumerate(symptoms.items()):
        r, c = divmod(idx, 2)
        ctk.CTkCheckBox(
            sym_box,
            text=name,
            variable=var,
            font=ctk.CTkFont(size=13)
        ).grid(row=r, column=c, padx=(0, 24), pady=7, sticky="w")

    actions = ctk.CTkFrame(body, fg_color="transparent")
    actions.pack(fill="x", pady=(0, 16))

    result_box = ctk.CTkFrame(
        body,
        corner_radius=18,
        fg_color=CARD,
        border_width=2,
        border_color="#ffc66d"
    )
    result_box.pack(fill="both", expand=True)

    result_text = ctk.CTkTextbox(result_box, height=220, corner_radius=14)
    result_text.pack(fill="both", expand=True, padx=16, pady=16)
    result_text.insert("1.0", "Kết quả phân tích sẽ hiển thị tại đây.")
    result_text.configure(state="disabled")

    def set_result(text):
        result_text.configure(state="normal")
        result_text.delete("1.0", "end")
        result_text.insert("1.0", text)
        result_text.configure(state="disabled")

    def analyze():
        pet_name = pet_entry.get().strip()

        if not pet_name:
            messagebox.showerror("Lỗi", "Nhập tên thú cưng", parent=win)
            return

        try:
            weight = float(weight_entry.get())
            age = int(age_entry.get())
            if weight <= 0 or age < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Lỗi", "Nhập đúng cân nặng và tuổi", parent=win)
            return

        selected = [k for k, v in symptoms.items() if v.get()]
        result = []

        if "Bỏ ăn" in selected and weight < 5:
            result.append("Pet có dấu hiệu thiếu dinh dưỡng, cần bổ sung thức ăn phù hợp.")
        if "Rụng lông" in selected and "Ngứa da" in selected:
            result.append("Nên cho pet đi spa và kiểm tra da liễu.")
        if "Nôn mửa" in selected or "Tiêu chảy" in selected:
            result.append("Có dấu hiệu rối loạn tiêu hóa, nên đưa pet đến bác sĩ thú y.")
        if "Khó thở" in selected:
            result.append("Khó thở là dấu hiệu nghiêm trọng, cần đưa pet đến bác sĩ ngay.")
        if age >= 7:
            result.append("Pet lớn tuổi, nên khám định kỳ mỗi 6 tháng.")
        if "Ít vận động" in selected:
            result.append("Nên tăng cường vận động nhẹ nhàng mỗi ngày.")

        if not result:
            result.append("Pet đang trong tình trạng ổn định. Tiếp tục duy trì chế độ chăm sóc hiện tại.")

        final = "\n".join(f"- {line}" for line in result)

        save_health(
            username,
            pet_name,
            weight,
            age,
            ", ".join(selected) if selected else "Không có",
            final
        )

        set_result(final)
        messagebox.showinfo("Kết quả phân tích", "Đã phân tích và lưu lịch sử sức khỏe.", parent=win)

    def view_history():
        rows = get_history(username)

        hw = ctk.CTkToplevel(win)
        hw.title("Lịch sử sức khỏe")
        hw.geometry("780x560")
        hw.configure(fg_color=BG)
        make_fullscreen(hw, "Lịch sử sức khỏe")
        hw.grab_set()

        header_hw = ctk.CTkFrame(hw, height=64, corner_radius=0, fg_color=PRIMARY)
        header_hw.pack(fill="x")
        header_hw.pack_propagate(False)

        ctk.CTkLabel(
            header_hw,
            text="Lịch sử sức khỏe",
            font=ctk.CTkFont(size=21, weight="bold"),
            text_color="white"
        ).pack(side="left", padx=22)

        content = ctk.CTkScrollableFrame(hw, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=18, pady=18)

        if not rows:
            ctk.CTkLabel(
                content,
                text="Chưa có dữ liệu sức khỏe nào",
                font=ctk.CTkFont(size=15),
                text_color=MUTED
            ).pack(pady=60)
            return

        for pet_name, weight, age, symptoms_text, result, created_date in rows:
            card = ctk.CTkFrame(
                content,
                corner_radius=16,
                fg_color=CARD,
                border_width=2,
                border_color="#ffc66d"
            )
            card.pack(fill="x", pady=7, padx=2)

            ctk.CTkLabel(
                card,
                text=f"{pet_name} - {created_date}",
                font=ctk.CTkFont(size=15, weight="bold"),
                text_color=TEXT
            ).pack(anchor="w", padx=16, pady=(14, 4))

            ctk.CTkLabel(
                card,
                text=f"Cân nặng: {weight}kg | Tuổi: {age}",
                font=ctk.CTkFont(size=12),
                text_color=MUTED
            ).pack(anchor="w", padx=16)

            ctk.CTkLabel(
                card,
                text=f"Triệu chứng: {symptoms_text}",
                font=ctk.CTkFont(size=12),
                text_color=MUTED,
                wraplength=690,
                justify="left"
            ).pack(anchor="w", padx=16, pady=(3, 0))

            ctk.CTkLabel(
                card,
                text=result,
                font=ctk.CTkFont(size=12),
                text_color=PRIMARY,
                wraplength=690,
                justify="left"
            ).pack(anchor="w", padx=16, pady=(6, 14))

    ctk.CTkButton(
        actions,
        text="Phân tích",
        width=140,
        height=42,
        corner_radius=12,
        fg_color=GREEN,
        hover_color="#16a765",
        font=ctk.CTkFont(size=14, weight="bold"),
        command=analyze
    ).pack(side="left", padx=(0, 10))

    ctk.CTkButton(
        actions,
        text="Lịch sử",
        width=140,
        height=42,
        corner_radius=12,
        fg_color=PRIMARY,
        hover_color="#f97316",
        font=ctk.CTkFont(size=14, weight="bold"),
        command=view_history
    ).pack(side="left")