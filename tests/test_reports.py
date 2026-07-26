"""Тесты отчетов и декоратора."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.reports import save_report_to_excel, spending_by_category


def test_spending_by_category(sample_transactions: pd.DataFrame) -> None:
    result = spending_by_category(sample_transactions, "супермаркеты", "2021-12-31")
    assert len(result) == 2
    assert result["Сумма платежа"].tolist() == [-300.0, -100.0]
    assert pd.api.types.is_datetime64_any_dtype(result["Дата операции"])


def test_spending_by_category_without_matches(sample_transactions: pd.DataFrame) -> None:
    result = spending_by_category(sample_transactions, "Развлечения", "2021-12-31")
    assert result.empty


def test_save_report_to_excel_decorator(tmp_path: Path) -> None:
    report_path = tmp_path / "custom_report.xlsx"

    @save_report_to_excel(report_path)
    def make_report() -> pd.DataFrame:
        return pd.DataFrame([{"value": 10}])

    result = make_report()
    assert report_path.exists()
    assert result.to_dict(orient="records") == [{"value": 10}]
