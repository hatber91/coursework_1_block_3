from src.views import (
    get_greeting,
    get_date_range,
    filter_transactions_by_date,
    get_top_transactions,
    main_page
)
from src.utils import (
    get_currency_rates,
    read_transactions,
    read_user_settings,
    get_stock_prices
)

if __name__ == "__main__":
    result = main_page("2021-12-21 14:30:00")
    print(result)
