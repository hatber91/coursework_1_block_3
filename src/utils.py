import pandas as pd


def read_transactions(file_path: str) -> pd.DataFrame:
    """
    Функция читает Excel-файл с транзакциями и возвращает DataFrame.
    """
    transactions = pd.read_excel(file_path)
    return transactions
