from src.views import get_greeting, get_date_range, filter_transactions_by_date, get_top_transactions
from src.utils import read_transactions, read_user_settings

print(get_greeting("2021-12-21 08:30:00"))

transactions = read_transactions("../data/operations.xlsx")

start_date, end_date = get_date_range("2021-12-21 14:30:00")

filtered_transactions = filter_transactions_by_date(
    transactions,
    start_date,
    end_date
)

print(filtered_transactions.head())
print(filtered_transactions.shape)


top_transactions = get_top_transactions(filtered_transactions)

print(top_transactions)

settings = read_user_settings("../user_settings.json")

print(settings)
print(settings["user_currencies"])
print(settings["user_stocks"])
