"""Тесты функций веб-страницы."""

from __future__ import annotations

import json
from datetime import datetime

import pandas as pd
import pytest

from src import views


@pytest.mark.parametrize(
    "date_time, expected",
    [
        ("2021-12-21 06:00:00", "Доброе утро"),
        ("2021-12-21 11:59:59", "Доброе утро"),
        ("2021-12-21 12:00:00", "Добрый день"),
        ("2021-12-21 17:59:59", "Добрый день"),
        ("2021-12-21 18:00:00", "Добрый вечер"),
        ("2021-12-21 22:59:59", "Добрый вечер"),
        ("2021-12-21 23:00:00", "Доброй ночи"),
        ("2021-12-21 05:59:59", "Доброй ночи"),
    ],
)
def test_get_greeting(date_time: str, expected: str) -> None:
    assert views.get_greeting(date_time) == expected


def test_get_date_range() -> None:
    start_date, end_date = views.get_date_range("2021-12-21 14:30:00")
    assert start_date == datetime(2021, 12, 1, 0, 0, 0)
    assert end_date == datetime(2021, 12, 21, 14, 30, 0)


def test_filter_transactions_by_date(sample_transactions: pd.DataFrame) -> None:
    filtered = views.filter_transactions_by_date(
        sample_transactions,
        datetime(2021, 12, 1),
        datetime(2021, 12, 15, 23, 59, 59),
    )
    assert len(filtered) == 4
    assert pd.api.types.is_datetime64_any_dtype(filtered["Дата операции"])


def test_get_cards_info(sample_transactions: pd.DataFrame) -> None:
    cards = views.get_cards_info(sample_transactions)
    assert cards == [
        {"last_digits": "1111", "total_spent": 1100.0, "cashback": 11.0},
        {"last_digits": "2222", "total_spent": 550.0, "cashback": 5.5},
    ]


def test_get_top_transactions(sample_transactions: pd.DataFrame) -> None:
    result = views.get_top_transactions(sample_transactions)
    assert len(result) == 5
    assert [item["amount"] for item in result] == [1000.0, 700.0, 500.0, 300.0, 100.0]
    assert set(result[0]) == {"date", "amount", "category", "description"}
    assert result[0]["date"] == "15.12.2021"


def test_main_page(monkeypatch: pytest.MonkeyPatch, sample_transactions: pd.DataFrame) -> None:
    monkeypatch.setattr(views, "read_transactions", lambda: sample_transactions)
    monkeypatch.setattr(
        views,
        "read_user_settings",
        lambda: {"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL"]},
    )
    monkeypatch.setattr(
        views,
        "get_currency_rates",
        lambda currencies: [{"currency": currency, "rate": 90.0} for currency in currencies],
    )
    monkeypatch.setattr(
        views,
        "get_stock_prices",
        lambda stocks: [{"stock": stock, "price": 200.0} for stock in stocks],
    )

    result = json.loads(views.main_page("2021-12-21 14:30:00"))
    assert result["greeting"] == "Добрый день"
    assert len(result["cards"]) == 2
    assert len(result["top_transactions"]) == 5
    assert [item["currency"] for item in result["currency_rates"]] == ["USD", "EUR"]
    assert result["stock_prices"] == [{"stock": "AAPL", "price": 200.0}]
