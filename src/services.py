"""Сервисы поиска и анализа транзакций."""

from __future__ import annotations

import logging

import pandas as pd

logger = logging.getLogger(__name__)


def simple_search(transactions: pd.DataFrame, search_query: str) -> str:
    """Найти транзакции по подстроке в категории или описании.

    Поиск нечувствителен к регистру. Результат возвращается в формате JSON.
    """
    query = search_query.strip()
    if not query:
        return "[]"

    category_matches = (
        transactions["Категория"]
        .fillna("")
        .astype(str)
        .str.contains(
            query,
            case=False,
            regex=False,
        )
    )
    description_matches = (
        transactions["Описание"]
        .fillna("")
        .astype(str)
        .str.contains(
            query,
            case=False,
            regex=False,
        )
    )

    result = transactions[category_matches | description_matches].copy()
    logger.info("По запросу %r найдено %s транзакций", query, len(result))
    return result.to_json(orient="records", force_ascii=False, date_format="iso")
