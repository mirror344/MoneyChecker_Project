import flet as ft
import flet_shadcn_ui as shad
import sqlite3
from colors import COLORS
from currencies import get_currencies

class AcctPage:
    def __init__(self, page):
        self.page = page
        self.init_db()
        self.page.bgcolor=COLORS["bg"]

        self.del_acct_btn = shad.Button(
            "Удалить",
            variant=shad.ButtonVariant.DESTRUCTIVE,
            bgcolor=ft.Colors.RED,
        )

        self.acct_icons = {
            "cash": ("Наличные", ft.Icons.ATTACH_MONEY),
            "card": ("Банковская карта", ft.Icons.CREDIT_CARD_OUTLINED),
            "acct": ("Банковский счёт", ft.Icons.ACCOUNT_BALANCE_OUTLINED),
            "wallet": ("Электронный кошелёк", ft.Icons.ACCOUNT_BALANCE_WALLET_OUTLINED),
            "saving": ("Накопления", ft.Icons.SAVINGS_OUTLINED),
            "investment": ("Инвестиции", ft.Icons.TRENDING_UP),
            "account": ("Валютный счёт", ft.Icons.CURRENCY_EXCHANGE),
        }

        self.icon_by_key = {
            key: icon 
            for key, (label, icon) in self.acct_icons.items()
        }

        self.selected_icon_key = "cash"
        self.icon_preview = ft.Icon(ft.Icons.ATTACH_MONEY, size=24, color=COLORS["icon_preview"])

        self.balance_sum = 0
        self.balance_sum_text = ft.Text(f"{self.balance_sum:.2f}", size=32, weight=ft.FontWeight.BOLD)
        self.balance_sum_icon = ft.Icon(get_currencies(), size=32)

        self.acct_name = ft.TextField(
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

        self.balance = ft.TextField(
            hint_text="0.00", width=100,
            input_filter=ft.InputFilter(regex_string=r"^\d*([.,]\d*)?$", allow=True),
            text_align=ft.TextAlign.RIGHT,
            keyboard_type=ft.KeyboardType.NUMBER,
            border={
                ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                    border_radius=14,
                    side=ft.BorderSide(width=2, color=COLORS["borderside_texfield_default"])
                ),
                ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                    border_radius=14, 
                    side=ft.BorderSide(width=2, color=COLORS["borderside_texfield_focused"])
                )
            },
            filled=True
        )

        self.balance_card = ft.Container(
            height=130,
            padding=8,
            border=ft.Border.all(1, COLORS["border_panel"]),
            border_radius=9,
            shadow=ft.BoxShadow(
                blur_radius=5,
                color="#00000093",
                offset=ft.Offset(0, 1),
            ),
            
            content=ft.Column([
                ft.Row([
                    ft.Text("Общий баланс", size=18, weight=ft.FontWeight.BOLD),
                    ft.Container(expand=True),
                    ft.IconButton(ft.Icons.ADD, on_click=self.add_acct)
                ]),
                ft.Row([
                        self.balance_sum_text,
                        self.balance_sum_icon
                    ],
                    spacing=0
                )
                
            ])
            

        )

        self.acct_list=ft.ListView(
            spacing=12, expand=True,
            padding=ft.Padding.only(bottom=16)
        )
        self.add_acct_to_list()

        self.acct_page = ft.Container(
            expand=True, padding=12,
            alignment=ft.Alignment.CENTER,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_LEFT,
                end=ft.Alignment.BOTTOM_RIGHT,
                colors=COLORS["gradient"]
            ),
            content=ft.Column([
                    self.balance_card,
                    self.acct_list
                ],
                expand=True,
                spacing=10
            )
        )

    def add_acct(self, e):
        self.acct_name.value = ""
        self.balance.value = ""
        self.acct_name.error = None
        self.balance.error = None

        self.acct_name.bgcolor = COLORS["bg_textfield"]
        self.acct_name.border = ft.OutlineInputBorder(
            border_radius=14,
            side=ft.BorderSide(color=COLORS["borderside_texfield_default"])
        )

        self.balance.bgcolor = COLORS["bg_textfield"]
        self.balance.border = ft.OutlineInputBorder(
            border_radius=14, 
            side=ft.BorderSide(color=COLORS["bg_textfield"])
        )

        form = ft.Container(
            expand=True, padding=24,
            border_radius=24,
            bgcolor=COLORS["bg_panel"],
            border=ft.Border.all(1, COLORS["border_panel"]),
            content=ft.Column([
                ft.Text("Новый счёт", size=25, weight=ft.FontWeight.BOLD),
                ft.Text("Заполните данные счёта", size=13, color=COLORS["subtitle"]),
                ft.Column([
                        ft.Row([
                            ft.Container(
                                padding=12,
                                border_radius=60,
                                bgcolor=COLORS["bg_textfield"],
                                border=ft.Border.all(1, COLORS["borderside_texfield_default"]),
                                on_click= self.open_icon_picker,
                                content=self.icon_preview,
                            ),
                            self.acct_name,
                        ]),
                        ft.Row([
                                ft.Container(expand=True),
                                self.balance
                            ],
                            alignment=ft.MainAxisAlignment.START,
                            vertical_alignment=ft.CrossAxisAlignment.START
                        )
                    ],
                    spacing=20,
                ),

                ft.Container(expand=True),
                ft.Row([
                    ft.OutlinedButton("Отмена", on_click=self.cancel_acct,
                        style=ft.ButtonStyle(
                            color=COLORS["button"],
                            side=ft.BorderSide(color=COLORS["button_borderside"]),
                            shape=ft.RoundedRectangleBorder(radius=12)
                        )
                    ),
                    ft.Container(expand=True),
                    ft.FilledButton("Сохранить", on_click=self.save_acct,
                        style=ft.ButtonStyle(
                            color=ft.Colors.WHITE,
                            bgcolor=COLORS["bg_button"],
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


    def cancel_acct(self, e):
        self.page.clean()
        self.page.add(self.acct_page)
        self.page.update()

    def init_db(self):
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS accts
                        (id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        balance REAL NOT NULL,
                        icon TEXT NOT NULL DEFAULT 'cash')''')
        db.commit()
        db.close()
    
    
    def save_acct(self, e):
        name = (self.acct_name.value or "").strip()
        amount_text = (self.balance.value or "").strip().replace(",", ".")

        if not name:
            self.acct_name.error = "Введите название"
            self.page.update()
            return

        try:
            amount = float(amount_text)
            if not amount:
                raise ValueError
        except ValueError:
            self.balance.error = "Введите число"
            self.page.update()
            return

        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()

        cursor.execute("INSERT INTO accts (name, balance, icon) VALUES (?, ?, ?)",
                       (name, amount, self.selected_icon_key))

        db.commit()
        db.close()

        self.add_acct_to_list()
        
        self.acct_name.value = ""
        self.balance.value = ""
        self.acct_name.error = None
        self.balance.error = None

        self.page.clean()
        self.page.add(self.acct_page)
        self.page.update()



    def add_acct_to_list(self):
        self.acct_list.controls.clear()
        self.balance_sum = 0
        self.balance_sum_text.value = f"{self.balance_sum:.2f}"
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()

        cursor.execute("SELECT id, name, balance, icon FROM accts ORDER BY id DESC")
        accts = cursor.fetchall()

        for acct_id, name, amount, icon_key in accts:
            icon = self.icon_by_key.get(icon_key, ft.Icons.PAYMENTS)
            self.balance_sum += float(amount)
            self.acct_list.controls.append(
                ft.Container(
                    on_click=lambda e, aid=acct_id, n=name, a=amount, i=icon_key:
                        self.open_acct(aid, n, a, i),
                    content=ft.Column([
                            ft.Row([
                                    ft.Icon(icon),
                                    ft.Text(name, size=16),
                                    ft.Container(expand=True),
                                    ft.Row([
                                            ft.Text(f"{amount:.2f}", size=16),
                                            ft.Icon(get_currencies(), size=16)
                                        ],
                                        spacing=0
                                    )
                                    
                                ],
                                alignment=ft.MainAxisAlignment.START,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=10
                            ),
                            ft.Container(height=1, bgcolor=COLORS["horizontal_line"])
                    ])
                )
            )
        self.balance_sum_text.value = f"{self.balance_sum:.2f}"
        db.commit()
        db.close()

    def open_acct(self, acct_id, name, amount, icon_key):
        icon = self.icon_by_key.get(icon_key, ft.Icons.PAYMENTS)
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        count_operation = cursor.execute("SELECT COUNT(*) FROM operation WHERE acct_id = ?",
                                            (acct_id,),).fetchone()[0]
        count_goals = cursor.execute("SELECT COUNT(*) FROM goals WHERE acct_id = ?",
                                            (acct_id,),).fetchone()[0]
        db.close()

        self.del_acct_btn.disabled = count_operation > 0 or count_goals > 0
        
        self.del_acct_btn.on_click = lambda e, aid=acct_id: self.delete_acct(aid)
        
        self.page.show_dialog(
            shad.Dialog(
                content=ft.Column([
                        ft.Row([
                            ft.Container(
                                padding=12,
                                border_radius=60,
                                bgcolor=COLORS["bg_textfield"],
                                border=ft.Border.all(1, COLORS["borderside_texfield_default"]),
                                content=ft.Icon(icon)
                            ),
                            ft.Column([
                                    ft.Text("Баланс", size=14, color=COLORS["text"], weight=ft.FontWeight.BOLD),
                                    ft.Text(f"{float(amount):.2f}", size=20, color=COLORS["text"], weight=ft.FontWeight.BOLD),
                                ],
                                spacing=0
                            ),
                            ft.Container(expand=True),
                            ft.Icon(get_currencies(), size=18)
                        ]),
                        ft.Container(expand=True),
                        ft.Row([
                                ft.Container(width=50),
                                self.del_acct_btn,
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
                    width=250
                )
            )
        )    
          

    def delete_acct(self, acct_id):
        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()            
        cursor.execute("DELETE FROM accts WHERE id = ?",
                       (acct_id,),)
        db.commit()
        db.close()
        self.page.pop_dialog()
        self.add_acct_to_list()
        self.page.update()

    def open_icon_picker(self, e):
        options = self.acct_icons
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
                            ft.Icon(icon, size=24),
                            ft.Text(label, size=10)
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

    def get_icons(self):
        return self.acct_icons
    
    def build(self):
        self.add_acct_to_list()
        return self.acct_page
