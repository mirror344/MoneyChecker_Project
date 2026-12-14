import flet as ft
import sqlite3
import flet_shadcn_ui as shad
from datetime import datetime, timedelta
from colors import COLORS
from currencies import get_currencies

class BalancePage:
    def __init__(self, page, accts):        
        self.page = page
        self.current_date = datetime.now()
        self.init_db()
        self.on_balance_changed = None
        self.is_change = False
        self.page.bgcolor = COLORS["bg"]

        self.accts = accts
        self.accts_icon = accts.get_icons()

        self.gain_icons = {
            "salary": ("Зарплата", ft.Icons.WORK),
            "gift": ("Подарок", ft.Icons.CARD_GIFTCARD),
            "investment": ("Инвестиции", ft.Icons.TRENDING_UP),
            "sale": ("Продажа", ft.Icons.SELL),
            "other_gain": ("Другое", ft.Icons.ATTACH_MONEY),
        }

        self.costs_icons = {
            "products": ("Продукты", ft.Icons.LOCAL_GROCERY_STORE),
            "restaurants": ("Кафе", ft.Icons.RESTAURANT),
            "home": ("Жильё", ft.Icons.HOME),
            "utilities": ("Коммунальные", ft.Icons.BOLT),
            "transport": ("Транспорт", ft.Icons.DIRECTIONS_CAR),
            "fuel": ("Топливо", ft.Icons.LOCAL_GAS_STATION),
            "shopping": ("Покупки", ft.Icons.SHOPPING_BAG),
            "health": ("Здоровье", ft.Icons.MEDICAL_SERVICES),
            "education": ("Образование", ft.Icons.SCHOOL),
            "phone": ("Телефон", ft.Icons.PHONE_ANDROID),
            "entertainment": ("Развлечения", ft.Icons.MOVIE),
            "travel": ("Путешествия", ft.Icons.FLIGHT),
            "sport": ("Спорт", ft.Icons.FITNESS_CENTER),
            "pets": ("Питомцы", ft.Icons.PETS),
            "other_costs": ("Другое", ft.Icons.RECEIPT_LONG),
        }


        self.selected_icon_key = "salary"
        self.icon_preview = ft.Icon(ft.Icons.WORK, size=24, color=COLORS["icon_preview"])
        

        self.balance_head = ft.Row([
                ft.OutlinedButton("Добавить",
                    on_click=self.add_operation,
                    
                    style=ft.ButtonStyle(
                        color=COLORS["button"],
                        side=ft.BorderSide(color=COLORS["button_borderside"]),
                        shape=ft.RoundedRectangleBorder(radius=12),
                        padding=ft.Padding.symmetric(horizontal=18, vertical=14)),
                       
                    ),
                ft.Container(expand=True),
                ft.Text("Баланс", size=18, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                ft.OutlinedButton("Изменить",
                    style=ft.ButtonStyle(
                        color=COLORS["button"],
                        side=ft.BorderSide(color=COLORS["button_borderside"]),
                        shape=ft.RoundedRectangleBorder(radius=12),
                        padding=ft.Padding.symmetric(horizontal=18, vertical=14)),
                    on_click=self.change
                    )
            ],
            alignment=ft.MainAxisAlignment.START,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        self.percent_gain = 0
                
        self.gain_bar=ft.ProgressBar(value=self.percent_gain,                  
                    bar_height=20,
                    color="#018D37",
                    bgcolor=ft.Colors.GREEN_100,
                    border_radius=8,
                    track_gap=0,
                    semantics_label="Доходы",
                    semantics_value=65)

        self.percent_costs = 0
        self.costs_bar=ft.ProgressBar(value=self.percent_costs,
                    bar_height=20,
                    color=ft.Colors.RED,
                    bgcolor=ft.Colors.RED_100,
                    border_radius=8,
                    track_gap=0,
                    semantics_label="Раходы",
                    semantics_value=65)
            
        self.sum_gain = 0
        self.gain_total_text = ft.Text(f"{self.sum_gain}", size=16)
        self.gain_total_icon = ft.Icon(get_currencies(), size=16)

        self.gain = ft.Column([
                ft.Row([
                        ft.Text("Доходы", size=16),
                        ft.Container(expand=True),
                        ft.Row([
                                self.gain_total_text,
                                self.gain_total_icon
                            ],
                            spacing=0
                        )
                    ],
                    alignment=ft.Alignment.CENTER_LEFT 
                ),
                ft.Container(height=1, bgcolor=COLORS["horizontal_line"]),
            ],
            spacing=5,      
        )

        self.sum_costs = 0
        self.costs_total_text = ft.Text(f"{self.sum_costs} ₽", size=16)
        self.costs_total_icon = ft.Icon(get_currencies(), size=16)
        self.costs = ft.Column([
                ft.Row([
                        ft.Text("Расходы", size=16),
                        ft.Container(expand=True),
                        ft.Row([
                                self.costs_total_text,
                                self.costs_total_icon
                            ],
                            spacing=0
                        )                    
                    ],
                    alignment=ft.Alignment.CENTER_LEFT
                ),
                ft.Container(height=1, bgcolor=COLORS["horizontal_line"]),
            ],
            spacing=5,
        )


        self.operation_name = ft.TextField(
            hint_text="Название", expand=True, 
            border={
                ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                    border_radius=14,
                    side=ft.BorderSide(width=2, color=COLORS["borderside_texfield_default"]),
                ),
                ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                    border_radius=14,
                    side=ft.BorderSide(width=2, color=COLORS["borderside_texfield_focused"])
                )
            },
            filled=True
        )


        self.operation_amount = ft.TextField(
            hint_text="0.00", width=100,
            input_filter=ft.InputFilter(regex_string=r"^\d*([.,]\d*)?$", allow=True),
            text_align=ft.TextAlign.RIGHT, 
            keyboard_type=ft.KeyboardType.NUMBER,
            border={
                ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                    border_radius=14,
                    side=ft.BorderSide(width=2, color=COLORS["borderside_texfield_default"]),
                ),
                ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                    border_radius=14,
                    side=ft.BorderSide(width=2, color=COLORS["borderside_texfield_focused"]),
                ),
            },
            
            filled=True
        )

        self.operation_type = ft.Dropdown(
            width=160,
            label="Цель",
            value="Доход",
            options=[
                ft.DropdownOption(key="Доход", text="Доход"),
                ft.DropdownOption(key="Расход", text="Расход"),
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
            on_select=self.update_icon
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

        
        self.date = shad.Dialog(
            modal=True,
            content=shad.Calendar(
                min_date=datetime(2020, 1, 1),
                max_date=datetime(2030, 12, 31),
                on_change=self.change_date
            ),
            actions=shad.Button(
                "ОК",
                variant=shad.ButtonVariant.OUTLINE,
                on_click=lambda e: self.page.pop_dialog()
            )
        )
        
        self.calendar = ft.OutlinedButton(
            icon=ft.Icons.CALENDAR_MONTH,
            style=ft.ButtonStyle(
                color=COLORS["button"],
                side=ft.BorderSide(color=COLORS["button_borderside"]),
                shape=ft.RoundedRectangleBorder(radius=12)
            ),
            on_click=lambda _: page.show_dialog(self.date),                    
        )
        self.calendar_text = ft.Text(
            self.current_date.strftime("%d.%m.%Y"), 
            size=13
        )

        self.saved_date = datetime.now()


        self.gain_list = ft.ListView(
            spacing=12, expand=True, 
            padding=ft.Padding.only(bottom=16)
        )

        self.costs_list = ft.ListView(
            spacing=12, expand=True, 
            padding=ft.Padding.only(bottom=16)
        )
        self.add_operation_to_list()


        self.balance_page = ft.Container(
            expand=True, padding=12,
            alignment=ft.Alignment.CENTER,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_LEFT,
                end=ft.Alignment.BOTTOM_RIGHT,
                colors=COLORS["gradient"]
            ),
            content=ft.Column([
                    ft.Container(
                        padding=ft.Padding.only(top=5, bottom=5),
                        content=self.balance_head,
                    ),
                    ft.Container(height=1, bgcolor=COLORS["horizontal_line"]),        
                    self.gain_bar,
                    self.costs_bar,
                    ft.Container(),
                    self.gain,
                    self.gain_list,
                    self.costs,
                    self.costs_list
                            
                ],
                expand=True,
                spacing=10
            ),
            on_click=self.close_change_mode
        )

    def add_operation(self, e):
        self.operation_name.value = ""
        self.operation_amount.value = ""
        self.operation_name.error = None
        self.operation_amount.error = None
        self.acct.value = ""
        self.acct.options = self.get_acct()
        
        if len(self.acct.options) == 0:
            self.acct.label = ft.Text("Нет доступных счетов", size=13)
            self.acct.disabled = True
        else:
            self.acct.label = "Счёт"
            self.acct.disabled = False

        self.operation_name.bgcolor = COLORS["bg_textfield"]
        self.operation_name.color = COLORS["text"]
        self.operation_name.border = ft.OutlineInputBorder(
            border_radius=14,
            side=ft.BorderSide(color=COLORS["borderside_texfield_default"])
        )

        self.operation_amount.bgcolor = COLORS["bg_textfield"]
        self.operation_amount.color = COLORS["text"]
        self.operation_amount.border = ft.OutlineInputBorder(
            border_radius=14,
            side=ft.BorderSide(color=COLORS["borderside_texfield_default"])
        )

        form = ft.Container(
            expand=True, padding=24,
            border_radius=24, 
            bgcolor=COLORS["bg_form"],
            border=ft.Border.all(1, COLORS["border_form"]),
            content=ft.Column([
                ft.Text("Новая операция", size=25, weight=ft.FontWeight.BOLD),
                ft.Text("Заполните данные операции", size=13, color=COLORS["subtitle"]),
                ft.Column([
                        ft.Row([
                            ft.Container(
                                padding=12,
                                border_radius=60,
                                bgcolor=COLORS["bg_textfield"],
                                border=ft.Border.all(1, COLORS["icon_container"]),
                                on_click=self.open_icon_picker,
                                content=self.icon_preview,
                            ),
                            self.operation_name,
                        ]),
                        ft.Row([
                                self.operation_type,
                                ft.Container(expand=True),
                                self.operation_amount,
                            ],
                            alignment=ft.MainAxisAlignment.START,
                            vertical_alignment=ft.CrossAxisAlignment.START        
                        ),
                        ft.Row([
                                self.acct,
                                ft.Container(expand=True),
                                ft.Column([
                                        self.calendar_text,
                                        self.calendar,
                                    ],
                                    spacing=5,
                                )
                                
                            ],
                            alignment=ft.MainAxisAlignment.START,
                            vertical_alignment=ft.CrossAxisAlignment.START
                        )
                    ],
                    spacing=20,
                ),

                ft.Container(expand=True),
                ft.Row([
                    ft.OutlinedButton("Отмена", on_click=self.cancel_operation, 
                        style=ft.ButtonStyle(
                            color=COLORS["button"],
                            side=ft.BorderSide(color=COLORS["button_borderside"]),
                            shape=ft.RoundedRectangleBorder(radius=12)
                        )
                    ),
                    ft.Container(expand=True),
                    ft.FilledButton("Сохранить", on_click=self.save_operation,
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

    def change_date(self, e):
        if e.control.value:
            e.control.value += timedelta(hours=12)
            self.calendar_text.value = e.control.value.strftime("%d.%m.%Y")
            self.saved_date = e.control.value
            self.page.update()

        
    def cancel_operation(self, e):
        self.page.clean()
        self.page.add(self.balance_page)
        self.page.navigation_bar.selected_index = 1
        self.page.update()

    def init_db(self):
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS operation
                        (id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        amount REAL NOT NULL,
                        type TEXT NOT NULL,
                        date TEXT NOT NULL,
                        acct_id REAL NOT NULL,
                        icon TEXT NOT NULL DEFAULT 'salary')''')
        db.commit()
        db.close()

    def save_operation(self, e):
        name = (self.operation_name.value or "").strip()
        amount_text = (self.operation_amount.value or "").strip().replace(",", ".")

        if not name:
            self.operation_name.error = "Введите название"
            self.page.update()
            return
        
        try:
            amount = float(amount_text)
            if not amount:
                raise ValueError
        except ValueError:
            self.operation_amount.error = "Введите число"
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
        
        if self.operation_type.value == "Доход":
            self.sum_gain += int(amount_text)
            self.gain_total_text.value = f"{self.sum_gain}"
        else:
            self.sum_costs += int(amount_text)
            self.costs_total_text.value = f"{self.sum_costs}"

        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()

        cursor.execute("INSERT INTO operation (name, amount, type, date, acct_id, icon) VALUES (?, ?, ?, ?, ?, ?)",
                        (name, amount, self.operation_type.value, self.saved_date, int(self.acct.value), self.selected_icon_key))
        db.commit()
        db.close()

        self.update_balance_acct(amount, self.operation_type.value, int(self.acct.value))

        if self.on_balance_changed:
            self.on_balance_changed()

        self.add_operation_to_list()
        self.operation_name.value = ""
        self.operation_amount.value = ""
        self.operation_name.error = None
        self.operation_amount.error = None

        self.page.clean()
        self.page.add(self.balance_page)
        self.page.update()
        
        

    def change(self, e):
        if self.is_change:
            return
        self.is_change = True

        for row in self.gain_list.controls + self.costs_list.controls:
            operation_id = row.data
            row.controls.append(ft.Container(
                    width=70, 
                    alignment=ft.Alignment.CENTER,
                    content=ft.FilledButton(
                        icon=ft.Icons.DELETE,
                        style=ft.ButtonStyle(
                            bgcolor="#BF3333",
                            color=ft.Colors.WHITE,
                            shape=ft.RoundedRectangleBorder(radius=12),     
                        ),
                        on_click=lambda e, op_id=operation_id:
                            self.delete_operation(e, op_id),
                    ),           
                )
            )

            self.page.update()


    def close_change_mode(self, e):
        if self.is_change:
            self.is_change = False
            self.add_operation_to_list()
            self.page.update()
    
    def add_operation_to_list(self):
        self.gain_list.controls.clear()
        self.costs_list.controls.clear()
        self.sum_gain = 0
        self.sum_costs = 0
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()

        cursor.execute("SELECT id, name, amount, type, date, acct_id, icon FROM operation ORDER BY id DESC")
        operations = cursor.fetchall()

        for operation_id, name, amount, operation_type, date, acct_id, icon_key in operations:
            try:
                display_date = datetime.fromisoformat(str(date)).strftime("%d.%m.%Y")
            except ValueError:
                try:
                    display_date = datetime.strptime(str(date), "%d.%m.%Y").strftime("%d.%m.%Y")
                except ValueError:
                    display_date = str(date)
            
            if operation_type == "Доход":
                self.sum_gain += int(amount)
                icon = self.icon_by_key(self.gain_icons).get(icon_key, ft.Icons.PAYMENTS)
                self.gain_list.controls.append(
                    ft.Row([
                            ft.Icon(icon),
                            ft.Column([
                                    ft.Text(name, size=13),
                                    ft.Text(display_date, size=13)
                                ],
                                spacing=1
                            ),
                            ft.Container(expand=True),
                            ft.Row([
                                    ft.Text(f"{amount:.2f}", size=16),
                                    ft.Icon(get_currencies(), size=16)
                                ],
                                spacing=0
                            )
                            
                        ],
                        data=operation_id,
                        alignment=ft.MainAxisAlignment.START,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10
                    )
                )
            else:
                self.sum_costs += int(amount)
                icon = self.icon_by_key(self.costs_icons).get(icon_key, ft.Icons.PAYMENTS)
                self.costs_list.controls.append(
                    ft.Row([
                            ft.Icon(icon),
                            ft.Column([
                                    ft.Text(name, size=13),
                                    ft.Text(display_date, size=13)
                                ],
                                spacing=1
                            ),
                            ft.Container(expand=True),
                            ft.Row([
                                    ft.Text(f"{amount:.2f}", size=16),
                                    ft.Icon(get_currencies(), size=16)
                                ],
                                spacing=0
                            )
                        ],
                        data=operation_id,
                        alignment=ft.MainAxisAlignment.START,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10
                    )
                )

        self.gain_total_text.value = f"{self.sum_gain}"
        self.costs_total_text.value = f"{self.sum_costs}"
        self.bar_change()
        db.commit()
        db.close()

    def delete_operation(self, e, operation_id):
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        row = cursor.execute("SELECT amount, type, acct_id FROM operation WHERE id = ?",
                                (operation_id,),).fetchone()
        amount, type, acct_id = -row[0], row[1], row[2]
        self.update_balance_acct(amount, type, acct_id)
        cursor.execute("DELETE FROM operation WHERE id = ?",
                        (operation_id,),)
        db.commit()
        db.close()
        if self.on_balance_changed:
            self.on_balance_changed()
        self.is_change = False
        self.add_operation_to_list()
        self.page.update()

    def bar_change(self):
        total = max(self.sum_gain, self.sum_costs)

        if total == 0:
            self.percent_gain = 0
            self.percent_costs = 0
        else:
            self.percent_gain = self.sum_gain / total
            self.percent_costs = self.sum_costs / total

        self.gain_bar.value = self.percent_gain
        self.costs_bar.value = self.percent_costs
            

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

    def open_icon_picker(self, e):
        if self.operation_type.value == "Доход":
            options = self.gain_icons
        else:
            options = self.costs_icons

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
        self.selected_icon_key = key
        self.icon_preview.icon = icon
        self.page.pop_dialog()
        self.page.update()

    def icon_by_key(self, options):
        return {
            key: icon
            for key, (label, icon) in options.items()
        }

    def update_icon(self):
        icons = (self.gain_icons if self.operation_type.value == "Доход" else self.costs_icons)

        first_key = next(iter(icons)) 
        _, first_icon = icons[first_key]

        self.selected_icon_key = first_key
        self.icon_preview.icon = first_icon
        self.page.update()

    def update_balance_acct(self, amount, operation_type, acct_id):
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        delta = amount if operation_type == "Доход" else -amount
        cursor.execute(
            "UPDATE accts SET balance = balance + ? WHERE id = ?",
            (delta, acct_id),
        )
        db.commit()
        db.close()

        
         
    def build(self):
        return self.balance_page
