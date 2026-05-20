"""Админ-панель — управление филиалами и ценами."""

import customtkinter as ctk
from tkinter import messagebox

from pages.base_page import BasePage, FG, FG_ALT, BORDER, TEXT, TEXT_MUTED, ACCENT, ACCENT_HOVER, SUCCESS, DANGER
import database as db


class AdminPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "🛠️  Админ-панель")
        self._built = False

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
            return

        self._build()

    def _build(self):
        self.clear()
        cx = self.scroll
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
            e = ctk.CTkEntry(grid, textvariable=v, font=ctk.CTkFont(size=13),
                             height=38, corner_radius=10, fg_color=FG_ALT,
                             text_color=TEXT, border_width=0)
            e.grid(row=r, column=1, sticky="ew", pady=6)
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

        # ── Доп. услуги ─────────────────────────────────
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
                    grid2,
                    text="активна",
                    variable=av,
                    onvalue=1,
                    offvalue=0,
                    text_color=TEXT_MUTED,
                    fg_color=ACCENT,
                    hover_color=ACCENT_HOVER,
                    border_color=BORDER,
                ).grid(row=i, column=2, sticky="e", padx=(10, 0), pady=6)

        ctk.CTkButton(svc_card, text="💾  Сохранить услуги",
                      font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color=SUCCESS, hover_color="#059669", text_color="#fff",
                      height=44, corner_radius=12,
                      command=self._save_services).pack(fill="x", padx=20, pady=(0, 16))

    def _current_branch(self):
        name = self.branch_var.get()
        for b in self._branches:
            if b["name"] == name:
                return b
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

