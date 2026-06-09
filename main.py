#!/usr/bin/env python3
"""Karting Booking System — CustomTkinter."""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox

import database as db
from config import BRANCHES

_PAGE_REGISTRY = {
    "home": ("pages.home_page", "HomePage"),
    "branches": ("pages.branches_page", "BranchesPage"),
    "branch_detail": ("pages.branch_detail_page", "BranchDetailPage"),
    "about": ("pages.about_page", "AboutPage"),
    "booking": ("pages.booking_page", "BookingPage"),
    "profile": ("pages.profile_page", "ProfilePage"),
    "login": ("pages.login_page", "LoginPage"),
    "register": ("pages.register_page", "RegisterPage"),
    "admin": ("pages.admin_page", "AdminPage"),
}


class App:
    def __init__(self):
        db.init_db()

        self.current_user = None
        self.theme_mode = "dark"
        self.selected_branch = None
        self.fullscreen = False
        self.font_scale = 1.0

        ctk.set_appearance_mode(self.theme_mode)
        ctk.set_default_color_theme("dark-blue")
        ctk.set_widget_scaling(1.0)
        ctk.set_window_scaling(1.0)

        self.root = ctk.CTk()
        self.root.title("Karting Pro")
        self._center_window()

        # Меню
        menubar = tk.Menu(self.root, tearoff=0, bg="#0b1220", fg="#fff",
                          activebackground="#f59e0b", activeforeground="#fff")
        view_menu = tk.Menu(menubar, tearoff=0, bg="#0b1220", fg="#fff",
                            activebackground="#f59e0b", activeforeground="#fff")
        view_menu.add_command(label="Полноэкранный режим  F11", command=self.toggle_fullscreen)
        view_menu.add_separator()
        view_menu.add_command(label="Тёмная тема", command=lambda: self.set_theme("dark"))
        view_menu.add_command(label="Светлая тема", command=lambda: self.set_theme("light"))
        menubar.add_cascade(label="Вид", menu=view_menu)
        self.root.config(menu=menubar)

        self.root.bind("<F11>", lambda e: self.toggle_fullscreen())
        self.root.bind("<Escape>", lambda e: self.exit_fullscreen())

        # Контейнер для страниц — занимает всё окно
        self.container = ctk.CTkFrame(self.root, fg_color="transparent")
        self.container.pack(fill="both", expand=True)

        self._page_cache = {}
        self._create_page("home")
        self.show_page("home")

    def _create_page(self, name):
        if name in self._page_cache:
            return self._page_cache[name]
        module_name, class_name = _PAGE_REGISTRY[name]
        import importlib
        mod = importlib.import_module(module_name)
        cls = getattr(mod, class_name)
        page = cls(self.container, self)
        page.place(relx=0, rely=0, relwidth=1, relheight=1)
        page.lower()
        self._page_cache[name] = page
        return page

    def _center_window(self):
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        w, h = 780, 840
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.root.attributes("-fullscreen", True)
            self.font_scale = 1.15
            self.root.config(menu="")
        else:
            self.root.attributes("-fullscreen", False)
            self.font_scale = 1.0
            self._restore_menu()
            self._center_window()
        # Перерисовка текущей страницы
        self._rebuild_visible_page()

    def exit_fullscreen(self):
        if self.fullscreen:
            self.fullscreen = False
            self.root.attributes("-fullscreen", False)
            self.font_scale = 1.0
            self._restore_menu()
            self._center_window()
            self._rebuild_visible_page()

    def _restore_menu(self):
        menubar = tk.Menu(self.root, tearoff=0, bg="#0b1220", fg="#fff",
                          activebackground="#f59e0b", activeforeground="#fff")
        view_menu = tk.Menu(menubar, tearoff=0, bg="#0b1220", fg="#fff",
                            activebackground="#f59e0b", activeforeground="#fff")
        view_menu.add_command(label="Полноэкранный режим  F11", command=self.toggle_fullscreen)
        view_menu.add_separator()
        view_menu.add_command(label="Тёмная тема", command=lambda: self.set_theme("dark"))
        view_menu.add_command(label="Светлая тема", command=lambda: self.set_theme("light"))
        menubar.add_cascade(label="Вид", menu=view_menu)
        self.root.config(menu=menubar)

    def _rebuild_visible_page(self):
        visible_name = None
        for name, page in self._page_cache.items():
            if page.winfo_viewable():
                visible_name = name
                break
        if visible_name:
            old = self._page_cache[visible_name]
            old.destroy()
            del self._page_cache[visible_name]
            self._create_page(visible_name)
            self.show_page(visible_name)

    def set_theme(self, mode):
        self.theme_mode = mode
        ctk.set_appearance_mode(mode)

    def show_page(self, name):
        if name == "my_bookings":
            name = "profile"
        self._create_page(name)
        for page in self._page_cache.values():
            page.lower()
        self._page_cache[name].tkraise()
        # Обновлять данные только на страницах с динамическим контентом
        if name in ("profile", "admin", "booking"):
            try:
                self._page_cache[name].refresh()
            except Exception:
                pass
        if name == "home" and name in self._page_cache:
            self._page_cache[name].update_auth_ui()

    def get_branches(self):
        return db.get_all_branches()

    def show_branch_detail(self, branch):
        page = self._create_page("branch_detail")
        page.set_branch(branch)
        self.show_page("branch_detail")

    def go_booking(self, branch=None):
        page = self._create_page("booking")
        if branch:
            page.selected_branch = branch
        self.show_page("booking")

    @property
    def home(self):
        return self._create_page("home")

    @property
    def booking(self):
        return self._create_page("booking")

    @property
    def branch_detail(self):
        return self._create_page("branch_detail")

    def run(self):
        self._center_window()
        self.root.mainloop()


if __name__ == "__main__":
    App().run()
