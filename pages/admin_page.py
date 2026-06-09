"""Админ-панель — управление филиалами, ценами и просмотр бронирований."""

import calendar
import json
import datetime

import customtkinter as ctk
from tkinter import messagebox

from config import TARIFFS
from pages.base_page import BasePage, FG, FG_ALT, BORDER, TEXT, TEXT_MUTED, ACCENT, ACCENT_HOVER, SUCCESS, DANGER
from utils import _MONTHS_RU, _DAYS_RU
import database as db


class AdminPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "🛠️  Админ-панель")
        self._built = False
        now = datetime.datetime.now()
        self._cal_year = now.year
        self._cal_month = now.month
        self._selected_date = now.strftime("%d.%m.%Y")
        self._cal_buttons = []
        self._booking_counts = {}

    def refresh(self):
        user = self.app.current_user
        if not user or not user.get("is_admin"):
            self.clear()
            ctk.CTkLabel(self.scroll, text="Доступ только для администратора",
                         font=ctk.CTkFont(size=13, weight="bold"),
                         text_color=TEXT_MUTED).pack(pady=60)
            ctk.CTkButton(self.scroll, text="Войти",
                          font=ctk.CTkFont(size=13, weight="bold"),
                          fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color="#fff",
                          height=44, corner_radius=12,
                          command=lambda: self.app.show_page("login")).pack(padx=24)
            self._built = False
            return

        if not self._built:
            self.clear()
            self._build()
            self._built = True
        else:
            self._reload_data()

    def _reload_data(self):
        self._branches = db.get_all_branches()
        self.branch_names = [b["name"] for b in self._branches]
        if hasattr(self, "branch_var") and self.branch_names:
            if self.branch_var.get() not in self.branch_names:
                self.branch_var.set(self.branch_names[0])
        self._services = db.get_extra_services(active_only=False)
        self._booking_counts = db.get_booking_counts_for_month(self._cal_year, self._cal_month)
        self._render_calendar()
        self._show_bookings_for_date(self._selected_date)
        if hasattr(self, "price_ordinary_var"):
            self._load_branch()

    def _build(self):
        cx = self.scroll

        self._build_bookings_calendar(cx)

        branches = db.get_all_branches()
        if not branches:
            ctk.CTkLabel(cx, text="Нет филиалов", font=ctk.CTkFont(size=13),
                         text_color=TEXT_MUTED).pack(pady=60)
            return

        card = ctk.CTkFrame(cx, fg_color=FG, corner_radius=16,
                            border_width=1, border_color=BORDER)
        card.pack(fill="x", padx=24, pady=14)

        ctk.CTkLabel(card, text="📍  Филиал", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w", padx=20, pady=(16, 6))
        self._branches = branches
        self.branch_names = [b["name"] for b in branches]
        self.branch_var = ctk.StringVar(value=self.branch_names[0])
        ctk.CTkOptionMenu(card, variable=self.branch_var, values=self.branch_names,
                          font=ctk.CTkFont(size=13), height=42, corner_radius=10,
                          fg_color=FG_ALT, button_color=ACCENT, button_hover_color=ACCENT_HOVER,
                          text_color=TEXT, dropdown_fg_color=FG,
                          command=lambda *_: self._load_branch()).pack(fill="x", padx=20, pady=(0, 14))

        ctk.CTkLabel(card, text="💰  Цены (за 10 минут)", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w", padx=20, pady=(0, 6))

        grid = ctk.CTkFrame(card, fg_color="transparent")
        grid.pack(fill="x", padx=20, pady=(0, 12))
        grid.grid_columnconfigure(1, weight=1)

        def row(r, label, var_name):
            ctk.CTkLabel(grid, text=label, font=ctk.CTkFont(size=11, weight="bold"),
                         text_color=TEXT_MUTED).grid(row=r, column=0, sticky="w", pady=6, padx=(0, 10))
            v = ctk.StringVar(value="0")
            ctk.CTkEntry(grid, textvariable=v, font=ctk.CTkFont(size=13),
                         height=38, corner_radius=10, fg_color=FG_ALT,
                         text_color=TEXT, border_width=0).grid(row=r, column=1, sticky="ew", pady=6)
            setattr(self, var_name, v)

        row(0, "🏎️  Обычный", "price_ordinary_var")
        row(1, "🧒  Детский", "price_children_var")
        row(2, "👥  Командный", "price_team_var")
        row(3, "👨‍👩‍👧  Сопровождающий", "price_adult_var")

        self.status = ctk.CTkLabel(card, text="", font=ctk.CTkFont(size=11, weight="bold"),
                                   text_color=SUCCESS)
        self.status.pack(anchor="w", padx=20, pady=(0, 6))

        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(fill="x", padx=20, pady=(0, 16))
        ctk.CTkButton(btn_row, text="💾  Сохранить",
                      font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color=SUCCESS, hover_color="#059669", text_color="#fff",
                      height=44, corner_radius=12,
                      command=self._save).pack(side="left", fill="x", expand=True, padx=(0, 6))
        ctk.CTkButton(btn_row, text="↩  Назад",
                      font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color=DANGER, hover_color="#dc2626", text_color="#fff",
                      height=44, corner_radius=12,
                      command=lambda: self.app.show_page("home")).pack(side="left", fill="x", expand=True, padx=(6, 0))

        self._load_branch()

        svc_card = ctk.CTkFrame(cx, fg_color=FG, corner_radius=16,
                                border_width=1, border_color=BORDER)
        svc_card.pack(fill="x", padx=24, pady=(0, 14))

        ctk.CTkLabel(svc_card, text="➕  Доп. услуги", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w", padx=20, pady=(16, 6))

        self._services = db.get_extra_services(active_only=False)
        self._svc_vars = {}
        self._svc_active_vars = {}

        grid2 = ctk.CTkFrame(svc_card, fg_color="transparent")
        grid2.pack(fill="x", padx=20, pady=(0, 12))
        grid2.grid_columnconfigure(1, weight=1)
        grid2.grid_columnconfigure(2, weight=0)

        if not self._services:
            ctk.CTkLabel(grid2, text="Нет услуг в базе", font=ctk.CTkFont(size=11),
                         text_color=TEXT_MUTED).grid(row=0, column=0, sticky="w")
        else:
            for i, s in enumerate(self._services):
                title = f"{s.get('icon','')} {s.get('name', s['key'])}"
                ctk.CTkLabel(grid2, text=title, font=ctk.CTkFont(size=11, weight="bold"),
                             text_color=TEXT).grid(row=i, column=0, sticky="w", pady=6, padx=(0, 10))

                pv = ctk.StringVar(value=str(int(s.get("price", 0))))
                self._svc_vars[s["key"]] = pv
                ctk.CTkEntry(grid2, textvariable=pv, font=ctk.CTkFont(size=13),
                             height=38, corner_radius=10, fg_color=FG_ALT,
                             text_color=TEXT, border_width=0).grid(row=i, column=1, sticky="ew", pady=6)

                av = ctk.IntVar(value=int(s.get("is_active", 1)))
                self._svc_active_vars[s["key"]] = av
                ctk.CTkCheckBox(
                    grid2, text="активна", variable=av, onvalue=1, offvalue=0,
                    text_color=TEXT_MUTED, fg_color=ACCENT, hover_color=ACCENT_HOVER,
                    border_color=BORDER,
                ).grid(row=i, column=2, sticky="e", padx=(10, 0), pady=6)

        ctk.CTkButton(svc_card, text="💾  Сохранить услуги",
                      font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color=SUCCESS, hover_color="#059669", text_color="#fff",
                      height=44, corner_radius=12,
                      command=self._save_services).pack(fill="x", padx=20, pady=(0, 16))

    def _build_bookings_calendar(self, parent):
        cal_card = ctk.CTkFrame(parent, fg_color=FG, corner_radius=16,
                                border_width=1, border_color=BORDER)
        cal_card.pack(fill="x", padx=24, pady=(14, 14))

        ctk.CTkLabel(cal_card, text="📅  Бронирования пользователей",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=TEXT).pack(anchor="w", padx=20, pady=(16, 8))

        nav = ctk.CTkFrame(cal_card, fg_color=ACCENT, corner_radius=10)
        nav.pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkButton(nav, text="◀", width=36, height=32, corner_radius=8,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color="#fff",
                      command=self._cal_prev).pack(side="left", padx=4, pady=4)

        self._cal_month_label = ctk.CTkLabel(
            nav, text="", font=ctk.CTkFont(size=13, weight="bold"), text_color="#fff")
        self._cal_month_label.pack(side="left", expand=True)

        ctk.CTkButton(nav, text="▶", width=36, height=32, corner_radius=8,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color="#fff",
                      command=self._cal_next).pack(side="right", padx=4, pady=4)

        dow = ctk.CTkFrame(cal_card, fg_color=FG_ALT, corner_radius=8)
        dow.pack(fill="x", padx=16, pady=(4, 0))
        for d in _DAYS_RU:
            ctk.CTkLabel(dow, text=d, font=ctk.CTkFont(size=10, weight="bold"),
                         text_color=TEXT_MUTED, width=42).pack(side="left", padx=2, pady=4)

        self._cal_grid = ctk.CTkFrame(cal_card, fg_color="transparent")
        self._cal_grid.pack(fill="x", padx=12, pady=8)

        self._cal_buttons = []
        for row in range(6):
            for col in range(7):
                b = ctk.CTkButton(
                    self._cal_grid, text="", width=42, height=38, corner_radius=8,
                    fg_color=FG_ALT, hover_color=ACCENT_HOVER, text_color=TEXT,
                    font=ctk.CTkFont(size=11),
                )
                b.grid(row=row, column=col, padx=2, pady=2)
                self._cal_buttons.append(b)

        self._selected_label = ctk.CTkLabel(
            cal_card, text="", font=ctk.CTkFont(size=12, weight="bold"), text_color=ACCENT)
        self._selected_label.pack(anchor="w", padx=20, pady=(4, 6))

        self._bookings_list = ctk.CTkFrame(cal_card, fg_color="transparent")
        self._bookings_list.pack(fill="x", padx=12, pady=(0, 16))

        self._render_calendar()
        self._show_bookings_for_date(self._selected_date)

    def _date_key(self, day):
        return f"{day:02d}.{self._cal_month:02d}.{self._cal_year}"

    def _cal_prev(self):
        self._cal_month -= 1
        if self._cal_month < 1:
            self._cal_month = 12
            self._cal_year -= 1
        self._render_calendar()

    def _cal_next(self):
        self._cal_month += 1
        if self._cal_month > 12:
            self._cal_month = 1
            self._cal_year += 1
        self._render_calendar()

    def _render_calendar(self):
        self._booking_counts = db.get_booking_counts_for_month(self._cal_year, self._cal_month)
        self._cal_month_label.configure(text=f"{_MONTHS_RU[self._cal_month - 1]} {self._cal_year}")

        cal = calendar.monthcalendar(self._cal_year, self._cal_month)
        today = datetime.date.today()
        has_booking_bg = ("#fef3c7", "#3d2e14")
        selected_border = ACCENT

        for i, b in enumerate(self._cal_buttons):
            row, col = i // 7, i % 7
            if row < len(cal) and cal[row][col] != 0:
                day = cal[row][col]
                dk = self._date_key(day)
                cnt = self._booking_counts.get(dk, 0)
                label = str(day)
                if cnt:
                    label = f"{day}\n({cnt})"
                b.configure(text=label, state="normal")
                d = datetime.date(self._cal_year, self._cal_month, day)
                if dk == self._selected_date:
                    b.configure(fg_color=ACCENT, text_color="#fff",
                                font=ctk.CTkFont(size=10, weight="bold"),
                                border_width=2, border_color=selected_border)
                elif cnt:
                    b.configure(fg_color=has_booking_bg, text_color=TEXT,
                                font=ctk.CTkFont(size=10, weight="bold"),
                                border_width=0)
                elif d == today:
                    b.configure(fg_color=ACCENT_HOVER, text_color="#fff",
                                font=ctk.CTkFont(size=11), border_width=0)
                else:
                    b.configure(fg_color=FG_ALT, text_color=TEXT,
                                font=ctk.CTkFont(size=11), border_width=0)
                b.configure(command=lambda d=day: self._on_date_pick(d))
            else:
                b.configure(text="", fg_color="transparent", state="disabled",
                            border_width=0, command=None)

    def _on_date_pick(self, day):
        self._selected_date = self._date_key(day)
        self._render_calendar()
        self._show_bookings_for_date(self._selected_date)

    def _extras_text(self, extras_raw):
        try:
            keys = json.loads(extras_raw or "[]")
        except (json.JSONDecodeError, TypeError):
            keys = []
        if not keys:
            return "—"
        svc = {s["key"]: s for s in db.get_extra_services(active_only=False)}
        names = []
        for k in keys:
            s = svc.get(k)
            names.append(f"{s['icon']} {s['name']}" if s else k)
        return ", ".join(names)

    def _show_bookings_for_date(self, date_str):
        for w in self._bookings_list.winfo_children():
            w.destroy()

        self._selected_label.configure(text=f"Выбрана дата: {date_str}")

        bookings = db.get_bookings_by_date(date_str)
        if not bookings:
            ctk.CTkLabel(self._bookings_list, text="На эту дату бронирований нет",
                         font=ctk.CTkFont(size=12), text_color=TEXT_MUTED).pack(pady=12)
            return

        ctk.CTkLabel(
            self._bookings_list,
            text=f"Всего бронирований: {len(bookings)}",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=SUCCESS,
        ).pack(anchor="w", padx=8, pady=(0, 8))

        for b in bookings:
            card = ctk.CTkFrame(self._bookings_list, fg_color=FG_ALT, corner_radius=12,
                                border_width=1, border_color=BORDER)
            card.pack(fill="x", padx=4, pady=6)

            tv = TARIFFS.get(b.get("tariff", "ordinary"), TARIFFS["ordinary"])
            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=14, pady=(10, 4))
            ctk.CTkLabel(
                top, text=f"#{b['id']}  •  {tv['icon']} {tv['name']}",
                font=ctk.CTkFont(size=12, weight="bold"), text_color=ACCENT,
            ).pack(side="left")
            ctk.CTkLabel(
                top, text=f"{b['total_price']} ₽",
                font=ctk.CTkFont(size=12, weight="bold"), text_color=SUCCESS,
            ).pack(side="right")

            fields = [
                ("👤  Клиент", f"{b.get('user_name', '—')}"),
                ("✉️  Email", b.get("user_email", "—")),
                ("📞  Телефон", b.get("user_phone", "—") or "—"),
                ("📍  Филиал", b.get("branch_name", "—")),
                ("🕒  Время", b.get("time", "—")),
                ("⏱️  Длительность", b.get("duration", "—")),
                ("👥  Участников", str(b.get("people_count", 1))),
            ]
            if b.get("adults_count", 0) > 0:
                fields.append(("👨‍👩‍👧  Взрослых", str(b["adults_count"])))
            fields.append(("➕  Доп. услуги", self._extras_text(b.get("extras"))))
            if b.get("extras_price", 0) > 0:
                fields.append(("💰  Доп. услуги (сумма)", f"{b['extras_price']} ₽"))

            for lbl, val in fields:
                row = ctk.CTkFrame(card, fg_color="transparent")
                row.pack(fill="x", padx=14, pady=1)
                ctk.CTkLabel(row, text=lbl, font=ctk.CTkFont(size=10, weight="bold"),
                             text_color=TEXT_MUTED, width=150, anchor="w").pack(side="left")
                ctk.CTkLabel(row, text=val, font=ctk.CTkFont(size=10),
                             text_color=TEXT, anchor="w").pack(side="left", fill="x", expand=True)

            ctk.CTkFrame(card, fg_color="transparent", height=6).pack()

    def _current_branch(self):
        name = self.branch_var.get()
        for br in self._branches:
            if br["name"] == name:
                return br
        return None

    def _load_branch(self):
        b = self._current_branch()
        if not b:
            return
        self.price_ordinary_var.set(str(b.get("price_ordinary", 0)))
        self.price_children_var.set(str(b.get("price_children", 0)))
        self.price_team_var.set(str(b.get("price_team", 0)))
        self.price_adult_var.set(str(b.get("price_adult_accompany", 0)))
        self.status.configure(text="")

    def _save(self):
        b = self._current_branch()
        if not b:
            return
        try:
            po = int(self.price_ordinary_var.get())
            pc = int(self.price_children_var.get())
            pt = int(self.price_team_var.get())
            pa = int(self.price_adult_var.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Цены должны быть целыми числами")
            return
        if min(po, pc, pt, pa) < 0:
            messagebox.showerror("Ошибка", "Цены не могут быть отрицательными")
            return

        db.update_branch_prices(b["id"], po, pc, pt, pa)
        self._branches = db.get_all_branches()
        self.status.configure(text="Сохранено ✓")
        messagebox.showinfo("Успех", "Цены обновлены")

    def _save_services(self):
        if not getattr(self, "_services", None):
            return
        for s in self._services:
            key = s["key"]
            pv = self._svc_vars.get(key)
            av = self._svc_active_vars.get(key)
            if pv is None or av is None:
                continue
            try:
                price = int(pv.get())
            except ValueError:
                messagebox.showerror("Ошибка", f"Цена услуги должна быть целым числом: {s.get('name', key)}")
                return
            if price < 0:
                messagebox.showerror("Ошибка", f"Цена не может быть отрицательной: {s.get('name', key)}")
                return
            db.update_extra_service(key, price, bool(int(av.get())))
        self.status.configure(text="Сохранено ✓")
        messagebox.showinfo("Успех", "Доп. услуги обновлены")
