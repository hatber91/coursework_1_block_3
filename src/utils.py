import requests

import pandas as pd

import json

import os

from dotenv import load_dotenv

load_dotenv()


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


def get_currency_rates(currencies: list[str]) -> list[dict]:
    """Возвращает курсы валют относительно рубля."""

    url = "https://api.frankfurter.dev/v2/rates"

    params = {
        "base": "RUB",
        "quotes": ",".join(currencies),
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        result = []

        for item in data:
            rate = item.get("rate")
            currency = item.get("quote")

            if currency in currencies and rate is not None and rate > 0:
                result.append(
                    {
                        "currency": currency,
                        "rate": round(1 / rate, 2),
                    }
                )

        return result

    except requests.RequestException as error:
        print(f"Ошибка получения курса валют: {error}")
        return []

def get_stock_prices(stocks: list[str]) -> list[dict]:
    """Возвращает текущую стоимость акций."""

    api_key = os.getenv("FINNHUB_API_KEY")

    if not api_key:
        print("Не найден FINNHUB_API_KEY в файле .env")
        return []

    url = "https://finnhub.io/api/v1/quote"
    result = []

    for stock in stocks:
        params = {
            "symbol": stock,
            "token": api_key,
        }

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            price = data.get("c")

            if price is not None and price > 0:
                result.append(
                    {
                        "stock": stock,
                        "price": round(float(price), 2),
                    }
                )

        except requests.RequestException as error:
            print(f"Ошибка получения цены акции {stock}: {error}")

    return result
