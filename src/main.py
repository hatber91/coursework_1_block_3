from src.views import get_greeting, get_date_range
from src.utils import read_transactions

print(get_greeting("2021-12-21 08:30:00"))

start_date, end_date = get_date_range("2021-12-21 14:30:00")

print(start_date)
print(end_date)

transactions = read_transactions("data/operations.xlsx")

print(transactions.head())
print(transactions.columns)

