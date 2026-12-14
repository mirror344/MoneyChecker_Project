import flet as ft
import flet_shadcn_ui as shad 
from reportsForm import ReportsForm
from colors import COLORS
class ReportsPage:
    def __init__(self, page, accts):
        self.page = page
        self.accts = accts
        self.reports_form = ReportsForm(self.page, self.accts)

        self.gain_reports = ft.Column([
                ft.Row([
                    ft.Text("Доходы", size=16),
                    ft.Container(expand=True),
                    ft.Icon(icon=ft.Icons.CHEVRON_RIGHT)
                ]),
                ft.Container(height=1, bgcolor=COLORS["horizontal_line"])
            ],
            key="gain",
        )
        self.costs_reports = ft.Column([
                ft.Row([
                    ft.Text("Расходы", size=16),
                    ft.Container(expand=True),
                    ft.Icon(icon=ft.Icons.CHEVRON_RIGHT)
                ]),
                ft.Container(height=1, bgcolor=COLORS["horizontal_line"])
            ],
            key="costs"
        )
        # self.balance_reports = ft.Column([
        #         ft.Row([
        #             ft.Text("Баланс", size=16),
        #             ft.Container(expand=True),
        #             ft.Icon(icon=ft.Icons.CHEVRON_RIGHT)
        #         ]),
        #         ft.Container(height=1, bgcolor=COLORS["horizontal_line"])
        #     ],
        #     key="balance"
        # )
        

        self.reports_page = ft.Container(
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
                        content=ft.Text("Отчеты", size=18, weight=ft.FontWeight.BOLD),
                    ),
                    ft.Container(height=1, bgcolor=COLORS["horizontal_line"]),
                    ft.Container(
                        on_click=lambda e, key = self.gain_reports.key:
                            self.open_reports(key),
                        content=self.gain_reports
                    ),
                    ft.Container(
                        on_click=lambda e, key = self.costs_reports.key:
                            self.open_reports(key),
                        content=self.costs_reports
                    ),
                    # ft.Container(
                    #     on_click=lambda e, key = self.balance_reports.key:
                    #         self.open_reports(key),
                    #     content=self.balance_reports
                    # )
                    
            ])
        )

    def open_reports(self, key):
        self.page.clean()

        self.page.add(ft.Container(
            expand=True, padding=16, alignment=ft.Alignment.CENTER,
            bgcolor=COLORS["bg"],
            content=ft.AnimatedSwitcher(
                    content=self.reports_form.build(key),
                    duration=350,
                    switch_in_curve=ft.AnimationCurve.EASE_OUT_CUBIC,
                    transition=ft.AnimatedSwitcherTransition.FADE,
                )
            )
        )
        self.page.update()


    def build(self):
        self.reports_form.update_accts()
        self.reports_form.reset()
        return self.reports_page
