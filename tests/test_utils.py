"""Тесты вспомогательных функций и API."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import pytest
import requests

from src import utils


class FakeResponse:
    """Минимальная замена объекта requests.Response для тестов."""

    def __init__(self, data: Any, status_error: Exception | None = None) -> None:
        self.data = data
        self.status_error = status_error

    def raise_for_status(self) -> None:
        if self.status_error:
            raise self.status_error

    def json(self) -> Any:
        return self.data


def test_read_transactions(tmp_path: Path) -> None:
    file_path = tmp_path / "operations.xlsx"
    expected = pd.DataFrame([{"Дата операции": "01.01.2021", "Сумма платежа": -100.0}])
    expected.to_excel(file_path, index=False)
    result = utils.read_transactions(file_path)
    pd.testing.assert_frame_equal(result, expected, check_dtype=False)


def test_read_transactions_file_not_found(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        utils.read_transactions(tmp_path / "missing.xlsx")


def test_read_user_settings(tmp_path: Path) -> None:
    file_path = tmp_path / "settings.json"
    file_path.write_text('{"user_currencies": ["USD"]}', encoding="utf-8")
    assert utils.read_user_settings(file_path) == {"user_currencies": ["USD"]}


def test_read_user_settings_invalid_json(tmp_path: Path) -> None:
    file_path = tmp_path / "settings.json"
    file_path.write_text("not json", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        utils.read_user_settings(file_path)


def test_get_currency_rates(monkeypatch: pytest.MonkeyPatch) -> None:
    response_data = [
        {"quote": "USD", "rate": 0.0125},
        {"quote": "EUR", "rate": 0.01},
    ]
    monkeypatch.setattr(utils.requests, "get", lambda *args, **kwargs: FakeResponse(response_data))
    assert utils.get_currency_rates(["USD", "EUR"]) == [
        {"currency": "USD", "rate": 80.0},
        {"currency": "EUR", "rate": 100.0},
    ]


def test_get_currency_rates_error(monkeypatch: pytest.MonkeyPatch) -> None:
    error = requests.RequestException("API unavailable")
    monkeypatch.setattr(utils.requests, "get", lambda *args, **kwargs: FakeResponse([], error))
    assert utils.get_currency_rates(["USD"]) == []
    assert utils.get_currency_rates([]) == []


def test_get_stock_prices(monkeypatch: pytest.MonkeyPatch) -> None:
    prices = {"AAPL": 201.123, "MSFT": 450.0}

    def fake_get(url: str, params: dict[str, str], timeout: int) -> FakeResponse:
        return FakeResponse({"c": prices[params["symbol"]]})

    monkeypatch.setenv("FINNHUB_API_KEY", "test-key")
    monkeypatch.setattr(utils.requests, "get", fake_get)
    assert utils.get_stock_prices(["AAPL", "MSFT"]) == [
        {"stock": "AAPL", "price": 201.12},
        {"stock": "MSFT", "price": 450.0},
    ]


def test_get_stock_prices_missing_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("FINNHUB_API_KEY", raising=False)
    assert utils.get_stock_prices(["AAPL"]) == []
    assert utils.get_stock_prices([]) == []


def test_get_stock_prices_skips_failed_ticker(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FINNHUB_API_KEY", "test-key")

    def fake_get(url: str, params: dict[str, str], timeout: int) -> FakeResponse:
        if params["symbol"] == "BAD":
            return FakeResponse({}, requests.RequestException("failed"))
        return FakeResponse({"c": 100.0})

    monkeypatch.setattr(utils.requests, "get", fake_get)
    assert utils.get_stock_prices(["BAD", "AAPL"]) == [{"stock": "AAPL", "price": 100.0}]
