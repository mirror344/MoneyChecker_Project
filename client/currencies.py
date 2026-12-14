import flet as ft

currencies = {
    "rub" : ("Российский рубль", ft.Icons.CURRENCY_RUBLE_OUTLINED),
    "usd" : ("Доллар США", ft.Icons.ATTACH_MONEY_OUTLINED),
    "eur" : ("Евро", ft.Icons.EURO_OUTLINED),
    "gbp" : ("Фунт стерлингов", ft.Icons.CURRENCY_POUND_OUTLINED),
    "cny" : ("Юань", ft.Icons.CURRENCY_YEN_OUTLINED),
    "try" : ("Турецкая лира", ft.Icons.CURRENCY_LIRA_OUTLINED),
    "chf" : ("Швецарский франк", ft.Icons.CURRENCY_FRANC_OUTLINED),
    "inr" : ("Индийская рупия", ft.Icons.CURRENCY_RUPEE_OUTLINED)
}

selected_currencies_key  = "rub"

def currencies_by_key():
    return {
        key: icon
        for key, (label, icon) in currencies.items()
    }

def change_currencies(key):
    global selected_currencies_key 
    selected_currencies_key = key

def get_key():
    global selected_currencies_key 
    return selected_currencies_key

def get_currencies():
    global selected_currencies_key 
    global currencies_by_key
    currencies = currencies_by_key()
    return currencies[selected_currencies_key]
