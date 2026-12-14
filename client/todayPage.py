import flet as ft
from datetime import datetime
import locale
import sqlite3
import flet_shadcn_ui as shad
from colors import COLORS
from currencies import get_currencies


class TodayPage:
    def __init__(self, page, balance, accts):
        self.page = page
        self.balance = balance
        self.accts_icon = accts.get_icons()
        self.init_db()
        try:
            locale.setlocale(locale.LC_ALL, 'ru_RU.UTF-8') 
        except:
            locale.setlocale(locale.LC_ALL, 'rus_rus')
        self.current_date = datetime.now()

        self.page.bgcolor = COLORS["bg"]
        
        self.day = ft.Text(self.current_date.strftime("%d"), size=46, weight=ft.FontWeight.BOLD)
        self.month = ft.Text(self.current_date.strftime("%B").capitalize(), size=16, color=COLORS["month_text"])
        self.year = ft.Text(self.current_date.strftime("%Y"), size=16, color=COLORS["subtitle"])

        
        self.goals_icons = {
            "house": ("Жильё", ft.Icons.HOME),
            "car": ("Автомобиль", ft.Icons.DIRECTIONS_CAR),
            "travel": ("Путешествия", ft.Icons.FLIGHT),
            "education": ("Образование", ft.Icons.SCHOOL),
            "phone": ("Телефон", ft.Icons.PHONE_ANDROID),
            "computer": ("Компьютер", ft.Icons.COMPUTER),
            "savings": ("Накопления", ft.Icons.SAVINGS),
            "bank": ("Банковский счёт", ft.Icons.ACCOUNT_BALANCE),
            "health": ("Здоровье", ft.Icons.MEDICAL_SERVICES),
            "dream": ("Мечта", ft.Icons.FAVORITE),
            "celebration": ("Праздник", ft.Icons.CELEBRATION),
            "work": ("Работа", ft.Icons.WORK),
            "shopping": ("Покупки", ft.Icons.SHOPPING_BAG),
            "pets": ("Питомцы", ft.Icons.PETS),
            "gaming": ("Игры", ft.Icons.SPORTS_ESPORTS),
            "sport": ("Спорт", ft.Icons.FITNESS_CENTER),
            "music": ("Музыка", ft.Icons.MUSIC_NOTE),
            "camera": ("Фотоаппарат", ft.Icons.CAMERA_ALT),
            "renovation": ("Ремонт", ft.Icons.BUILD),
            "children": ("Дети", ft.Icons.CHILD_CARE),
        }

        
        self.selected_icon_key = "house"
        self.icon_preview = ft.Icon(ft.Icons.HOME, size=24, color=COLORS["icon_preview"])


        self.goals = ft.Container(
            padding=ft.Padding.symmetric(vertical=16),
            content=ft.Row([
                    ft.Column([
                        ft.Text("МОИ ЦЕЛИ", size=18, weight=ft.FontWeight.BOLD),
                        ft.Text("Планируйте деньги и следите за прогрессом", size=12, color=COLORS["subtitle"])
                        ], 
                        spacing=4
                    ),
                    ft.Container(expand=True),
                    ft.FilledButton("＋  Добавить",
                        on_click=self.add_goal,
                        style=ft.ButtonStyle(
                            bgcolor=COLORS["bg_button"],
                            color=ft.Colors.WHITE,
                            shape=ft.RoundedRectangleBorder(radius=12),
                            padding=ft.Padding.symmetric(horizontal=18, vertical=14),
                    ))
                ], 
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            )
        )
                    
                    
                    
        self.goals_list = ft.ListView(
            spacing=12, expand=True, 
            padding=ft.Padding.only(bottom=16)
        )
        self.add_goal_to_list()

        self.goal_name = ft.TextField(
            hint_text="Название цели", expand=True,
            border={
                ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                    border_radius=14,
                    side=ft.BorderSide(color=COLORS["borderside_texfield_default"]),
                ),
                ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                    border_radius=14,
                    side=ft.BorderSide(width=2, color=COLORS["borderside_texfield_focused"]),
                ),
            },
            filled=True
        )

        self.goal_amount = ft.TextField(
            hint_text="0.00", width=100,
            input_filter=ft.InputFilter(regex_string=r"^\d*([.,]\d*)?$", allow=True),
            text_align=ft.TextAlign.RIGHT, 
            keyboard_type=ft.KeyboardType.NUMBER,
            border={
                ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                    border_radius=14,
                    side=ft.BorderSide(color=COLORS["borderside_texfield_default"]),
                ),
                ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                    border_radius=14,
                    side=ft.BorderSide(width=2, color=COLORS["borderside_texfield_focused"]),
                ),
            },
            
            filled=True
        )

        self.goal_type = ft.Dropdown(
            width=160,
            label="Цель",
            value="Накопить",
            options=[
                ft.DropdownOption(key="Накопить", text="Накопить"),
                ft.DropdownOption(key="Выплатить", text="Выплатить"),
            ],
            border={
                ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                    border_radius=14,
                    side=ft.BorderSide(color=COLORS["borderside_texfield_default"]),
                ),
                ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                    border_radius=14,
                    side=ft.BorderSide(width=2, color=COLORS["borderside_texfield_focused"]),
                ),
            },
            filled=True,
            fill_color=COLORS["fill_dropdown"],
            bgcolor=COLORS["bg_dropdown"],
            
        )

        self.acct = ft.Dropdown(
            width=160,
            label="Счёт",
            key = "acct_dropdown",
            border={
                ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                    border_radius=14,
                    side=ft.BorderSide(color=COLORS["borderside_texfield_default"]),
                ),
                ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                    border_radius=14,
                    side=ft.BorderSide(width=2, color=COLORS["borderside_texfield_focused"]),
                ),
            },
            filled=True,
            fill_color=COLORS["fill_dropdown"],
            bgcolor=COLORS["bg_dropdown"],
            
            options=self.get_acct(),

        )
        
        self.today_page = ft.Container(
            expand=True, padding=12,
            alignment=ft.Alignment.CENTER,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_LEFT,
                end=ft.Alignment.BOTTOM_RIGHT,
                colors=COLORS["gradient"],
            ),
            content= ft.Column([
                    ft.Container(
                        padding=ft.Padding.only(top=5, bottom=5),
                        content=ft.Row([self.day, 
                                ft.Container(width=2, height=42, bgcolor=COLORS["vertical_line"]), 
                                ft.Column(controls=[self.month, self.year], spacing=2, tight=True),
                                ft.Container(expand=True),
                                ft.IconButton(icon=ft.Icons.ADD_CIRCLE_OUTLINE_ROUNDED, on_click=balance.add_operation)
                            ],
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=12
                        )
                    ),
                    ft.Container(height=1, bgcolor=COLORS["horizontal_line"]),
                    self.goals,
                    ft.Container(expand=True, content=self.goals_list),  
                ],
                expand=True,
                spacing=0
            )
        )

    def add_goal(self, e):
        self.goal_name.value = ""
        self.goal_amount.value = ""
        self.goal_name.error = None
        self.goal_amount.error = None
        self.acct.value = ""
        self.acct.options = self.get_acct()

        if len(self.acct.options) == 0:
            self.acct.label = ft.Text("Нет доступных счетов", size=13)
            self.acct.disabled = True
        else:
            self.acct.label = "Счёт"
            self.acct.disabled = False

        

        self.goal_name.bgcolor = COLORS["bg_textfield"]
        self.goal_name.color = COLORS["text"]
        self.goal_name.border = ft.OutlineInputBorder(
            border_radius=14,
            side=ft.BorderSide(color=COLORS["borderside_texfield_default"]),
        )

        self.goal_amount.bgcolor = COLORS["bg_textfield"]
        self.goal_amount.color = COLORS["text"]
        self.goal_amount.border = ft.OutlineInputBorder(
            border_radius=14,
            side=ft.BorderSide(color=COLORS["borderside_texfield_default"]),
        )
        form = ft.Container(
            expand=True,
            padding=24,
            border_radius=24,
            bgcolor=COLORS["bg_form"],
            border=ft.Border.all(1, COLORS["border_form"]),
            content=ft.Column([
                ft.Text("Новая цель", size=25, weight=ft.FontWeight.BOLD),
                ft.Text("Заполните данные вашей финансовой цели", size=13, color=COLORS["subtitle"]),
                ft.Column([
                        ft.Row([
                            ft.Container(
                                padding=12,
                                border_radius=60,
                                bgcolor=COLORS["bg_textfield"],
                                border=ft.Border.all(1, COLORS["borderside_texfield_default"]),
                                on_click=self.open_icon_picker,
                                content=self.icon_preview,
                            ),
                            self.goal_name,
                        ]),
                        
                        ft.Row([
                                self.goal_type,
                                ft.Container(expand=True),
                                self.goal_amount,
                                
                            ],
                            alignment=ft.MainAxisAlignment.START,
                            vertical_alignment=ft.CrossAxisAlignment.START
                        ),
                        self.acct,
                    ],
                    spacing=20
                ),
                
                ft.Container(expand=True),
                ft.Row([
                    ft.OutlinedButton("Отмена", on_click=self.cancel_goal, 
                        style=ft.ButtonStyle(
                            color=COLORS["button"],
                            side=ft.BorderSide(color=COLORS["button_borderside"]),
                            shape=ft.RoundedRectangleBorder(radius=12)
                        )
                    ),
                    ft.Container(expand=True),
                    ft.FilledButton("Сохранить", on_click=self.save_goal,
                        style=ft.ButtonStyle(
                            bgcolor=COLORS["bg_button"],
                            color=ft.Colors.WHITE,
                            shape=ft.RoundedRectangleBorder(radius=12),     
                        )
                    )
                ])
            ],
            spacing=14,
            tight=True
            )
        )

        self.page.clean()
        self.page.add(ft.Container(
            expand=True, padding=16, alignment=ft.Alignment.CENTER,
            bgcolor=COLORS["bg"],
            content=ft.AnimatedSwitcher(
                    content=form,
                    duration=350,
                    switch_in_curve=ft.AnimationCurve.EASE_OUT_CUBIC,
                    transition=ft.AnimatedSwitcherTransition.FADE,
                )
            )
        )
        self.page.update()
        
    def cancel_goal(self, e):
        self.page.clean()
        self.page.add(self.today_page)
        self.page.update()

    def init_db(self):
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS goals
                        (id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        amount REAL NOT NULL,
                        type TEXT NOT NULL,
                        acct_id REAL NOT NULL,
                        icon TEXT NOT NULL DEFAULT 'house')''')
        db.commit()
        db.close()

    def save_goal(self, e):
        name = (self.goal_name.value or "").strip()
        amount_text = (self.goal_amount.value or "").strip().replace(",", ".")

        if not name:
            self.goal_name.error = "Введите название цели"
            self.page.update()
            return

        try:
            amount = float(amount_text)
            if not amount:
                raise ValueError
        except ValueError:
            self.goal_amount.error = "Введите число"
            self.page.update()
            return

        if not self.acct.value:
            self.page.show_dialog(shad.Dialog(
                modal=True,
                title="Выберите счёт",
                content=ft.Container(
                    width=150,
                    height=10,
                ),
                actions=[
                    shad.Button(
                        "Закрыть",
                        variant=shad.ButtonVariant.OUTLINE,
                        on_click=lambda e: self.page.pop_dialog(),
                    )
                ]
            ))
            return 
        
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()

        cursor.execute("INSERT INTO goals (name, amount, type, acct_id, icon) VALUES (?, ?, ?, ?, ?)",
                        (name, amount, self.goal_type.value, int(self.acct.value), self.selected_icon_key))

        db.commit()
        db.close()

        self.add_goal_to_list()
        self.goal_name.value = ""
        self.goal_amount.value = ""
        self.goal_name.error = None
        self.goal_amount.error = None
        

        self.page.clean()
        self.page.add(self.today_page)
        self.page.update()

    def add_goal_to_list(self):
        self.goals_list.controls.clear()
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()

        cursor.execute("SELECT id, name, amount, type, acct_id, icon FROM goals ORDER BY id DESC")
        goals = cursor.fetchall()

        for goal_id, name, amount, goal_type, acct_id, icon_key in goals:
            type_color = ft.Colors.GREEN if goal_type == "Накопить" else ft.Colors.RED
            icon = self.icon_by_key(self.goals_icons).get(icon_key, ft.Icons.PAYMENTS)
            balance = self.get_balance_acct(acct_id)
            self.goals_list.controls.append(
                ft.Container(
                    on_click=lambda e, gid=goal_id, n=name, a=amount, t=goal_type, aid=acct_id, i=icon_key, col=type_color:
                        self.open_goal(gid, n, a, t, aid, i, col),
                    content=ft.Row([
                            ft.Icon(icon),
                            ft.Text(name, size=16),
                            ft.Container(expand=True),
                            ft.Row([
                                    ft.Text(f"{amount:.2f}", size=16, color=type_color),
                                    ft.Icon(get_currencies(), size=16, color=type_color)
                                ],
                                spacing=0
                            ),               
                            ft.ProgressRing(self.progress(balance, amount), color=type_color, width=16, height=16, stroke_width=2),
                            ft.Container(width=10),
                        ],
                        alignment=ft.MainAxisAlignment.START,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10
                    )
                )
            )
        db.commit()
        db.close() 
    
    def get_acct(self) -> list[ft.DropdownOption]:
        accts_list = []

        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        cursor.execute('SELECT id, name, balance, icon FROM accts ORDER BY id DESC')
        accts = cursor.fetchall()
        db.commit()
        db.close()

        for acct_id, name, amount, icon_key in accts:
            icon = self.icon_by_key(self.accts_icon).get(icon_key, ft.Icons.PAYMENTS)
            accts_list.append(
                {"name": name, "icon": icon, "id": acct_id}
            )  

        return [
            ft.DropdownOption(key=str(acct["id"]), text=acct["name"], leading_icon=acct["icon"])
            for acct in accts_list
        ]
    
    def open_goal(self, goal_id, name, amount, goal_type, acct_id,  icon_key, color):
        icon = self.icon_by_key(self.goals_icons).get(icon_key, ft.Icons.PAYMENTS)
        balance = self.get_balance_acct(acct_id)
        self.page.show_dialog(
            shad.Dialog(
                title=ft.Container(
                width=300,
                alignment=ft.Alignment.TOP_LEFT,
                content=ft.Row([
                            ft.Icon(icon),
                            ft.Text(name),
                        ],
                        alignment=ft.MainAxisAlignment.START,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                    )
                ),
                content=ft.Container(
                    width=300,
                    height=220,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column([
                            ft.Container(expand=True),
                            ft.ProgressRing(
                                value=self.progress(balance, amount), 
                                color="#018D37", 
                                bgcolor=ft.Colors.GREEN_100,
                                width=100,
                                height=100,
                            ),
                            
                            ft.Row([
                                    ft.Text(f"{int(balance)}/{int(amount)}", size=16, weight=ft.FontWeight.BOLD, color=color),
                                    ft.Icon(get_currencies(), size=16, color=color)
                                ],
                                spacing=0,
                                alignment=ft.MainAxisAlignment.CENTER,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER
                            ),
                            ft.Container(expand=True),
                            ft.Row([
                                    ft.Container(expand=True),
                                    shad.Button(
                                        "Удалить",
                                        variant=shad.ButtonVariant.DESTRUCTIVE,
                                        bgcolor=ft.Colors.RED,
                                        on_click=lambda e, gid=goal_id:
                                            self.delete_goal(gid),
                                    ),
                                    shad.Button(
                                        "Закрыть",
                                        variant=shad.ButtonVariant.OUTLINE,
                                        on_click=lambda e: self.page.pop_dialog(),
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.CENTER,
                                spacing=8,
                            ),                       
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=16,    
                    ),
                ),         
            )
        )

    def delete_goal(self, goal_id):
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        cursor.execute("DELETE FROM goals WHERE id = ?",
                        (goal_id,),)
        db.commit()
        db.close()
        self.page.pop_dialog()
        self.add_goal_to_list()
        self.page.update()

    def open_icon_picker(self, e):
        options = self.goals_icons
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
                        COLORS["borderside_texfield_focused"] if key == self.selected_icon_key else COLORS["borderside_texfield_default"]
                    ),
                    on_click=lambda e, k=key, i=icon, text=label:
                        self.select_icon(k, i, text),
                    content=ft.Column([
                            ft.Icon(icon, size=24, color=COLORS["icon_preview"]),
                            ft.Text(label, size=10, color=COLORS["icon_preview"])
                        ],
                        spacing=4,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        alignment=ft.MainAxisAlignment.CENTER
                    )
                )
            )
        dialog = shad.Dialog(
                modal=True,
                title="Выберите иконку",
                description="Нажмите на нужную категорию",
                content=ft.Container(
                    width=380,
                    height=420,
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
        self.selected_icon_key = key
        self.icon_preview.icon = icon
        self.page.pop_dialog()
        self.page.update()

    def icon_by_key(self, options):
        return {
            key: icon
            for key, (label, icon) in options.items()
        }

    def progress(self, balance, amount):
        percent = balance / amount
        if percent > 1:
            percent = 1
        return percent

    def get_balance_acct(self, acct_id):
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        balance = cursor.execute("SELECT balance FROM accts WHERE id = ?",
                        (acct_id,),).fetchone()[0]
        db.commit()
        db.close()
        return balance 

    def update_goals(self):
        self.add_goal_to_list()

    def build(self): 
        return self.today_page