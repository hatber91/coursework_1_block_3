import json

from src.reports import spending_by_category
from src.services import simple_search
from src.utils import REPORTS_DIR, read_transactions
from src.views import main_page


def print_separator(title: str) -> None:
    """Выводит заголовок проверяемого блока."""
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def check_main_page() -> None:
    """Проверяет веб-страницу «Главная»."""
    print_separator("1. ПРОВЕРКА ВЕБ-СТРАНИЦЫ «ГЛАВНАЯ»")

    result_json = main_page("2021-12-21 14:30:00")
    result = json.loads(result_json)

    print(result_json)

    required_keys = {
        "greeting",
        "cards",
        "top_transactions",
        "currency_rates",
        "stock_prices",
    }

    assert required_keys.issubset(result), "В JSON отсутствуют обязательные блоки"
    assert result["greeting"] == "Добрый день", "Приветствие определено неверно"
    assert len(result["top_transactions"]) == 5, "Должно быть ровно 5 транзакций"

    print("\nПроверка страницы «Главная» пройдена.")
    print(f"Количество карт: {len(result['cards'])}")
    print(f"Количество транзакций в топе: {len(result['top_transactions'])}")
    print(f"Получено курсов валют: {len(result['currency_rates'])}")
    print(f"Получено цен акций: {len(result['stock_prices'])}")

    if not result["currency_rates"]:
        print("Внимание: курсы валют не получены. Проверь интернет-соединение.")

    if not result["stock_prices"]:
        print("Внимание: цены акций не получены. " "Проверь FINNHUB_API_KEY в файле .env.")


def check_simple_search() -> None:
    """Проверяет сервис «Простой поиск»."""
    print_separator("2. ПРОВЕРКА СЕРВИСА «ПРОСТОЙ ПОИСК»")

    transactions = read_transactions()
    search_query = "Лента"

    result_json = simple_search(transactions, search_query)
    result = json.loads(result_json)

    print(f'Поисковый запрос: "{search_query}"')
    print(f"Найдено транзакций: {len(result)}")

    # Чтобы не выводить в консоль тысячи строк,
    # показываем только первые три результата.
    print("\nПервые три результата:")
    print(
        json.dumps(
            result[:3],
            ensure_ascii=False,
            indent=4,
        )
    )

    assert isinstance(result, list), "Поиск должен возвращать JSON-массив"
    assert len(result) > 0, "Поиск не нашёл ни одной транзакции"

    print("\nПроверка сервиса «Простой поиск» пройдена.")


def check_spending_report() -> None:
    """Проверяет отчёт «Траты по категории»."""
    print_separator("3. ПРОВЕРКА ОТЧЁТА «ТРАТЫ ПО КАТЕГОРИИ»")

    transactions = read_transactions()

    report = spending_by_category(
        transactions=transactions,
        category="Супермаркеты",
        date="2021-12-31 23:59:59",
    )

    print(f"Количество найденных операций: {len(report)}")

    columns_to_show = [
        "Дата операции",
        "Категория",
        "Описание",
        "Сумма платежа",
    ]

    print("\nПервые пять операций отчёта:")
    print(report[columns_to_show].head().to_string(index=False))

    report_path = REPORTS_DIR / "spending_by_category.xlsx"

    print(f"\nПуть к сохранённому отчёту: {report_path}")
    print(f"Файл создан: {report_path.exists()}")

    assert not report.empty, "Отчёт оказался пустым"
    assert report_path.exists(), "Excel-файл отчёта не был создан"

    print("\nПроверка отчёта «Траты по категории» пройдена.")


def main() -> None:
    """Запускает ручную проверку всех реализованных задач."""
    check_main_page()
    check_simple_search()
    check_spending_report()

    print_separator("ВСЕ РУЧНЫЕ ПРОВЕРКИ УСПЕШНО ЗАВЕРШЕНЫ")


if __name__ == "__main__":
    main()
