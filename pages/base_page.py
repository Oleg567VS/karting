"""Базовый класс для всех страниц."""

import customtkinter as ctk
import tkinter as tk

# ── Цвета в формате (светлая, тёмная) тема ─────────────
# Нейтральная современная палитра без "фиолетовых" акцентов.
FG = ("#ffffff", "#0b1220")
FG_ALT = ("#f5f7fb", "#111a2e")
BORDER = ("#d7dde8", "#22304a")
TEXT = ("#0f172a", "#ffffff")
TEXT_MUTED = ("#475569", "#9aa7bd")
ACCENT = "#f59e0b"
ACCENT_HOVER = "#d97706"
SUCCESS = "#16a34a"
DANGER = "#ef4444"


def fsz(app, size):
    """Адаптивный размер шрифта с учётом полноэкранного режима."""
    scale = getattr(app, "font_scale", 1.0)
    return max(8, round(size * scale))


class BasePage(ctk.CTkFrame):
    """Родительский класс — шапка + скроллируемый контент."""

    def __init__(self, parent, app, title_text=""):
        super().__init__(parent, fg_color="transparent")
        self.app = app

        fs = self.app.font_scale

        # ── Шапка ────────────────────────────────────────
        header_h = round(52 * fs)
        self.header = ctk.CTkFrame(self, fg_color=ACCENT, corner_radius=0, height=header_h)
        self.header.pack(fill="x", side="top")
        self.header.pack_propagate(False)

        # Кнопка назад
        self.back_btn = ctk.CTkButton(
            self.header, text="← Назад",
            font=ctk.CTkFont(size=fsz(app, 13), weight="bold"),
            fg_color="#b45309", hover_color=ACCENT_HOVER,
            text_color="#fff", width=round(100 * fs), height=round(34 * fs), corner_radius=round(10 * fs),
            command=self.go_back,
        )
        self.back_btn.pack(side="left", padx=(round(14 * fs), 0), pady=round(8 * fs))

        # Заголовок по центру
        if title_text:
            ctk.CTkLabel(
                self.header, text=title_text,
                font=ctk.CTkFont(size=fsz(app, 17), weight="bold"),
                text_color="#fff",
            ).place(relx=0.5, rely=0.5, anchor="center")

        # Кнопка смены темы
        self.theme_btn = ctk.CTkButton(
            self.header, text=self._theme_icon(),
            font=ctk.CTkFont(size=fsz(app, 18)),
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            text_color="#fff7ed", width=round(40 * fs), height=round(34 * fs), corner_radius=round(10 * fs),
            border_width=0, border_color=ACCENT,
            command=self._toggle_theme,
        )
        self.theme_btn.pack(side="right", padx=(round(14 * fs), 0), pady=round(8 * fs))

        # ── Скроллируемый контент ───────────────────────
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True)

    def _theme_icon(self):
        return "☀️" if self.app.theme_mode == "dark" else "🌙"

    def _toggle_theme(self):
        new = "light" if self.app.theme_mode == "dark" else "dark"
        self.app.set_theme(new)

    def go_back(self):
        self.app.show_page("home")

    def refresh(self):
        pass

    def clear(self):
        for w in self.scroll.winfo_children():
            w.destroy()
