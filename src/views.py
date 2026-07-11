from datetime import datetime
from idlelib.pyparse import trans
import pandas as pd
import json
from src.utils import (
    get_currency_rates,
    get_stock_prices,
    read_transactions,
    read_user_settings
)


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


def get_cards_info(transactions: pd.DataFrame) -> list[dict]:
    """Возвращает информацию по каждой карте."""

    expenses = transactions[
        (transactions["Сумма платежа"] < 0)
        & (transactions["Номер карты"].notna())
    ]

    grouped_cards = expenses.groupby("Номер карты")["Сумма платежа"].sum()

    cards_info = []

    for card_number, total_amount in grouped_cards.items():
        total_spent = abs(total_amount)
        cashback = total_spent / 100

        cards_info.append(
            {
                "last_digits": card_number[-4:],
                "total_spent": round(total_spent, 2),
                "cashback": round(cashback, 2),
            }
        )

    return cards_info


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


def main_page(date_time: str) -> str:
    """Формирует JSON-ответ для страницы «Главная»."""

    transactions = read_transactions("../data/operations.xlsx")
    settings = read_user_settings("../user_settings.json")

    start_date, end_date = get_date_range(date_time)

    filtered_transactions = filter_transactions_by_date(
        transactions,
        start_date,
        end_date,
    )

    result = {
        "greeting": get_greeting(date_time),
        "cards": get_cards_info(filtered_transactions),
        "top_transactions": get_top_transactions(filtered_transactions),
        "currency_rates": get_currency_rates(
            settings["user_currencies"]
        ),
        "stock_prices": get_stock_prices(
            settings["user_stocks"]
        ),
    }

    return json.dumps(
        result,
        ensure_ascii=False,
        indent=4,
    )
