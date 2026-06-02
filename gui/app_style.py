import customtkinter as ctk


# Cute pet-shop palette: warm peach background, cream cards, candy accents.
BG = "#ffd18a"
BG_2 = "#ffe6b8"
CARD = "#fff8ea"
CARD_2 = "#ffffff"

TEXT = "#5a2d14"
MUTED = "#9b6743"

PRIMARY = "#ff8a2a"
PRIMARY_HOVER = "#f97316"

PINK = "#ff6f91"
PINK_HOVER = "#f43f5e"

GREEN = "#35c985"
GREEN_HOVER = "#16a765"

BLUE = "#42bdf5"
BLUE_HOVER = "#1597d4"

PURPLE = "#a78bfa"
PURPLE_HOVER = "#8b5cf6"

RED = "#ef4444"
RED_HOVER = "#dc2626"

YELLOW = "#facc15"
YELLOW_HOVER = "#eab308"

DARK = "#7c3a12"
SIDEBAR = "#7c3a12"
BORDER = "#ffc66d"


def apply_app_theme():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")


def make_fullscreen(win, title=None, bring_front=True):
    if title:
        win.title(title)

    try:
        win.state("zoomed")
    except Exception:
        try:
            win.attributes("-zoomed", True)
        except Exception:
            win.geometry("1200x760")

    win.configure(fg_color=BG)

    if bring_front:
        win.after(80, lambda: _bring_to_front(win))


def _bring_to_front(win):
    try:
        win.lift()
        win.focus_force()
        win.attributes("-topmost", True)
        win.after(350, lambda: win.attributes("-topmost", False))
    except Exception:
        pass


def make_popup_front(win, title=None):
    if title:
        win.title(title)
    win.configure(fg_color=BG)
    win.after(80, lambda: _bring_to_front(win))


def cute_header(parent, title, subtitle=None, color=PRIMARY):
    header = ctk.CTkFrame(parent, height=86, corner_radius=0, fg_color=color)
    header.pack(fill="x")
    header.pack_propagate(False)

    title_box = ctk.CTkFrame(header, fg_color="transparent")
    title_box.pack(side="left", padx=28, pady=12)

    ctk.CTkLabel(
        title_box,
        text=title,
        font=ctk.CTkFont(size=26, weight="bold"),
        text_color="white"
    ).pack(anchor="w")

    if subtitle:
        ctk.CTkLabel(
            title_box,
            text=subtitle,
            font=ctk.CTkFont(size=13),
            text_color="#fff7ed"
        ).pack(anchor="w", pady=(2, 0))

    return header


def cute_card(parent, **kwargs):
    return ctk.CTkFrame(
        parent,
        corner_radius=22,
        fg_color=CARD,
        border_width=2,
        border_color=BORDER,
        **kwargs
    )


def primary_button(parent, text, command=None, width=130):
    return ctk.CTkButton(
        parent,
        text=text,
        width=width,
        height=42,
        corner_radius=18,
        fg_color=PRIMARY,
        hover_color=PRIMARY_HOVER,
        text_color="white",
        font=ctk.CTkFont(size=14, weight="bold"),
        command=command
    )


def green_button(parent, text, command=None, width=130):
    return ctk.CTkButton(
        parent,
        text=text,
        width=width,
        height=42,
        corner_radius=18,
        fg_color=GREEN,
        hover_color=GREEN_HOVER,
        text_color="white",
        font=ctk.CTkFont(size=14, weight="bold"),
        command=command
    )


def red_button(parent, text, command=None, width=130):
    return ctk.CTkButton(
        parent,
        text=text,
        width=width,
        height=42,
        corner_radius=18,
        fg_color=RED,
        hover_color=RED_HOVER,
        text_color="white",
        font=ctk.CTkFont(size=14, weight="bold"),
        command=command
    )