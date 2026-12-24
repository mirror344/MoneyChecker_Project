# **MoneyChecker**
**MoneyChecker** — приложение для учёта личных финансов, предназначенное для контроля доходов и расходов, анализа финансового состояния и планирования бюджета.

## Автор
**mirror344**


## Основные возможности
 - Учёт доходов и расходов
 - Контроль баланса
 - Просмотр финансовых операций по датам.
 - Просмотр статистики 
 - Управление финансами 


## Скачать установщик Windows
[MoneyChecker v1.0.1](https://github.com/mirror344/MoneyChecker_Project/releases/tag/v1.0.1)

## Структура проекта
```
MoneyChecker_Project/
|
|— assets/
|
|— client/
|   |— main.py
|   |—acctPage.py
|   |—balancePage.py
|   |—colors.py
|   |—currencies.py
|   |—graphics.py
|   |—morePage.py
|   |—reportsForm.py
|   |—reportsPage.py
|   |—todayPage.py
|
|—.gitignore
|
|—README.md
```


## Версии
- `Python 3.12.3`
- `pip 24.0`
- `flet 1.1.4`
- `flet-shadcn-ui 1.1.4`
- `flet-charts 1.1.4`


## Запуск проекта
1. **Клонирование проекта**: `git clone <url>`
2. **Переход в директорию проекта:** `cd MoneyChecker_Project`
3. **Создание виртуального окружения:** Windows `python -m venv .venv`, Linux/macOS `python3 -m venv .venv`
4. **Активация виртуального окружения:** Windows `.venv\Scripts\activate`, Linux/macOS `source .venv/bin/activate`
5. **Установка бибилиотек:** Flet `pip install flet`, Shadcn `pip install flet-shadcn-ui`, Charts `pip install flet-charts`
6. **Запуск:** `flet run -d client/main.py`


## Скриношоты
![Страница Сегодня](img/today_page.png)
![Добавление цели](img/goal_add.png)
![Цель](img/goal.png)
![Страница Баланс](img/balance_page.png)
![Добавление операции](img/operation_add.png)
![Страница Счета](img/acct_page.png)
![Счет](img/acct.png)
![Страница Отчетов](img/reports_page.png)
![График](img/report.png)
![Страница Еще](img/more_page.png)
![Выбор иконок](img/icons_selections.png)
![Выбор даты](img/date_picker.png)


## Лицензия
Проект является полностью свободным. Его исходный код открыт для просмотра использования, изменения и распространения. 
