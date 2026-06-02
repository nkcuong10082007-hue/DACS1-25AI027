def center(win, width=None, height=None):
    win.update_idletasks()

    if width is None:
        width = win.winfo_width()
    if height is None:
        height = win.winfo_height()

    screen_width = win.winfo_screenwidth()
    screen_height = win.winfo_screenheight()

    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)

    win.geometry(f"{width}x{height}+{x}+{y}")