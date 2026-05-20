"""Страница филиалов — CustomTkinter."""

import customtkinter as ctk
from pages.base_page import BasePage, FG, FG_ALT, BORDER, TEXT, TEXT_MUTED, ACCENT, ACCENT_HOVER, SUCCESS


def _padx(app):
    base = 40 if getattr(app, "fullscreen", False) else 24
    return int(base * getattr(app, "font_scale", 1.0))


class BranchesPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "📍  Филиалы")
        for b in app.get_branches():
            self._make_card(b)

    def _make_card(self, branch):
        fs = getattr(self.app, "font_scale", 1.0)
        px = _padx(self.app)

        card = ctk.CTkFrame(self.scroll, fg_color=FG, corner_radius=int(16 * fs),
                            border_width=1, border_color=BORDER)
        card.pack(pady=int(8 * fs), padx=px, fill="x")

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=int(18 * fs), pady=(int(14 * fs), int(8 * fs)))

        ctk.CTkLabel(top, text=branch["name"],
                     font=ctk.CTkFont(size=int(16 * fs), weight="bold"),
                     text_color=ACCENT).pack(side="left")

        ctk.CTkLabel(top, text=branch["track"].split(",")[0],
                     font=ctk.CTkFont(size=int(9 * fs), weight="bold"),
                     text_color=("#b45309" if ctk.get_appearance_mode() == "Light" else "#fdba74"),
                     fg_color=FG_ALT, corner_radius=int(8 * fs)).pack(side="right", padx=int(6 * fs), pady=int(2 * fs))

        for icon, value in [
            ("📍", branch["address"]),
            ("🕒", branch["hours"]),
            ("📞", branch["phone"]),
        ]:
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=int(18 * fs), pady=int(1 * fs))
            ctk.CTkLabel(row, text=f"{icon}  {value}", font=ctk.CTkFont(size=int(11 * fs)),
                         text_color=TEXT_MUTED, anchor="w").pack(fill="x")

        ctk.CTkLabel(card,
                     text=f"💰  от {branch['price_ordinary']} ₽/10мин  •  детский {branch['price_children']} ₽",
                     font=ctk.CTkFont(size=int(10 * fs), weight="bold"),
                     text_color=SUCCESS).pack(anchor="w", padx=int(18 * fs), pady=(int(6 * fs), int(10 * fs)))

        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.pack(fill="x", padx=int(18 * fs), pady=(0, int(14 * fs)))

        ctk.CTkButton(btns, text="Подробнее",
                      font=ctk.CTkFont(size=int(11 * fs), weight="bold"),
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      text_color="#fff", height=int(36 * fs), corner_radius=int(10 * fs),
                      command=lambda b=branch: self.app.show_branch_detail(b)).pack(side="left", fill="x", expand=True, padx=(0, int(4 * fs)))

        ctk.CTkButton(btns, text="Забронировать",
                      font=ctk.CTkFont(size=int(11 * fs), weight="bold"),
                      fg_color=SUCCESS, hover_color="#059669",
                      text_color="#fff", height=int(36 * fs), corner_radius=int(10 * fs),
                      command=lambda b=branch: self.app.go_booking(b)).pack(side="left", fill="x", expand=True, padx=(int(4 * fs), 0))
