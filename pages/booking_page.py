"""Страница бронирования — CustomTkinter."""

import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import json

from config import TARIFFS
from pages.base_page import BasePage, FG, FG_ALT, BORDER, TEXT, TEXT_MUTED, ACCENT, ACCENT_HOVER, SUCCESS, DANGER
from utils import CalendarPopup, get_available_times, is_slot_available
import database as db


class BookingPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "📅  Бронирование")
        self.selected_branch = None
        self.time_var = ctk.StringVar(value="10:00")
        self._schedule_after = None
        self._build_form()

    def refresh(self):
        """Подставить выбранный филиал и пересчитать итог при открытии страницы."""
        if getattr(self, "selected_branch", None) and hasattr(self, "branch_var"):
            self.branch_var.set(self.selected_branch["name"])
        # обновить список услуг (админ мог поменять цены/активность)
        self.extra_services = db.get_extra_services(active_only=True)
        if hasattr(self, "_extras_container"):
            self._rebuild_extras_ui()
        if hasattr(self, "time_frame"):
            self._on_schedule_change()
        elif hasattr(self, "_update_total"):
            self._update_total()

    def _build_form(self):
        self.clear()
        cx = self.scroll
        branches = self.app.get_branches()

        card = ctk.CTkFrame(cx, fg_color=FG, corner_radius=16,
                            border_width=1, border_color=BORDER)
        card.pack(fill="x", padx=24, pady=14)

        # Филиал
        ctk.CTkLabel(card, text="📍  Филиал", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w", padx=20, pady=(14, 4))

        branch_names = [b["name"] for b in branches]
        self.branch_var = ctk.StringVar(value=self.selected_branch["name"] if self.selected_branch else branch_names[0])
        ctk.CTkOptionMenu(card, variable=self.branch_var, values=branch_names,
                          font=ctk.CTkFont(size=13), height=42, corner_radius=10,
                          fg_color=FG_ALT, button_color=ACCENT, button_hover_color=ACCENT_HOVER,
                          text_color=TEXT, dropdown_fg_color=FG,
                          command=lambda *_: self._on_branch_change()).pack(fill="x", padx=20, pady=(0, 14))

        # Тарифы
        ctk.CTkLabel(card, text="🏷️  Тариф", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w", padx=20, pady=(0, 6))

        self.tariff_var = ctk.StringVar(value="ordinary")
        self.tariff_cards = {}
        tariff_row = ctk.CTkFrame(card, fg_color="transparent")
        tariff_row.pack(fill="x", padx=20, pady=4)

        for key, t in TARIFFS.items():
            frame = ctk.CTkFrame(tariff_row, fg_color=FG_ALT, corner_radius=12, border_width=2,
                                 border_color=ACCENT if key == "ordinary" else BORDER)
            frame.pack(side="left", fill="x", expand=True, padx=4)
            self.tariff_cards[key] = frame
            self._update_tariff_card(frame, key, t)
            frame.bind("<Button-1>", lambda e, k=key: self._select_tariff(k))
            for child in frame.winfo_children():
                child.bind("<Button-1>", lambda e, k=key: self._select_tariff(k))

        # Дата
        ctk.CTkLabel(card, text="📅  Дата", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w", padx=20, pady=(12, 4))
        date_row = ctk.CTkFrame(card, fg_color="transparent")
        date_row.pack(fill="x", padx=20, pady=(0, 12))

        self.date_entry = ctk.CTkEntry(date_row, font=ctk.CTkFont(size=13), height=42, corner_radius=10,
                                       fg_color=FG_ALT, text_color=TEXT, border_width=0)
        self.date_entry.pack(side="left", fill="x", expand=True)
        self.date_entry.insert(0, datetime.now().strftime("%d.%m.%Y"))

        cal_btn = ctk.CTkButton(date_row, text="📅", font=ctk.CTkFont(size=20),
                                fg_color=FG_ALT, hover_color=ACCENT_HOVER, text_color=ACCENT,
                                width=44, height=42, corner_radius=10,
                                command=self._show_calendar)
        cal_btn.pack(side="right", padx=(6, 0))
        self.date_entry.bind("<KeyRelease>", lambda e: self._on_schedule_change())

        # Длительность (сначала — от неё зависят свободные слоты)
        ctk.CTkLabel(card, text="⏱️  Длительность", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w", padx=20, pady=(0, 4))
        durations = ["10 мин", "20 мин", "30 мин", "45 мин", "60 мин"]
        self.duration_var = ctk.StringVar(value="10 мин")
        ctk.CTkOptionMenu(card, variable=self.duration_var, values=durations,
                          font=ctk.CTkFont(size=13), height=42, corner_radius=10,
                          fg_color=FG_ALT, button_color=ACCENT, button_hover_color=ACCENT_HOVER,
                          text_color=TEXT, dropdown_fg_color=FG,
                          command=lambda *_: self._on_schedule_change()).pack(
            fill="x", padx=20, pady=(0, 10))

        # Время — сетка свободных слотов
        ctk.CTkLabel(card, text="🕒  Время начала", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w", padx=20, pady=(0, 4))
        self.time_hint = ctk.CTkLabel(
            card,
            text="Показаны только свободные слоты с учётом занятости трассы",
            font=ctk.CTkFont(size=10), text_color=TEXT_MUTED,
        )
        self.time_hint.pack(anchor="w", padx=20, pady=(0, 6))
        self.time_frame = ctk.CTkFrame(card, fg_color="transparent")
        self.time_frame.pack(fill="x", padx=16, pady=(0, 12))
        self.time_var = ctk.StringVar(value="10:00")
        self._slot_buttons = []

        # Участники
        self.people_frame = ctk.CTkFrame(card, fg_color="transparent")
        ctk.CTkLabel(self.people_frame, text="👥  Участники", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w")
        self.people_var = ctk.StringVar(value="1")
        pvals = [str(i) for i in range(1, 21)]
        ctk.CTkOptionMenu(self.people_frame, variable=self.people_var, values=pvals,
                          font=ctk.CTkFont(size=13), height=38, corner_radius=10,
                          fg_color=FG_ALT, button_color=ACCENT, button_hover_color=ACCENT_HOVER,
                          text_color=TEXT, dropdown_fg_color=FG,
                          command=lambda *_: self._on_people_changed()).pack(fill="x", pady=(4, 0))

        # Взрослые
        self.adults_frame = ctk.CTkFrame(card, fg_color="transparent")
        ctk.CTkLabel(self.adults_frame, text="👨‍👩‍👧  Взрослые", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=ACCENT).pack(anchor="w")
        self.adults_count_var = ctk.StringVar(value="0")
        avals = [str(i) for i in range(0, 6)]
        arow = ctk.CTkFrame(self.adults_frame, fg_color="transparent")
        arow.pack(fill="x", pady=(4, 0))
        ctk.CTkLabel(arow, text="Кол-во:", font=ctk.CTkFont(size=11),
                     text_color=TEXT_MUTED).pack(side="left", padx=(0, 8))
        ctk.CTkOptionMenu(arow, variable=self.adults_count_var, values=avals,
                          font=ctk.CTkFont(size=12), height=36, corner_radius=8, width=80,
                          fg_color=FG_ALT, button_color=ACCENT, button_hover_color=ACCENT_HOVER,
                          text_color=TEXT, dropdown_fg_color=FG,
                          command=lambda *_: self._on_people_changed()).pack(side="left")
        self.adults_price_label = ctk.CTkLabel(arow, text="", font=ctk.CTkFont(size=10),
                                                text_color=TEXT_MUTED)
        self.adults_price_label.pack(side="left", padx=(10, 0))

        # Доп. услуги
        self.extra_services = db.get_extra_services(active_only=True)
        self._extras_container = ctk.CTkFrame(card, fg_color="transparent")
        self._extras_container.pack(fill="x", padx=20, pady=(0, 10))
        ctk.CTkLabel(self._extras_container, text="➕  Доп. услуги", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w", pady=(0, 6))
        self.extra_vars = {}
        self._rebuild_extras_ui()

        # Итого
        self.total_label = ctk.CTkLabel(card, text="Итого: 0 ₽",
                                        font=ctk.CTkFont(size=18, weight="bold"),
                                        text_color=SUCCESS)
        self.total_label.pack(pady=(14, 10))

        ctk.CTkButton(card, text="🏎️  Забронировать",
                      font=ctk.CTkFont(size=14, weight="bold"),
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      text_color="#fff", height=48, corner_radius=12,
                      command=self._book).pack(fill="x", padx=20, pady=(0, 18))

        self._on_branch_change()

    def _get_minutes(self):
        minutes = 10
        try:
            minutes = int(self.duration_var.get().split()[0])
        except Exception:
            minutes = 10
        return max(10, minutes)

    def _calc_extras(self, minutes, people):
        selected = []
        total = 0
        for s in getattr(self, "extra_services", []):
            if self.extra_vars.get(s["key"]) and int(self.extra_vars[s["key"]].get()) == 1:
                selected.append(s["key"])
                mode = s.get("mode", "per_booking")
                price = int(s.get("price", 0))
                if mode == "per_person":
                    total += price * people
                elif mode == "per_10min":
                    total += round(price * (minutes / 10.0))
                else:
                    total += price
        return selected, total

    def _rebuild_extras_ui(self):
        # сохраняем предыдущий выбор
        prev = {k: int(v.get()) for k, v in getattr(self, "extra_vars", {}).items()}
        for w in self._extras_container.winfo_children()[1:]:
            w.destroy()
        self.extra_vars = {}
        if not self.extra_services:
            ctk.CTkLabel(self._extras_container, text="Нет доступных услуг",
                         font=ctk.CTkFont(size=11), text_color=TEXT_MUTED).pack(anchor="w", pady=2)
            return
        for s in self.extra_services:
            v = ctk.IntVar(value=prev.get(s["key"], 0))
            self.extra_vars[s["key"]] = v
            price = int(s.get("price", 0))
            line = f"{s.get('icon','')}  {s.get('name', s['key'])}  +{price} ₽"
            ctk.CTkCheckBox(
                self._extras_container,
                text=line,
                variable=v,
                onvalue=1,
                offvalue=0,
                text_color=TEXT,
                fg_color=ACCENT,
                hover_color=ACCENT_HOVER,
                border_color=BORDER,
                command=self._update_total,
            ).pack(anchor="w", pady=2)

    def _on_schedule_change(self):
        """Отложенное обновление слотов — меньше дёрганья при смене параметров."""
        if self._schedule_after is not None:
            self.after_cancel(self._schedule_after)
        self._schedule_after = self.after(100, self._apply_schedule_change)

    def _apply_schedule_change(self):
        self._schedule_after = None
        self._build_time_slots()
        self._update_total()

    def _build_time_slots(self):
        for w in self.time_frame.winfo_children():
            w.destroy()
        self._slot_buttons = []

        br = self._get_current_branch()
        date = self.date_entry.get().strip()
        duration = self._get_minutes()
        branch_id = br["id"] if br else None

        times = get_available_times(date, branch_id=branch_id, duration_minutes=duration)

        if not times:
            self.time_var.set("")
            self.time_hint.configure(
                text="На эту дату и длительность свободных слотов нет — смените дату, филиал или длительность"
            )
            ctk.CTkLabel(self.time_frame, text="Нет свободного времени",
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=DANGER).pack(pady=8)
            return

        self.time_hint.configure(
            text=f"Свободно {len(times)} слотов · длительность {duration} мин · занятые интервалы недоступны"
        )

        if self.time_var.get() not in times:
            self.time_var.set(times[0])

        grid = ctk.CTkFrame(self.time_frame, fg_color="transparent")
        grid.pack(fill="x")
        cols = 4
        for i, t in enumerate(times):
            selected = self.time_var.get() == t
            btn = ctk.CTkButton(
                grid,
                text=t,
                width=72,
                height=36,
                corner_radius=10,
                font=ctk.CTkFont(size=12, weight="bold" if selected else "normal"),
                fg_color=ACCENT if selected else FG_ALT,
                hover_color=ACCENT_HOVER,
                text_color="#fff" if selected else TEXT,
                command=lambda slot=t: self._select_time_slot(slot),
            )
            btn.grid(row=i // cols, column=i % cols, padx=4, pady=4, sticky="ew")
            for c in range(cols):
                grid.grid_columnconfigure(c, weight=1)
            self._slot_buttons.append((t, btn))
        self._refresh_slot_highlight()

    def _select_time_slot(self, slot):
        self.time_var.set(slot)
        self._refresh_slot_highlight()
        self._update_total()

    def _refresh_slot_highlight(self):
        current = self.time_var.get()
        for t, btn in self._slot_buttons:
            selected = t == current
            btn.configure(
                fg_color=ACCENT if selected else FG_ALT,
                text_color="#fff" if selected else TEXT,
                font=ctk.CTkFont(size=12, weight="bold" if selected else "normal"),
            )

    def _show_calendar(self):
        def on_select(ds):
            self.date_entry.delete(0, "end")
            self.date_entry.insert(0, ds)
            self._on_schedule_change()
        CalendarPopup(self.date_entry, on_select).show()

    def _update_tariff_card(self, card, key, t):
        for w in card.winfo_children():
            w.destroy()
        branch = self._get_current_branch()
        if not branch:
            return
        pk = {"ordinary": "price_ordinary", "children": "price_children", "team": "price_team"}[key]
        unit_price = branch.get(pk, 0)
        bc = ACCENT if self.tariff_var.get() == key else BORDER
        card.configure(border_color=bc)
        ctk.CTkLabel(card, text=f"{t['icon']} {t['name']}", font=ctk.CTkFont(size=11, weight="bold"),
                     text_color=ACCENT).pack(pady=(6, 0))
        ctk.CTkLabel(card, text=f"{unit_price} ₽", font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=TEXT).pack(pady=(2, 8))

    def _get_current_branch(self):
        name = self.branch_var.get()
        for b in self.app.get_branches():
            if b["name"] == name:
                return b
        return None

    def _on_branch_change(self, *_):
        branch = self._get_current_branch()
        if branch:
            self.selected_branch = branch
            for k, t in TARIFFS.items():
                self._update_tariff_card(self.tariff_cards[k], k, t)
            self._on_schedule_change()

    def _on_people_changed(self):
        """Обновить отображение и итог при изменении кол-ва людей."""
        self._update_visibility()

    def _select_tariff(self, key):
        self.tariff_var.set(key)
        for k, t in TARIFFS.items():
            self._update_tariff_card(self.tariff_cards[k], k, t)
        self._update_visibility()
        self._update_total()

    def _update_visibility(self):
        tariff = self.tariff_var.get()
        people = int(self.people_var.get())
        if tariff in ("team", "children"):
            self.people_frame.pack(fill="x", pady=(0, 10))
            if tariff == "team" and people < 5:
                self.people_var.set("5")
        else:
            self.people_frame.pack_forget()
            self.people_var.set("1")
        if tariff == "children":
            self.adults_frame.pack(fill="x", pady=(0, 8))
            br = self._get_current_branch()
            if br:
                self.adults_price_label.configure(text=f"{br['price_adult_accompany']} ₽ / 10мин")
        else:
            self.adults_frame.pack_forget()
            self.adults_count_var.set("0")
        self._update_total()

    def _update_total(self):
        br = self._get_current_branch()
        if not br:
            self.total_label.configure(text="Итого: 0 ₽")
            return

        minutes = self._get_minutes()
        k = max(1.0, minutes / 10.0)

        t = self.tariff_var.get()
        p = int(self.people_var.get())
        a = int(self.adults_count_var.get())
        people_for_extras = p if t in ("team", "children") else 1
        if t == "ordinary":
            total = round(k * (p * br["price_ordinary"]))
        elif t == "children":
            total = round(k * (p * br["price_children"] + a * br["price_adult_accompany"]))
        elif t == "team":
            total = round(k * (p * br["price_team"]))
        else:
            total = 0
        _, extras_total = self._calc_extras(minutes, people_for_extras)
        total += extras_total
        self.total_label.configure(text=f"Итого: {total} ₽")

    def _book(self):
        if not self.app.current_user:
            messagebox.showwarning("Авторизация", "Войдите в систему")
            self.app.show_page("login")
            return
        date = self.date_entry.get().strip()
        try:
            datetime.strptime(date, "%d.%m.%Y")
        except ValueError:
            messagebox.showerror("Ошибка", "Дата: ДД.ММ.ГГГГ")
            return
        br = self._get_current_branch()
        if not br:
            messagebox.showerror("Ошибка", "Выберите филиал")
            return
        tariff = self.tariff_var.get()
        people = int(self.people_var.get())
        adults = int(self.adults_count_var.get())
        if tariff == "team" and people < 5:
            messagebox.showwarning("Ошибка", "Минимум 5 участников")
            return
        time_val = self.time_var.get().strip()
        if not time_val:
            messagebox.showwarning("Ошибка", "Выберите свободное время")
            return

        minutes = self._get_minutes()
        if not is_slot_available(br["id"], date, time_val, minutes):
            messagebox.showwarning(
                "Ошибка",
                "Это время уже занято на выбранную длительность.\nВыберите другой слот.",
            )
            self._on_schedule_change()
            return

        k = max(1.0, minutes / 10.0)

        if tariff == "ordinary":
            total = round(k * (people * br["price_ordinary"]))
        elif tariff == "children":
            total = round(k * (people * br["price_children"] + adults * br["price_adult_accompany"]))
        elif tariff == "team":
            total = round(k * (people * br["price_team"]))
        else:
            total = 0

        people_for_extras = people if tariff in ("team", "children") else 1
        extras_selected, extras_total = self._calc_extras(minutes, people_for_extras)
        total += extras_total
        bid = db.create_booking(
            user_id=self.app.current_user["id"], branch_id=br["id"], branch_name=br["name"],
            date=date, time=time_val, duration=self.duration_var.get(),
            tariff=tariff, people_count=people, adults_count=adults, total_price=total,
            extras=json.dumps(extras_selected, ensure_ascii=False), extras_price=extras_total)
        ai = f"\nВзрослые: {adults}" if tariff == "children" and adults > 0 else ""
        pi = f"\nУчастников: {people}" if tariff != "ordinary" else ""
        if extras_selected:
            extras_names = []
            for kx in extras_selected:
                s = next((x for x in getattr(self, "extra_services", []) if x["key"] == kx), None)
                if s:
                    extras_names.append(f"{s['icon']} {s['name']}")
            ex = "\nДоп. услуги: " + (", ".join(extras_names) if extras_names else "выбраны")
        else:
            ex = ""
        messagebox.showinfo("🏎️  Успех",
            f"Бронирование #{bid}!\n\nТариф: {TARIFFS[tariff]['name']}{pi}{ai}\n"
            f"Филиал: {br['name']}\nДата: {date}\nВремя: {time_val}\n"
            f"Длительность: {self.duration_var.get()}{ex}\nИтого: {total} ₽")
        self.app.show_page("profile")
