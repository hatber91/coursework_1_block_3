from datetime import datetime
from idlelib.pyparse import trans
import pandas as pd


def get_greeting(date_time: str) -> str:
    """
    Функция возврата приветствия в зависимости от даты и времени
    Вход: "2021-12-21 08:30:00"
    Вывод: Доброе утро
    """
    current_date = datetime.strptime(date_time, "%Y-%m-%d %H:%M:%S")
    hour = current_date.hour

    if 6 <= hour <= 11:
        return "Доброе утро"
    elif 12 <= hour <= 17:
        return "Добрый день"
    elif 18 <= hour <= 22:
        return "Добрый вечер"
    else:
        return "Доброй ночи"

def get_date_range(date_time:str) -> tuple[datetime, datetime]:
    """
    Функция возвращает начало месяца и входящую дату
    :param date_time: "2021-12-21 08:30:00"
    :return: "2021-12-21 08:30:00"
    """
    end_date = datetime.strptime(date_time, "%Y-%m-%d %H:%M:%S")
    start_date = end_date.replace(day=1, hour=0, minute=0, second=0)

    return start_date, end_date


def filter_transactions_by_date(
        transactions: pd.DataFrame,
        start_date: datetime,
        end_date: datetime
) -> pd.DataFrame:
    """
    Фильтрует транзакции по диапазону дат.
    :param transactions: Принимаем исходные данные из таблицы транзакций
    :param start_date: входная дата
    :param end_date:
    :return:
    """
    transactions = transactions.copy()

    transactions["Дата операции"] = pd.to_datetime(
        transactions["Дата операции"],
        dayfirst=True
    )

    filtered_transactions = transactions[
        (transactions["Дата операции"] >= start_date) & (transactions["Дата операции"] <= end_date)
    ]

    return filtered_transactions


def get_top_transactions(transactions: pd.DataFrame) -> list[dict]:
    """
    Возвращает топ-5 транзакций по сумме платежа.
    """

    top_transactions = transactions.sort_values(
        by="Сумма платежа",
        key=abs,
        ascending=False
    ).head(5)

    result = []

    for _, transaction in top_transactions.iterrows():
        result.append(
            {
                "date": transaction["Дата операции"].strftime("%d.%m.%Y"),
                "amount": abs(transaction["Сумма платежа"]),
                "category": transaction["Категория"],
                "description": transaction["Описание"],
            }
        )

    return result
