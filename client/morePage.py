import flet as ft
import flet_shadcn_ui as shad 
from colors import COLORS, set_colors
from currencies import currencies, change_currencies, get_key, get_currencies
import sqlite3

class MorePage:
    def __init__(self, page, on_theme_change):
        self.page = page
        self.on_theme_change = on_theme_change
        self.theme_button = ft.IconButton(
            icon=(
                ft.Icons.LIGHT_MODE
                if self.page.theme_mode == ft.ThemeMode.DARK
                else ft.Icons.DARK_MODE
            ),
            on_click=self.change_theme,
        )

        
        self.currencies = currencies
        self.currencies_preview = get_currencies()


        self.more_page = ft.Container(
            expand=True, padding=12,
            alignment=ft.Alignment.CENTER,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_LEFT, 
                end=ft.Alignment.BOTTOM_RIGHT,
                colors=COLORS["gradient"],
            ),
            content=ft.Column([
                ft.Container(
                    padding=ft.Padding.only(top=5, bottom=5),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text("Ещё", size=18, weight=ft.FontWeight.BOLD),
                ),
                ft.Container(height=1, bgcolor=COLORS["horizontal_line"]),
                ft.Column([
                    ft.Row([
                        ft.Text("Тема", size=16),
                        ft.Container(expand=True),
                        self.theme_button
                        
                    ]),
                    ft.Container(height=1, bgcolor=COLORS["horizontal_line"]),
                    ft.Row([
                        ft.Text("Валюта", size=16),
                        ft.Container(expand=True),
                        ft.IconButton(
                            get_currencies(),
                            on_click=self.open_icon_picker
                        )
                    ]),       
                ]),
            ])
        )

    def change_theme(self, e):
        is_dark = self.page.theme_mode != ft.ThemeMode.DARK
        self.page.theme_mode = ft.ThemeMode.DARK if is_dark else ft.ThemeMode.LIGHT
        set_colors(is_dark)
        self.save_theme("dark" if is_dark else "light")
        self.on_theme_change()
    

    def save_theme(self, theme):
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        db.execute("INSERT OR REPLACE INTO theme (key_theme, value_theme) VALUES (?, ?)",
                   ("theme", theme),)
        db.commit()
        db.close()

    def open_icon_picker(self, e):
        options = self.currencies
        tiles = []

        for key, (label, icon) in options.items():
            tiles.append(
                ft.Container(
                    width=88,
                    height=76,
                    padding=8,
                    border_radius=14,
                    bgcolor=COLORS["bg_textfield"],
                    border=ft.Border.all(
                        1,
                        COLORS["borderside_texfield_focused"] if key == get_key() else COLORS["borderside_texfield_default"]
                    ),
                    on_click=lambda e, k=key, i=icon, text=label:
                        self.select_icon(k, i, text),
                    content=ft.Column([
                            ft.Icon(icon, size=24),
                            ft.Text(label, size=10),
                        ],
                        spacing=4,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        alignment=ft.MainAxisAlignment.CENTER
                    )
                )
            )
        dialog = shad.Dialog(
            modal=True,
            title="Выберите валюту",
            content=ft.Container(
                width=380,
                height=320,
                content=ft.Row(
                    controls=tiles,
                    wrap=True,
                    spacing=8,
                    run_spacing=8,
                ),
            ),
            actions=[
                shad.Button(
                    "Закрыть",
                    variant=shad.ButtonVariant.OUTLINE,
                    on_click=lambda e: self.page.pop_dialog(),
                )
            ]
        )
        self.page.show_dialog(dialog)    

    def select_icon(self, key, icon, label):
        change_currencies(key)
        self.currencies_preview = get_currencies()
        self.save_currencies()
        self.page.pop_dialog()
        self.on_theme_change()

    def save_currencies(self):
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        db.execute("INSERT OR REPLACE INTO currencies (key, icon) VALUES (?, ?)",
                    ("currencies", get_key()),)
        db.commit()
        db.close()


    def build(self):
        return self.more_page
