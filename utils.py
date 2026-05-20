"""Утилиты: валидация, календарь, доступные слоты времени."""

import customtkinter as ctk
import datetime
import re
import webbrowser

from config import TARIFFS, BRANCHES


def validate_email(email):
    """Проверить формат email."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone):
    """Проверить формат телефона."""
    cleaned = re.sub(r'[\s\-\(\)]', '', phone)
    if cleaned.startswith('+7'):
        cleaned = cleaned[2:]
    elif cleaned.startswith('8') and len(cleaned) == 11:
        cleaned = cleaned[1:]
    return cleaned.isdigit() and len(cleaned) == 10


def check_age_18plus(birth_date_str):
    """Проверить, что пользователю 18+. birth_date_str = 'ДД.ММ.ГГГГ'."""
    try:
        parts = birth_date_str.split('.')
        if len(parts) != 3:
            return False, "Формат: ДД.ММ.ГГГГ"
        day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
        birth = datetime.date(year, month, day)
        today = datetime.date.today()
        age = (today - birth).days // 365
        if age < 18:
            return False, f"Вам {age} лет. Необходимо 18+"
        if age > 120:
            return False, "Некорректная дата рождения"
        return True, ""
    except (ValueError, IndexError):
        return False, "Некорректная дата. Формат: ДД.ММ.ГГГГ"


# ════════════════════════════════════════════════════════
#  Календарь
# ════════════════════════════════════════════════════════

_MONTHS_RU = [
    "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
    "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь",
]
_DAYS_RU = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]


class CalendarPopup:
    """Красивый всплывающий календарь с кнопкой закрытия."""

    def __init__(self, parent, callback):
        self.parent = parent
        self.callback = callback
        self.top = None
        self.buttons = []
        now = datetime.datetime.now()
        self.year = now.year
        self.month = now.month
        self.today = now.date()

    def show(self):
        self.top = ctk.CTkToplevel(self.parent)
        self.top.title("Выберите дату")
        self.top.geometry("320x340+{}+{}".format(
            self.parent.winfo_rootx(),
            self.parent.winfo_rooty() + self.parent.winfo_height() + 6,
        ))
        self.top.resizable(False, False)
        self.top.attributes("-topmost", True)
        self._build()

    def _build(self):
        # Шапка
        header = ctk.CTkFrame(self.top, fg_color="#f59e0b", corner_radius=10)
        header.pack(fill="x", padx=4, pady=4)

        ctk.CTkButton(header, text="◀", font=ctk.CTkFont(size=12, weight="bold"),
                      fg_color="#f59e0b", hover_color="#d97706", text_color="#fff",
                      width=30, height=30, corner_radius=8, border_width=0, border_color="#f59e0b",
                      command=self._prev).pack(side="left")

        self.month_label = ctk.CTkLabel(header, text="",
                                        font=ctk.CTkFont(size=13, weight="bold"),
                                        text_color="#fff")
        self.month_label.pack(side="left", expand=True)

        ctk.CTkButton(header, text="✕", font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#f59e0b", hover_color="#ef4444", text_color="#fff",
                      width=30, height=30, corner_radius=8, border_width=0, border_color="#f59e0b",
                      command=self.top.destroy).pack(side="right", padx=(4, 0))

        ctk.CTkButton(header, text="▶", font=ctk.CTkFont(size=12, weight="bold"),
                      fg_color="#f59e0b", hover_color="#d97706", text_color="#fff",
                      width=30, height=30, corner_radius=8, border_width=0, border_color="#f59e0b",
                      command=self._next).pack(side="right")

        # Дни недели
        dow_fg = ("#e8e8f0", "#2e2e45")
        dow_text = ("#888888", "#a0a0b0")
        dow = ctk.CTkFrame(self.top, fg_color=dow_fg, corner_radius=6)
        dow.pack(fill="x", padx=4, pady=(4, 0))
        for d in _DAYS_RU:
            ctk.CTkLabel(dow, text=d, font=ctk.CTkFont(size=9, weight="bold"),
                         text_color=dow_text, width=40).pack(side="left", padx=1)

        # Сетка
        self.grid = ctk.CTkFrame(self.top, fg_color="transparent")
        self.grid.pack(fill="both", expand=True, padx=4, pady=4)
        self.buttons = []
        for row in range(6):
            for col in range(7):
                btn_fg = ("#e8e8f0", "#1e1e30")
                btn_text = ("#1a1a2e", "#ffffff")
                b = ctk.CTkButton(self.grid, text="", font=ctk.CTkFont(size=12),
                                  fg_color=btn_fg, hover_color="#d97706",
                                  text_color=btn_text, width=40, height=34, corner_radius=8,
                                  border_width=0, border_color="#1e1e30",
                                  state="normal")
                b.grid(row=row, column=col, padx=2, pady=2)
                self.buttons.append(b)

        self._render()

    def _render(self):
        import calendar
        self.month_label.configure(text=f"{_MONTHS_RU[self.month - 1]} {self.year}")

        cal = calendar.monthcalendar(self.year, self.month)
        disabled_bg = ("#d8d8e0", "#2e2e45")
        past_text = ("#aaaaaa", "#555555")
        normal_bg = ("#f0f0f5", "#24243a")
        normal_text = ("#1a1a2e", "#ffffff")

        for i, b in enumerate(self.buttons):
            row = i // 7
            col = i % 7
            if row < len(cal) and cal[row][col] != 0:
                day = cal[row][col]
                b.configure(text=str(day))
                d = datetime.date(self.year, self.month, day)
                if d == self.today:
                    b.configure(fg_color="#f59e0b", text_color="#fff",
                                font=ctk.CTkFont(size=12, weight="bold"))
                elif d < self.today:
                    b.configure(fg_color=disabled_bg, text_color=past_text,
                                font=ctk.CTkFont(size=11), state="disabled",
                                hover_color=disabled_bg)
                else:
                    b.configure(fg_color=normal_bg, text_color=normal_text,
                                font=ctk.CTkFont(size=11), state="normal",
                                hover_color="#d97706")
                    b.configure(command=lambda d=day: self._pick(d))
            else:
                empty_bg = ("#f5f5fa", "#0d0d1a")
                b.configure(text="", fg_color=empty_bg, text_color=empty_bg,
                            state="normal", hover_color=empty_bg, border_width=0,
                            border_color=empty_bg)
                b.configure(command=None)

    def _pick(self, day):
        self.callback(f"{day:02d}.{self.month:02d}.{self.year}")
        self.top.destroy()

    def _prev(self):
        self.month -= 1
        if self.month < 1:
            self.month = 12
            self.year -= 1
        self._render()

    def _next(self):
        self.month += 1
        if self.month > 12:
            self.month = 1
            self.year += 1
        self._render()


def get_available_times(date_str):
    """Вернуть доступные слоты времени."""
    all_times = [f"{h:02d}:{m:02d}" for h in range(10, 22) for m in (0, 30)]
    try:
        parts = date_str.split('.')
        selected = datetime.date(int(parts[2]), int(parts[1]), int(parts[0]))
    except (ValueError, IndexError):
        return all_times

    today = datetime.date.today()
    if selected > today:
        return all_times

    now = datetime.datetime.now()
    current_minutes = now.hour * 60 + now.minute
    available = []
    for t in all_times:
        h, m = int(t.split(':')[0]), int(t.split(':')[1])
        if h * 60 + m > current_minutes:
            available.append(t)
    return available if available else []
