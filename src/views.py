"""Функции формирования JSON-ответов для веб-страниц."""

from __future__ import annotations

import json
import logging
from datetime import datetime

import pandas as pd

from src.utils import get_currency_rates, get_stock_prices, read_transactions, read_user_settings

logger = logging.getLogger(__name__)
DATE_TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def get_greeting(date_time: str) -> str:
    """Вернуть приветствие в зависимости от часа во входящей дате."""
    hour = datetime.strptime(date_time, DATE_TIME_FORMAT).hour

    if 6 <= hour <= 11:
        return "Доброе утро"
    if 12 <= hour <= 17:
        return "Добрый день"
    if 18 <= hour <= 22:
        return "Добрый вечер"
    return "Доброй ночи"


def get_date_range(date_time: str) -> tuple[datetime, datetime]:
    """Вернуть начало месяца и входящую дату."""
    end_date = datetime.strptime(date_time, DATE_TIME_FORMAT)
    start_date = end_date.replace(day=1, hour=0, minute=0, second=0)
    return start_date, end_date


def filter_transactions_by_date(
    transactions: pd.DataFrame,
    start_date: datetime,
    end_date: datetime,
) -> pd.DataFrame:
    """Отобрать транзакции, попавшие в заданный диапазон дат включительно."""
    prepared = transactions.copy()
    prepared["Дата операции"] = pd.to_datetime(
        prepared["Дата операции"],
        dayfirst=True,
        errors="coerce",
    )

    filtered = prepared[prepared["Дата операции"].between(start_date, end_date, inclusive="both")].copy()
    logger.info("В диапазон дат попало %s транзакций", len(filtered))
    return filtered


def get_cards_info(transactions: pd.DataFrame) -> list[dict[str, str | float]]:
    """Рассчитать расходы и кешбэк отдельно по каждой карте."""
    expenses = transactions[transactions["Сумма платежа"].lt(0) & transactions["Номер карты"].notna()].copy()

    grouped_cards = expenses.groupby("Номер карты", sort=True)["Сумма платежа"].sum()
    result: list[dict[str, str | float]] = []

    for card_number, total_amount in grouped_cards.items():
        total_spent = abs(float(total_amount))
        result.append(
            {
                "last_digits": str(card_number)[-4:],
                "total_spent": round(total_spent, 2),
                "cashback": round(total_spent / 100, 2),
            }
        )

    return result


def get_top_transactions(transactions: pd.DataFrame) -> list[dict[str, str | float]]:
    """Вернуть пять крупнейших транзакций по модулю суммы платежа."""
    prepared = transactions.copy()
    prepared["_absolute_amount"] = prepared["Сумма платежа"].abs()
    top_transactions = prepared.sort_values("_absolute_amount", ascending=False).head(5)

    result: list[dict[str, str | float]] = []
    for _, transaction in top_transactions.iterrows():
        operation_date = transaction["Дата операции"]
        if not isinstance(operation_date, pd.Timestamp):
            operation_date = pd.to_datetime(operation_date, dayfirst=True)

        result.append(
            {
                "date": operation_date.strftime("%d.%m.%Y"),
                "amount": round(float(transaction["_absolute_amount"]), 2),
                "category": "" if pd.isna(transaction["Категория"]) else str(transaction["Категория"]),
                "description": str(transaction["Описание"]),
            }
        )

    return result


def main_page(date_time: str) -> str:
    """Сформировать итоговый JSON-ответ для страницы «Главная»."""
    transactions = read_transactions()
    settings = read_user_settings()
    start_date, end_date = get_date_range(date_time)
    filtered_transactions = filter_transactions_by_date(transactions, start_date, end_date)

    result = {
        "greeting": get_greeting(date_time),
        "cards": get_cards_info(filtered_transactions),
        "top_transactions": get_top_transactions(filtered_transactions),
        "currency_rates": get_currency_rates(settings.get("user_currencies", [])),
        "stock_prices": get_stock_prices(settings.get("user_stocks", [])),
    }

    logger.info("JSON для страницы «Главная» сформирован")
    return json.dumps(result, ensure_ascii=False, indent=4)
