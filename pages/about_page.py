"""Страница «О нас» — CustomTkinter."""

import customtkinter as ctk
from pages.base_page import BasePage, FG, FG_ALT, BORDER, TEXT, TEXT_MUTED, ACCENT, ACCENT_HOVER


class AboutPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "ℹ️  О нас")
        cx = self.scroll

        hero = ctk.CTkFrame(cx, fg_color=FG, corner_radius=16,
                            border_width=1, border_color=BORDER)
        hero.pack(padx=24, pady=14, fill="x")

        ctk.CTkLabel(hero, text="🏎️  КартингПро",
                     font=ctk.CTkFont(size=22, weight="bold"),
                     text_color=ACCENT).pack(anchor="w", padx=20, pady=(16, 6))
        ctk.CTkFrame(hero, fg_color=BORDER, height=1).pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(hero, text="Сеть картинг-клубов №1 в России.\nРаботаем с 2015 года.",
                     font=ctk.CTkFont(size=13), text_color=TEXT_MUTED).pack(anchor="w", padx=20, pady=(0, 16))

        stats = ctk.CTkFrame(cx, fg_color="transparent")
        stats.pack(padx=24, pady=10, fill="x")
        for icon_val, label_text in [
            ("🏁\n4", "Филиала"),
            ("🏆\n50 000+", "Клиентов"),
            ("🔧\nПрофи", "Оборудование"),
            ("🛡️\n100%", "Безопасность"),
        ]:
            cell = ctk.CTkFrame(stats, fg_color=FG, corner_radius=12,
                                border_width=1, border_color=BORDER)
            cell.pack(side="left", fill="x", expand=True, padx=4)
            lines = icon_val.split("\n")
            ctk.CTkLabel(cell, text=lines[0], font=ctk.CTkFont(size=18),
                         text_color=ACCENT).pack(pady=(12, 2))
            ctk.CTkLabel(cell, text=lines[1], font=ctk.CTkFont(size=13, weight="bold"),
                         text_color=TEXT).pack()
            ctk.CTkLabel(cell, text=label_text, font=ctk.CTkFont(size=9),
                         text_color=TEXT_MUTED).pack(pady=(2, 12))

        info = ctk.CTkFrame(cx, fg_color=FG, corner_radius=16,
                            border_width=1, border_color=BORDER)
        info.pack(padx=24, pady=8, fill="x")
        ctk.CTkLabel(info, text="Почему выбирают нас?",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=TEXT).pack(anchor="w", padx=20, pady=(14, 6))
        ctk.CTkFrame(info, fg_color=BORDER, height=1).pack(fill="x", padx=20, pady=6)

        for title, desc in [
            ("🏎️  Современные карты", "Sodi и Birel"),
            ("🏁  Разнообразные трассы", "900 — 1500 м"),
            ("👨‍🏫  Инструкторы", "Для каждого уровня"),
            ("🏆  Турниры", "Регулярные соревнования"),
        ]:
            ctk.CTkLabel(info, text=title, font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=TEXT).pack(anchor="w", padx=20, pady=(4, 0))
            ctk.CTkLabel(info, text=desc, font=ctk.CTkFont(size=10),
                         text_color=TEXT_MUTED).pack(anchor="w", padx=20, pady=(0, 8))

        cc = ctk.CTkFrame(cx, fg_color=FG, corner_radius=16,
                          border_width=1, border_color=BORDER)
        cc.pack(padx=24, pady=8, fill="x")
        ctk.CTkLabel(cc, text="📞  Контакты",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=TEXT).pack(anchor="w", padx=20, pady=(14, 6))
        ctk.CTkFrame(cc, fg_color=BORDER, height=1).pack(fill="x", padx=20, pady=6)
        for c in ["+7 (495) 000-00-00", "info@kartingpro.ru", "Ежедневно 09:00 — 23:00"]:
            ctk.CTkLabel(cc, text=c, font=ctk.CTkFont(size=11),
                         text_color=TEXT_MUTED).pack(anchor="w", padx=20, pady=3)
        ctk.CTkFrame(cc, fg_color="transparent").pack(pady=10)
