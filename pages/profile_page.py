"""Страница профиля: редактирование данных и мои бронирования."""

import customtkinter as ctk
from tkinter import messagebox
import json

from config import TARIFFS
from pages.base_page import BasePage, FG, FG_ALT, BORDER, TEXT, TEXT_MUTED, ACCENT, ACCENT_HOVER, SUCCESS, DANGER
from utils import validate_email, validate_phone, check_age_18plus
import database as db


class ProfilePage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "👤  Профиль")
        self._profile_ready = False
        self._profile_box = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self._profile_box.pack(fill="x")
        self._bookings_box = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self._bookings_box.pack(fill="x")

    def _clear_box(self, box):
        for w in box.winfo_children():
            w.destroy()

    def refresh(self):
        if not self.app.current_user:
            self.clear()
            self._profile_ready = False
            self._profile_box = ctk.CTkFrame(self.scroll, fg_color="transparent")
            self._profile_box.pack(fill="x")
            self._bookings_box = ctk.CTkFrame(self.scroll, fg_color="transparent")
            self._bookings_box.pack(fill="x")
            ctk.CTkLabel(self.scroll, text="Войдите, чтобы открыть профиль",
                         font=ctk.CTkFont(size=13), text_color=TEXT_MUTED).pack(pady=40)
            ctk.CTkButton(self.scroll, text="Войти", font=ctk.CTkFont(size=13, weight="bold"),
                          fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color="#fff",
                          height=44, corner_radius=12,
                          command=lambda: self.app.show_page("login")).pack(padx=24)
            return

        user = db.get_user_by_id(self.app.current_user["id"]) or self.app.current_user
        self.app.current_user = user

        if not self._profile_ready:
            self._clear_box(self._profile_box)
            self._build_profile_form(self._profile_box, user)
            self._profile_ready = True
        else:
            self._fill_profile_fields(user)

        self._clear_box(self._bookings_box)
        self._build_bookings(self._bookings_box)

    def _fill_profile_fields(self, user):
        if not hasattr(self, "_profile_fields"):
            return
        f = self._profile_fields
        for key in ("name", "email", "phone", "birth_date"):
            if key in f:
                e = f[key]
                e.delete(0, "end")
                e.insert(0, user.get(key, "") or "")
        if "password" in f:
            f["password"].delete(0, "end")

    def _build_profile_form(self, parent, user):
        card = ctk.CTkFrame(parent, fg_color=FG, corner_radius=16,
                            border_width=1, border_color=BORDER)
        card.pack(fill="x", padx=24, pady=(14, 10))

        ctk.CTkLabel(card, text="Личные данные",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=TEXT).pack(anchor="w", padx=20, pady=(16, 10))

        fields = {}
        for label, key, placeholder, show in [
            ("Имя", "name", "Ваше имя", False),
            ("Email", "email", "example@mail.ru", False),
            ("Телефон", "phone", "+7 (999) 123-45-67", False),
            ("Дата рождения", "birth_date", "ДД.ММ.ГГГГ", False),
            ("Новый пароль", "password", "Оставьте пустым, если не меняете", True),
        ]:
            ctk.CTkLabel(card, text=label, font=ctk.CTkFont(size=11, weight="bold"),
                         text_color=TEXT_MUTED).pack(anchor="w", padx=20, pady=(8, 4))
            e = ctk.CTkEntry(card, font=ctk.CTkFont(size=13), height=40, corner_radius=10,
                             fg_color=FG_ALT, text_color=TEXT, border_width=0,
                             show="*" if show else "", placeholder_text=placeholder)
            e.pack(fill="x", padx=20, pady=(0, 4))
            if key != "password":
                e.insert(0, user.get(key, "") or "")
            fields[key] = e

        self._profile_fields = fields

        ctk.CTkButton(card, text="💾  Сохранить профиль",
                      font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color=SUCCESS, hover_color="#059669", text_color="#fff",
                      height=44, corner_radius=12,
                      command=self._save_profile).pack(fill="x", padx=20, pady=(12, 18))

    def _save_profile(self):
        user = self.app.current_user
        if not user:
            return
        f = self._profile_fields
        name = f["name"].get().strip()
        email = f["email"].get().strip()
        phone = f["phone"].get().strip()
        birth = f["birth_date"].get().strip()
        password = f["password"].get()

        if not name or not email or not phone or not birth:
            messagebox.showwarning("Ошибка", "Заполните все поля, кроме пароля")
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
        if password and len(password) < 4:
            messagebox.showwarning("Ошибка", "Пароль минимум 4 символа")
            return

        pwd = password if password else None
        ok, updated = db.update_user_profile(user["id"], name, email, phone, birth, password=pwd)
        if not ok:
            messagebox.showerror("Ошибка", "Email уже занят другим пользователем")
            return

        self.app.current_user = updated
        if hasattr(self.app.home, "update_auth_ui"):
            self.app.home.update_auth_ui()
        messagebox.showinfo("Успех", "Профиль обновлён")
        f["password"].delete(0, "end")
        self._fill_profile_fields(updated)
        self._clear_box(self._bookings_box)
        self._build_bookings(self._bookings_box)

    def _build_bookings(self, parent):
        ctk.CTkLabel(parent, text="📋  Мои бронирования",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w", padx=24, pady=(12, 8))

        bookings = db.get_user_bookings(self.app.current_user["id"])
        services = db.get_extra_services(active_only=False)
        svc_by_key = {s["key"]: s for s in services}

        if not bookings:
            ctk.CTkLabel(parent, text="Нет бронирований",
                         font=ctk.CTkFont(size=12), text_color=TEXT_MUTED).pack(pady=20)
            return

        for b in bookings:
            card = ctk.CTkFrame(parent, fg_color=FG, corner_radius=14,
                                border_width=1, border_color=BORDER)
            card.pack(pady=6, padx=24, fill="x")

            tv = TARIFFS.get(b.get("tariff", "ordinary"), TARIFFS["ordinary"])
            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=16, pady=(12, 6))
            ctk.CTkLabel(top, text=f"{tv['icon']}  #{b['id']}  •  {tv['name']}",
                         font=ctk.CTkFont(size=13, weight="bold"),
                         text_color=ACCENT).pack(side="left")
            ctk.CTkLabel(top, text=f"{b['total_price']} ₽",
                         font=ctk.CTkFont(size=13, weight="bold"),
                         text_color=SUCCESS).pack(side="right")

            fields = [
                ("📍  Филиал", b["branch_name"]),
                ("📅  Дата", b["date"]),
                ("🕒  Время", b["time"]),
                ("⏱️  Длительность", b["duration"]),
            ]
            if b["people_count"] > 1:
                fields.append(("👥  Участников", str(b["people_count"])))
            if b["adults_count"] > 0:
                fields.append(("👨‍👩‍👧  Взрослых", str(b["adults_count"])))

            try:
                extras_keys = json.loads(b.get("extras", "[]") or "[]")
            except (json.JSONDecodeError, TypeError):
                extras_keys = []
            if extras_keys:
                names = []
                for k in extras_keys:
                    s = svc_by_key.get(k)
                    names.append(f"{s['icon']} {s['name']}" if s else k)
                if names:
                    fields.append(("➕  Услуги", ", ".join(names)))

            for lbl, val in fields:
                row = ctk.CTkFrame(card, fg_color="transparent")
                row.pack(fill="x", padx=16, pady=1)
                ctk.CTkLabel(row, text=lbl, font=ctk.CTkFont(size=10, weight="bold"),
                             text_color=TEXT_MUTED, width=130, anchor="w").pack(side="left")
                ctk.CTkLabel(row, text=val, font=ctk.CTkFont(size=10),
                             text_color=TEXT, anchor="w").pack(side="left", fill="x", expand=True)

            ctk.CTkButton(card, text="✖  Отменить",
                          font=ctk.CTkFont(size=10, weight="bold"),
                          fg_color=DANGER, hover_color="#dc2626",
                          text_color="#fff", height=30, corner_radius=8, width=100,
                          command=lambda bid=b["id"]: self._cancel(bid)).pack(
                anchor="e", padx=16, pady=(6, 10))

    def _cancel(self, bid):
        if messagebox.askyesno("Отмена", "Отменить бронирование?"):
            if db.cancel_booking(bid, self.app.current_user["id"]):
                self._clear_box(self._bookings_box)
                self._build_bookings(self._bookings_box)
            else:
                messagebox.showerror("Ошибка", "Не удалось отменить")
