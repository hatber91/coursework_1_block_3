from datetime import datetime

def get_greeting(date_time: str) -> str:
    """
    Функция возврата приветствия в зависимости от даты и времени
    Вход: "2021-12-21 08:30:00"
    Вывод: Доброе утро
    """
    current_date = datetime.strptime(date_time, "%Y-%m-%d %H:%M:%S")
    hour = current_date.hour

    if 6 <= hour <= 11:
        return "Доброе утро"
    elif 12 <= hour <= 17:
        return "Добрый день"
    elif 18 <= hour <= 22:
        return "Добрый вечер"
    else:
        return "Доброй ночи"

def get_date_range(date_time:str) -> tuple[datetime, datetime]:
    """
    Функция возвращает начало месяца и входящую дату
    :param date_time: "2021-12-21 08:30:00"
    :return: "2021-12-21 08:30:00"
    """
    end_date = datetime.strptime(date_time, "%Y-%m-%d %H:%M:%S")
    start_date = end_date.replace(day=1, hour=0, minute=0, second=0)

    return start_date, end_date