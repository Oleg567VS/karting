"""Страница регистрации — CustomTkinter."""

import customtkinter as ctk
from tkinter import messagebox
from pages.base_page import BasePage, FG, FG_ALT, BORDER, TEXT, TEXT_MUTED, ACCENT, ACCENT_HOVER
from utils import validate_email, validate_phone, check_age_18plus
import database as db


class RegisterPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "📝  Регистрация")
        self.clear()

        card = ctk.CTkFrame(self.scroll, fg_color=FG, corner_radius=18,
                            border_width=1, border_color=BORDER)
        card.pack(padx=40, pady=30)

        fields = {}
        for label_text, placeholder, show in [
            ("Имя", "Ваше имя", False),
            ("Email", "example@mail.ru", False),
            ("Телефон", "+7 (999) 123-45-67", False),
            ("Дата рождения", "ДД.ММ.ГГГГ", False),
            ("Пароль", "••••••••", True),
        ]:
            ctk.CTkLabel(card, text=label_text, font=ctk.CTkFont(size=11, weight="bold"),
                         text_color=TEXT_MUTED).pack(anchor="w", padx=22, pady=(14, 4))
            e = ctk.CTkEntry(card, font=ctk.CTkFont(size=13), height=44, corner_radius=10,
                             fg_color=FG_ALT, text_color=TEXT,
                             border_width=0, show="*" if show else "", placeholder_text=placeholder)
            e.pack(fill="x", padx=22, pady=(0, 4))
            fields[label_text] = e

        self.name_entry = fields["Имя"]
        self.email_entry = fields["Email"]
        self.phone_entry = fields["Телефон"]
        self.birth_entry = fields["Дата рождения"]
        self.password_entry = fields["Пароль"]

        ctk.CTkButton(card, text="Зарегистрироваться",
                      font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      text_color="#fff", height=46, corner_radius=12,
                      command=self._do_register).pack(fill="x", padx=22, pady=(16, 16))

        ctk.CTkLabel(card, text="Уже есть аккаунт?", font=ctk.CTkFont(size=11),
                     text_color=TEXT_MUTED).pack(pady=(0, 2))
        link = ctk.CTkLabel(card, text="Войти",
                            font=ctk.CTkFont(size=11, underline=True),
                            text_color=ACCENT, cursor="hand2")
        link.pack(pady=(0, 16))
        link.bind("<Button-1>", lambda e: self.app.show_page("login"))

    def _do_register(self):
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        phone = self.phone_entry.get().strip()
        birth = self.birth_entry.get().strip()
        password = self.password_entry.get()
        if not name or not email or not phone or not birth or not password:
            messagebox.showwarning("Ошибка", "Заполните все поля")
            return
        if not validate_email(email):
            messagebox.showwarning("Ошибка", "Некорректный email")
            return
        if not validate_phone(phone):
            messagebox.showwarning("Ошибка", "Некорректный телефон")
            return
        ok, msg = check_age_18plus(birth)
        if not ok:
            messagebox.showwarning("Ошибка", f"Дата рождения: {msg}")
            return
        if len(password) < 4:
            messagebox.showwarning("Ошибка", "Пароль минимум 4 символа")
            return
        ok, user = db.create_user(name, email, password, phone=phone, birth_date=birth)
        if ok:
            self.app.current_user = user
            messagebox.showinfo("Успех", "Аккаунт создан!")
            self.app.show_page("home")
            self.app.home.update_auth_ui()
        else:
            messagebox.showerror("Ошибка", "Пользователь с таким email уже существует")
