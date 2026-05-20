"""Главная страница — CustomTkinter."""

import customtkinter as ctk
from pages.base_page import BasePage, FG, FG_ALT, BORDER, TEXT, TEXT_MUTED, ACCENT, ACCENT_HOVER, SUCCESS, DANGER


def _padx(app):
    """Адаптивный горизонтальный отступ."""
    base = 40 if getattr(app, "fullscreen", False) else 28
    return int(base * getattr(app, "font_scale", 1.0))


class HomePage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "")
        self.back_btn.pack_forget()
        self._build()

    def _build(self):
        sf = self.scroll
        px = _padx(self.app)
        fs = getattr(self.app, "font_scale", 1.0)

        # ── Hero ─────────────────────────────────────────
        hero = ctk.CTkFrame(sf, fg_color=ACCENT, corner_radius=int(18 * fs))
        hero.pack(fill="x", padx=px, pady=(int(24 * fs), int(16 * fs)))

        ctk.CTkLabel(hero, text="🏎️  KARTING PRO",
                     font=ctk.CTkFont(size=int(32 * fs), weight="bold"),
                     text_color="#fff").pack(pady=(int(24 * fs), int(6 * fs)), padx=20)
        ctk.CTkLabel(hero, text="Выбери трассу — почувствуй скорость!",
                     font=ctk.CTkFont(size=int(14 * fs)),
                     text_color="#e0e0ff").pack(pady=(0, int(24 * fs)), padx=20)

        # ── Навигация ───────────────────────────────────
        ctk.CTkLabel(sf, text="Навигация",
                     font=ctk.CTkFont(size=int(14 * fs), weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w", padx=px, pady=(int(8 * fs), int(8 * fs)))

        nav_items = [
            ("📍  Филиалы", "branches"),
            ("ℹ️  О нас", "about"),
            ("📅  Бронирование", "booking"),
            ("📋  Мои бронирования", "my_bookings"),
        ]
        for text, pg in nav_items:
            ctk.CTkButton(
                sf, text=text,
                font=ctk.CTkFont(size=int(14 * fs), weight="bold"),
                fg_color=FG, hover_color=ACCENT,
                text_color=TEXT,
                height=int(50 * fs), corner_radius=int(14 * fs),
                border_width=1, border_color=BORDER,
                command=lambda p=pg: self.app.show_page(p),
            ).pack(fill="x", pady=int(4 * fs), padx=px)

        # ── Авторизация ─────────────────────────────────
        auth_card = ctk.CTkFrame(sf, fg_color=FG, corner_radius=int(16 * fs),
                                 border_width=1, border_color=BORDER)
        auth_card.pack(fill="x", padx=px, pady=(int(20 * fs), int(20 * fs)))

        ctk.CTkLabel(auth_card, text="Авторизация",
                     font=ctk.CTkFont(size=int(14 * fs), weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w", padx=20, pady=(int(16 * fs), int(10 * fs)))

        self.login_btn = ctk.CTkButton(
            auth_card, text="Войти",
            font=ctk.CTkFont(size=int(13 * fs), weight="bold"),
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            text_color="#fff", height=int(44 * fs), corner_radius=int(12 * fs),
            command=lambda: self.app.show_page("login"),
        )
        self.register_btn = ctk.CTkButton(
            auth_card, text="Регистрация",
            font=ctk.CTkFont(size=int(13 * fs), weight="bold"),
            fg_color=FG_ALT, hover_color=ACCENT,
            text_color=TEXT,
            height=int(44 * fs), corner_radius=int(12 * fs),
            command=lambda: self.app.show_page("register"),
        )
        self.user_label = ctk.CTkLabel(
            auth_card, text="",
            font=ctk.CTkFont(size=int(15 * fs), weight="bold"),
            text_color=SUCCESS,
        )
        self.logout_btn = ctk.CTkButton(
            auth_card, text="Выйти",
            font=ctk.CTkFont(size=int(12 * fs), weight="bold"),
            fg_color=DANGER, hover_color="#dc2626",
            text_color="#fff", height=int(40 * fs), corner_radius=int(10 * fs),
            command=self._logout,
        )

        self.admin_btn = ctk.CTkButton(
            auth_card, text="🛠️  Админ-панель",
            font=ctk.CTkFont(size=int(12 * fs), weight="bold"),
            fg_color=FG_ALT, hover_color=ACCENT,
            text_color=TEXT, height=int(40 * fs), corner_radius=int(10 * fs),
            command=lambda: self.app.show_page("admin"),
        )
        self.update_auth_ui()

    def update_auth_ui(self):
        user = self.app.current_user
        if user:
            self.login_btn.pack_forget()
            self.register_btn.pack_forget()
            self.user_label.configure(text=f"👋  Привет, {user['name']}!")
            self.user_label.pack(anchor="w", padx=20, pady=(int(8 * getattr(self.app, "font_scale", 1.0)), int(4 * getattr(self.app, "font_scale", 1.0))))
            if user.get("is_admin"):
                self.admin_btn.pack(fill="x", padx=20, pady=(0, int(6 * getattr(self.app, "font_scale", 1.0))))
            else:
                self.admin_btn.pack_forget()
            self.logout_btn.pack(fill="x", padx=20, pady=(int(4 * getattr(self.app, "font_scale", 1.0)), int(16 * getattr(self.app, "font_scale", 1.0))))
        else:
            self.user_label.pack_forget()
            self.logout_btn.pack_forget()
            self.admin_btn.pack_forget()
            self.login_btn.pack(fill="x", padx=20, pady=int(4 * getattr(self.app, "font_scale", 1.0)))
            self.register_btn.pack(fill="x", padx=20, pady=(int(4 * getattr(self.app, "font_scale", 1.0)), int(16 * getattr(self.app, "font_scale", 1.0))))

    def _logout(self):
        self.app.current_user = None
        self.update_auth_ui()
        self.app.show_page("home")
