import flet as ft
import sqlite3
import os
from pathlib import Path
from todayPage import TodayPage
from balancePage import BalancePage
from acctPage import AcctPage
from reportsPage import ReportsPage
from morePage import MorePage
from colors import COLORS, set_colors
from currencies import change_currencies


def get_assets_dir():
    bundled_assets = os.environ.get("FLET_ASSETS_DIR")
    if bundled_assets:
        return Path(bundled_assets).resolve()
    return (Path(__file__).resolve().parent / "assets").resolve()

def main(page: ft.Page):
    page.title = "MoneyChecker"
    page.window.icon = str(get_assets_dir() / "icon_windows.ico")
    page.locale_configuration = ft.LocaleConfiguration(
        supported_locales=[
            ft.Locale("ru", "RU"),
        ],
        current_locale=ft.Locale("ru", "RU"),
    )
    page.window.min_width = 350
    page.window.min_height = 500
    page.window.max_width = 4096
    page.window.max_height = 2160
    page.fonts = {
        "SFPro": "Fonts/SFProText-Medium.ttf"
    }

    page.theme = ft.Theme(
        font_family="SFPro",
        color_scheme_seed="#8B7CFF",
    )
    page.dark_theme = ft.Theme(
        font_family="SFPro",
        color_scheme_seed="#8B7CFF",
    )
    def init_db_theme():
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS theme 
                        (key_theme  PRIMARY KEY,
                        value_theme TEXT NOT NULL)''')
        db.commit()
        db.close()
    def init_db_currencies():
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS currencies 
                        (key  PRIMARY KEY,
                        icon TEXT NOT NULL)''')
        db.commit()
        db.close()

    

    def load_theme():
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        cursor.execute("SELECT value_theme FROM theme WHERE key_theme = ?",
                       ("theme",),)
        value = cursor.fetchone()
        db.close()
        if value and value[0] in ("dark", "light"):
            return value
        return "dark"
        

    def load_currencies():
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        cursor.execute("SELECT icon FROM currencies WHERE key = ?",
                        ("currencies",),) 
        icon = cursor.fetchone()
        db.close()
        if icon:
            return icon[0]
        return "rub"
        

    init_db_theme()
    init_db_currencies()
    saved_theme = load_theme()
    saved_currencies = load_currencies()
    change_currencies(saved_currencies)
    is_dark = saved_theme == "dark"

    page.theme_mode = (
        ft.ThemeMode.DARK if is_dark else ft.ThemeMode.LIGHT
    )
    set_colors(is_dark)

    panel_switcher = ft.AnimatedSwitcher(
        content=page, duration=350,
        reverse_duration=250,
        switch_in_curve=ft.AnimationCurve.EASE_OUT_CUBIC,
        switch_out_curve=ft.AnimationCurve.EASE_IN_CUBIC,
        transition=ft.AnimatedSwitcherTransition.FADE,
    )

    pages = []

    def build_pages():
        acct_page = AcctPage(page)
        balance_page = BalancePage(page, acct_page)
        today_page = TodayPage(page, balance_page, acct_page)
        balance_page.on_balance_changed = today_page.update_goals
        reports_page = ReportsPage(page, acct_page)
        more_page = MorePage(page, update_pages)

        pages[:] = [today_page, balance_page, acct_page, reports_page, more_page]

    def show_pages(index):
        if not 0 <= index < len(pages):
            return
        page.clean()
        panel_switcher.content = page.add(pages[index].build())
        page.update()

    
    def update_pages():
        build_pages()

        page.navigation_bar.bgcolor = COLORS["bg_navigation"]
        page.navigation_bar.indicator_color = COLORS["indicator"]

        show_pages(page.navigation_bar.selected_index)
    

    def navigate(e):
        show_pages(e.control.selected_index)

    def on_keyboard(e: ft.KeyboardEvent):
        if e.key == "F11":
            page.window.full_screen = not page.window.full_screen
            page.update()

    def show_main():
        page.clean()
        
        page.window.width = 1000
        page.window.height = 800
        page.window.resizable = True
        page.navigation_bar = None

        
        page.navigation_bar = ft.NavigationBar(
            bgcolor=COLORS["bg_navigation"], indicator_color=COLORS["indicator"],
            destinations=[
                ft.NavigationBarDestination(
                    icon=ft.Icons.CALENDAR_TODAY_OUTLINED,
                    selected_icon=ft.Icons.CALENDAR_TODAY,
                    label='Сегодня'),
                ft.NavigationBarDestination(
                    icon=ft.Icons.ACCOUNT_BALANCE_WALLET_OUTLINED,
                    selected_icon=ft.Icons.ACCOUNT_BALANCE_WALLET,
                    label='Баланс'),
                ft.NavigationBarDestination(
                    icon=ft.Icons.ACCOUNT_BALANCE_OUTLINED,
                    selected_icon=ft.Icons.ACCOUNT_BALANCE,
                    label="Счета"),
                ft.NavigationBarDestination(
                    icon=ft.Icons.BOOKMARK_OUTLINE, 
                    selected_icon=ft.Icons.BOOKMARK_OUTLINED,
                    label='Отчёты'),
                ft.NavigationBarDestination(
                    icon=ft.Icons.MENU, 
                    selected_icon=ft.Icons.MENU_OPEN, 
                    label='Ещё'),
                

            ], on_change=navigate
        )

        show_pages(0)

    build_pages()

    


    page.on_keyboard_event = on_keyboard
    
    show_main()
    
ft.run(main, assets_dir="assets")
