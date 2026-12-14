import flet as ft
import flet_charts as fch
import sqlite3 
from datetime import datetime, timedelta
from colors import COLORS


class Graphics:
    def __init__(self):
        self.start_date = None
        self.end_date = None
        self.acct = None

        self.chart = fch.BarChart(
                expand=True,
                interactive=True,
                horizontal_grid_lines=fch.ChartGridLines(
                    color=COLORS["horizontal_line"], width=1, dash_pattern=[3, 3]
                ),
                left_axis=fch.ChartAxis(label_size=40, title=ft.Text("Сумма"), title_size=40),
                
            )
        
        self.graphics = ft.Container(
            expand=True,
            padding=24, 
            border_radius=24,
            bgcolor=COLORS["bg_form"],
            border=ft.Border.all(1, COLORS["border_form"]),
            content=ft.Column([
                ft.Container(height=30),
                ft.Row([
                        self.chart
                    ],
                    expand=True,
                    scroll=ft.ScrollMode.AUTO
                )
            ])
        )

    def change_date(self, start, end):
        self.start_date = start
        self.end_date = end

        


    def change_acct(self, key):
        self.acct = int(key) if key else None
        

    def create_chart(self, operation):
        start_day = self.start_date.date() if isinstance(self.start_date, datetime) else self.start_date
        end_day = self.end_date.date() if isinstance(self.end_date, datetime) else self.end_date

        db = sqlite3.connect('moneychecker.db')
        cursor = db.cursor()
        cursor.execute("""SELECT date(date) AS day, SUM(amount) FROM operation WHERE type = ? AND acct_id = ? AND date(date) BETWEEN date(?) AND date(?) GROUP BY day ORDER BY day""",
                        (operation, self.acct, self.start_date.date().isoformat(), self.end_date.date().isoformat()),)
        operations = dict(cursor.fetchall())
        db.close()
        days = [start_day + timedelta(days=i) for i in range((end_day - start_day).days + 1)]
        self.chart.width = max(800, len(days) * 45)

        self.chart.groups = [
            fch.BarChartGroup(
                x=i,
                rods=[
                    fch.BarChartRod(
                        from_y=0,
                        to_y=float(operations.get(day.isoformat(), 0) or 0),
                        width=14,
                        color=ft.Colors.BLUE,
                    )
                ],
            )
            for i, day in enumerate(days)
        ]
        self.chart.bottom_axis = fch.ChartAxis(
            
            labels=[
                fch.ChartAxisLabel(
                    value=i,
                    label=ft.Text(day.strftime("%d.%m")),
                )
                for i, day in enumerate(days)
            ]
        )

        self.graphics.visible = True
        self.chart.update()
        self.graphics.update()
    
    def build(self):
        return self.graphics