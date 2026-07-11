import pandas as pd

import json


def read_transactions(file_path: str) -> pd.DataFrame:
    """
    Функция читает Excel-файл с транзакциями и возвращает DataFrame.
    """
    transactions = pd.read_excel(file_path)
    return transactions


def read_user_settings(file_path: str) -> dict:
    """Читает пользовательские настройки из JSON-файла."""
    with open(file_path, "r", encoding="utf-8") as file:
        settings = json.load(file)

    return settings
