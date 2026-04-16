"""Страница входа — CustomTkinter."""

import customtkinter as ctk
from tkinter import messagebox
from pages.base_page import BasePage, FG, FG_ALT, BORDER, TEXT, TEXT_MUTED, ACCENT, ACCENT_HOVER
from utils import validate_email
import database as db


class LoginPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "🔐  Вход")
        self.clear()

        card = ctk.CTkFrame(self.scroll, fg_color=FG, corner_radius=18,
                            border_width=1, border_color=BORDER)
        card.pack(padx=40, pady=40)

        ctk.CTkLabel(card, text="Email", font=ctk.CTkFont(size=11, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w", padx=22, pady=(18, 4))
        self.email_entry = ctk.CTkEntry(card, font=ctk.CTkFont(size=13), height=44, corner_radius=10,
                                        fg_color=FG_ALT, text_color=TEXT,
                                        border_width=0, placeholder_text="example@mail.ru")
        self.email_entry.pack(fill="x", padx=22, pady=(0, 14))

        ctk.CTkLabel(card, text="Пароль", font=ctk.CTkFont(size=11, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w", padx=22, pady=(0, 4))
        self.password_entry = ctk.CTkEntry(card, font=ctk.CTkFont(size=13), height=44, corner_radius=10,
                                           fg_color=FG_ALT, text_color=TEXT,
                                           border_width=0, show="*")
        self.password_entry.pack(fill="x", padx=22, pady=(0, 20))

        ctk.CTkButton(card, text="Войти", font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      text_color="#fff", height=46, corner_radius=12,
                      command=self._login).pack(fill="x", padx=22, pady=(0, 16))

        ctk.CTkLabel(card, text="Нет аккаунта?", font=ctk.CTkFont(size=11),
                     text_color=TEXT_MUTED).pack(pady=(0, 2))
        link = ctk.CTkLabel(card, text="Зарегистрироваться",
                            font=ctk.CTkFont(size=11, underline=True),
                            text_color=ACCENT, cursor="hand2")
        link.pack(pady=(0, 16))
        link.bind("<Button-1>", lambda e: self.app.show_page("register"))

    def _login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        if not email or not password:
            messagebox.showwarning("Ошибка", "Заполните все поля")
            return
        user = db.find_user(email)
        if not user:
            messagebox.showerror("Ошибка", "Пользователь не найден")
            return
        if user["password"] != password:
            messagebox.showerror("Ошибка", "Неверный пароль")
            return
        self.app.current_user = user
        messagebox.showinfo("Успех", f"Добро пожаловать, {user['name']}!")
        self.app.show_page("home")
        self.app.home.update_auth_ui()
