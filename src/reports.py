"""Формирование отчетов по транзакциям."""

from __future__ import annotations

import logging
from datetime import datetime
from functools import wraps
from pathlib import Path
from typing import Any, Callable, TypeVar, cast

import pandas as pd

from src.utils import REPORTS_DIR

logger = logging.getLogger(__name__)
ReportFunction = TypeVar("ReportFunction", bound=Callable[..., pd.DataFrame])


def save_report_to_excel(filename: str | Path | None = None) -> Callable[[ReportFunction], ReportFunction]:
    """Декоратор, сохраняющий результат функции-отчета в Excel-файл."""

    def decorator(function: ReportFunction) -> ReportFunction:
        @wraps(function)
        def wrapper(*args: Any, **kwargs: Any) -> pd.DataFrame:
            report = function(*args, **kwargs)
            output_path = Path(filename) if filename else REPORTS_DIR / f"{function.__name__}.xlsx"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            report.to_excel(output_path, index=False)
            logger.info("Отчет сохранен в %s", output_path)
            return report

        return cast(ReportFunction, wrapper)

    return decorator


@save_report_to_excel()
def spending_by_category(
    transactions: pd.DataFrame,
    category: str,
    date: str | datetime | None = None,
) -> pd.DataFrame:
    """Вернуть траты по категории за последние три месяца до указанной даты.

    Если дата не передана, используется текущая дата. Принимаются форматы
    ``YYYY-MM-DD`` и ``YYYY-MM-DD HH:MM:SS`` либо объект ``datetime``.
    """
    end_date = pd.Timestamp(date if date is not None else datetime.now())
    start_date = end_date - pd.DateOffset(months=3)

    prepared = transactions.copy()
    prepared["Дата операции"] = pd.to_datetime(
        prepared["Дата операции"],
        dayfirst=True,
        errors="coerce",
    )

    mask = (
        prepared["Дата операции"].between(start_date, end_date, inclusive="both")
        & prepared["Сумма платежа"].lt(0)
        & prepared["Категория"].fillna("").astype(str).str.casefold().eq(category.casefold())
    )

    result = prepared.loc[mask].sort_values("Дата операции", ascending=False).copy()
    logger.info("Для категории %r найдено %s трат", category, len(result))
    return result
