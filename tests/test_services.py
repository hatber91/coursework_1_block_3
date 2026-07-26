"""Тесты сервисов."""

from __future__ import annotations

import json

import pandas as pd

from src.services import simple_search


def test_simple_search_case_insensitive(sample_transactions: pd.DataFrame) -> None:
    result = json.loads(simple_search(sample_transactions, "ленТА"))
    assert len(result) == 2
    assert all("Лента" in item["Описание"] for item in result)


def test_simple_search_by_category(sample_transactions: pd.DataFrame) -> None:
    result = json.loads(simple_search(sample_transactions, "ТРАНСПОРТ"))
    assert len(result) == 1
    assert result[0]["Описание"] == "Яндекс Такси"


def test_simple_search_empty_query(sample_transactions: pd.DataFrame) -> None:
    assert json.loads(simple_search(sample_transactions, "   ")) == []


def test_simple_search_no_matches(sample_transactions: pd.DataFrame) -> None:
    assert json.loads(simple_search(sample_transactions, "нет такого")) == []
