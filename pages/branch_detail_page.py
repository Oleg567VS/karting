"""Страница детальной информации о филиале — CustomTkinter."""

import customtkinter as ctk
import webbrowser
from pages.base_page import BasePage, FG, FG_ALT, BORDER, TEXT, TEXT_MUTED, ACCENT, ACCENT_HOVER, SUCCESS


class BranchDetailPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.branch = None

    def set_branch(self, branch):
        self.branch = branch
        self.clear()
        self._build()

    def _build(self):
        if not self.branch:
            return
        b = self.branch
        cx = self.scroll

        card = ctk.CTkFrame(cx, fg_color=FG, corner_radius=16,
                            border_width=1, border_color=BORDER)
        card.pack(fill="x", padx=24, pady=14)

        ctk.CTkLabel(card, text=f"🏎️  {b['name']}",
                     font=ctk.CTkFont(size=20, weight="bold"),
                     text_color=ACCENT).pack(anchor="w", padx=20, pady=(16, 8))
        ctk.CTkFrame(card, fg_color=BORDER, height=1).pack(fill="x", padx=20, pady=8)

        for icon, value in [
            ("📍  Адрес", b["address"]),
            ("📞  Телефон", b["phone"]),
            ("🏁  Трасса", b["track"]),
            ("💨  Скорость", b["speed"]),
            ("🕒  Часы работы", b["hours"]),
        ]:
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=3)
            ctk.CTkLabel(row, text=icon, font=ctk.CTkFont(size=11, weight="bold"),
                         text_color=TEXT_MUTED, width=130, anchor="w").pack(side="left")
            ctk.CTkLabel(row, text=value, font=ctk.CTkFont(size=11),
                         text_color=TEXT, anchor="w").pack(side="left", fill="x", expand=True)

        pc = ctk.CTkFrame(cx, fg_color=FG, corner_radius=16,
                          border_width=1, border_color=BORDER)
        pc.pack(fill="x", padx=24, pady=8)

        ctk.CTkLabel(pc, text="💰  Тарифы", font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=TEXT).pack(anchor="w", padx=20, pady=(14, 6))
        ctk.CTkFrame(pc, fg_color=BORDER, height=1).pack(fill="x", padx=20, pady=6)

        for name, price, unit in [
            ("🏎️  Обычный", b["price_ordinary"], "₽ / 10 мин"),
            ("🧒  Детский", b["price_children"], "₽ / 10 мин"),
            ("👥  Командный", b["price_team"], "₽ / 10 мин / чел"),
        ]:
            row = ctk.CTkFrame(pc, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=2)
            ctk.CTkLabel(row, text=name, font=ctk.CTkFont(size=11),
                         text_color=TEXT_MUTED).pack(side="left")
            ctk.CTkLabel(row, text=f"{price} {unit}", font=ctk.CTkFont(size=11, weight="bold"),
                         text_color=SUCCESS).pack(side="right")

        if b.get("price_adult_accompany"):
            row = ctk.CTkFrame(pc, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=2)
            ctk.CTkLabel(row, text="👨‍👩‍👧  Сопровождающий", font=ctk.CTkFont(size=11),
                         text_color=TEXT_MUTED).pack(side="left")
            ctk.CTkLabel(row, text=f"{b['price_adult_accompany']} ₽ / 10 мин",
                         font=ctk.CTkFont(size=11, weight="bold"),
                         text_color=SUCCESS).pack(side="right")

        ctk.CTkButton(cx, text="🗺️  Открыть на карте",
                      font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      text_color="#fff", height=46, corner_radius=12,
                      command=lambda b=b: webbrowser.open(b["map_url"])).pack(fill="x", padx=24, pady=10)

        ctk.CTkButton(cx, text="📅  Забронировать здесь",
                      font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color=SUCCESS, hover_color="#059669",
                      text_color="#fff", height=46, corner_radius=12,
                      command=self._go_booking).pack(fill="x", padx=24, pady=(0, 20))

    def _go_booking(self):
        if self.branch:
            self.app.selected_branch = self.branch
            self.app.show_page("booking")
