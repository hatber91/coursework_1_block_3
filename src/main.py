from src.views import get_greeting, get_date_range

print(get_greeting("2021-12-21 08:30:00"))

start_date, end_date = get_date_range("2021-12-21 14:30:00")

print(start_date)
print(end_date)


