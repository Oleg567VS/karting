"""Страница «Мои бронирования» — CustomTkinter."""

import customtkinter as ctk
from tkinter import messagebox
import json
from config import TARIFFS
from pages.base_page import BasePage, FG, FG_ALT, BORDER, TEXT, TEXT_MUTED, ACCENT, SUCCESS, DANGER
import database as db


class MyBookingsPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "📋  Мои бронирования")

    def refresh(self):
        self.clear()
        cx = self.scroll

        if not self.app.current_user:
            ctk.CTkLabel(cx, text="Войдите в систему", font=ctk.CTkFont(size=13),
                         text_color=TEXT_MUTED).pack(pady=60)
            return

        bookings = db.get_user_bookings(self.app.current_user["id"])
        services = db.get_extra_services(active_only=False)
        svc_by_key = {s["key"]: s for s in services}
        if not bookings:
            ctk.CTkLabel(cx, text="📋  Нет бронирований", font=ctk.CTkFont(size=14),
                         text_color=TEXT_MUTED).pack(pady=60)
            return

        for b in bookings:
            card = ctk.CTkFrame(cx, fg_color=FG, corner_radius=14,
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

            extras_raw = b.get("extras", "[]") or "[]"
            try:
                extras_keys = json.loads(extras_raw)
            except Exception:
                extras_keys = []
            if extras_keys:
                names = []
                for k in extras_keys:
                    s = svc_by_key.get(k)
                    if s:
                        names.append(f"{s['icon']} {s['name']}")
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
                self.refresh()
            else:
                messagebox.showerror("Ошибка", "Не удалось отменить")
