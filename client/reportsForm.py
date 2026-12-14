import flet as ft
from datetime import datetime, timedelta
import locale
import sqlite3
import flet_shadcn_ui as shad
from colors import COLORS
from graphics import Graphics

class ReportsForm:
    def __init__(self, page, accts):
        self.page = page
        self.accts_icon = accts.get_icons()
        

        self.date_text = ft.Container(
            content=ft.Text("__.__.____ - __.__.____", color=COLORS["subtitle"], expand=True),
            on_click=lambda _: self.page.show_dialog(self.date)
        )

        self.graphics = Graphics()
        
        self.date = shad.Dialog(
            modal=True,
            content=shad.DateRangePicker(
                start_value=datetime.now(),
                end_value=datetime.now(),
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
           
        
        

        self.acct = ft.Dropdown(
            width=160,
            label="Счёт",
            key="acct_dropdown",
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
            on_select=lambda e: self.change_acct(self.acct.value)
        )
        self.operation = ""
        self.update_button = ft.IconButton(icon=ft.Icons.UPDATE, disabled=True, on_click=lambda e: self.graphics.create_chart(self.operation))


        self.form_gain = ft.Container(
            expand=True, padding=24,
            border_radius=24,
            bgcolor=COLORS["bg_form"],
            border=ft.Border.all(1, COLORS["border_form"]),
            content=ft.Column([
                ft.Row([
                    self.acct,
                    ft.Container(expand=True),
                    ft.Column([
                            ft.Text("Доход", size=16),
                            self.date_text,
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER
                    ),
                    ft.Container(expand=True),
                    ft.Container(expand=True),
                    self.update_button,
                ]),
                ft.Container(height=1, bgcolor=COLORS["horizontal_line"]),
                self.graphics.build()
            ])
        )       
        self.form_costs = ft.Container(
            expand=True, padding=24,
            border_radius=24,
            bgcolor=COLORS["bg_form"],
            border=ft.Border.all(1, COLORS["border_form"]),
            content=ft.Column([
                ft.Row([
                    self.acct,
                    ft.Container(expand=True),
                    ft.Column([
                            ft.Text("Расход", size=16),
                            self.date_text,
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER
                    ),
                    ft.Container(expand=True),
                    ft.Container(expand=True),
                    self.update_button,
                ]),
                ft.Container(height=1, bgcolor=COLORS["horizontal_line"]),
                self.graphics.build()
            ])
        
        )

        # self.form_balance = ft.Container(
        #     expand=True, padding=24,
        #     border_radius=24,
        #     bgcolor=COLORS["bg_form"],
        #     border=ft.Border.all(1, COLORS["border_form"]),
        #     content=ft.Column([
        #         ft.Row([
        #             self.acct,
        #             ft.Container(expand=True),
        #             ft.Column([
        #                     ft.Text("Баланс", size=16),
        #                     self.date_text,
        #                 ],
        #                 alignment=ft.MainAxisAlignment.CENTER,
        #                 horizontal_alignment=ft.CrossAxisAlignment.CENTER
        #             ),
        #             ft.Container(expand=True),
        #         ]),
        #         ft.Container(height=1, bgcolor=COLORS["horizontal_line"])
        #     ])
        # )

    def change_date(self, e):
        start = e.control.start_value
        end = e.control.end_value
        if start is None:
            self.date_text.content.value = "Выберите период"
        elif end is None:
            self.date_text.content.value = f"{start:%d.%m.%Y} - ..."
        else:
            self.date_text.content.value = f"{start:%d.%m.%Y} - {end:%d.%m.%Y}"
            self.graphics.change_date(start, end)
            self.update_button_disabled()
        
        self.page.update()

    def change_acct(self, key):
        self.graphics.change_acct(key)
        self.update_button_disabled()
        self.page.update


    def reset(self):
        self.acct.value = ""
        self.update_button.disabled = True

        self.date.content.start_value = None
        self.date.content.end_value = None
        self.date_text.content.value = "__.__.____ - __.__.____"

        self.graphics.acct = None
        self.graphics.start_date = None
        self.graphics.end_date = None
        self.graphics.chart.groups = []
        self.graphics.chart.bottom_axis = None
        self.graphics.graphics.visible = False
    
    def icon_by_key(self, options):
        return {
            key: icon
            for key, (label, icon) in options.items()
        }
    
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
        
    def update_accts(self):
        self.acct.options = self.get_acct()
        account_keys = {option.key for option in self.acct.options}
        if self.acct.value not in account_keys:
            self.acct.value = None

    def update_button_disabled(self):
        if self.graphics.acct is not None and self.graphics.start_date is not None and self.graphics.end_date is not None:
            self.update_button.disabled = False

    def build(self, key):
        self.update_accts()
        self.reset()
        if key == "gain":
            self.operation = "Доход"
            return self.form_gain
        if key == "costs":
            self.operation = "Расход"
            return self.form_costs
        # if key == "balance":
        #     return self.form_balance
        else: return
