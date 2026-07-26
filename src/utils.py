"""Вспомогательные функции для чтения файлов и работы со сторонними API."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

import pandas as pd
import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
REPORTS_DIR = BASE_DIR / "reports"
OPERATIONS_PATH = DATA_DIR / "operations.xlsx"
SETTINGS_PATH = BASE_DIR / "user_settings.json"
ENV_PATH = BASE_DIR / ".env"

LOGS_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s: %(message)s",
    handlers=[logging.FileHandler(LOGS_DIR / "app.log", encoding="utf-8")],
)
logger = logging.getLogger(__name__)

load_dotenv(ENV_PATH)


def read_transactions(file_path: str | Path = OPERATIONS_PATH) -> pd.DataFrame:
    """Прочитать Excel-файл с транзакциями и вернуть ``DataFrame``."""
    path = Path(file_path)
    try:
        transactions = pd.read_excel(path)
    except (FileNotFoundError, OSError, ValueError) as error:
        logger.exception("Не удалось прочитать файл транзакций %s", path)
        raise error

    logger.info("Прочитано %s транзакций из %s", len(transactions), path)
    return transactions


def read_user_settings(file_path: str | Path = SETTINGS_PATH) -> dict[str, Any]:
    """Прочитать пользовательские настройки из JSON-файла."""
    path = Path(file_path)
    try:
        with path.open("r", encoding="utf-8") as file:
            settings: dict[str, Any] = json.load(file)
    except (FileNotFoundError, OSError, json.JSONDecodeError) as error:
        logger.exception("Не удалось прочитать настройки %s", path)
        raise error

    logger.info("Пользовательские настройки прочитаны из %s", path)
    return settings


def get_currency_rates(currencies: list[str]) -> list[dict[str, str | float]]:
    """Получить стоимость валют в рублях через Frankfurter API.

    API при базе RUB возвращает количество единиц валюты за один рубль, поэтому
    значение инвертируется: так мы получаем стоимость одной единицы валюты в RUB.
    При сетевой ошибке функция возвращает пустой список.
    """
    if not currencies:
        return []

    url = "https://api.frankfurter.dev/v2/rates"
    params = {"base": "RUB", "quotes": ",".join(currencies)}

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError, TypeError) as error:
        logger.error("Ошибка получения курсов валют: %s", error)
        return []

    received_rates: dict[str, float] = {}
    if isinstance(data, list):
        for item in data:
            if not isinstance(item, dict):
                continue
            currency = item.get("quote")
            rate = item.get("rate")
            if isinstance(currency, str) and isinstance(rate, (int, float)) and rate > 0:
                received_rates[currency] = round(1 / float(rate), 2)

    result: list[dict[str, str | float]] = []
    for currency in currencies:
        if currency in received_rates:
            result.append({"currency": currency, "rate": received_rates[currency]})

    logger.info("Получены курсы %s из %s валют", len(result), len(currencies))
    return result


def get_stock_prices(stocks: list[str]) -> list[dict[str, str | float]]:
    """Получить текущую стоимость акций через Finnhub API.

    API-ключ должен храниться в ``.env`` под именем ``FINNHUB_API_KEY``.
    Ошибка по одному тикеру не останавливает обработку остальных тикеров.
    """
    if not stocks:
        return []

    api_key = os.getenv("FINNHUB_API_KEY")
    if not api_key:
        logger.error("В .env не найден FINNHUB_API_KEY")
        return []

    url = "https://finnhub.io/api/v1/quote"
    result: list[dict[str, str | float]] = []

    for stock in stocks:
        params = {"symbol": stock, "token": api_key}
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
        except (requests.RequestException, ValueError, TypeError) as error:
            logger.error("Ошибка получения цены акции %s: %s", stock, error)
            continue

        price = data.get("c") if isinstance(data, dict) else None
        if isinstance(price, (int, float)) and price > 0:
            result.append({"stock": stock, "price": round(float(price), 2)})
        else:
            logger.warning("API не вернул корректную цену для %s", stock)

    logger.info("Получены цены %s из %s акций", len(result), len(stocks))
    return result
