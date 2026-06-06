import calendar

from datetime import datetime, date



employess = ["Илья", "Люба", "Егор", "Шамиль", "Маша"]


shifts = {
    "раняя_маши": "07:00 - 16:00",
    "раняя_1": "09:00 - 18:00",
    "раняя_2": "10:00 - 19:00",
    "средняя": "12:00 - 20:00",
    "поздняя": "15:00 - 00:00",
    "дежурство": "08:00 - 22:00",
    "выходной": "выходной"
}


weekday_shifts = ["раняя_1", "раняя_2", "средняя", "поздняя"]


def count_shift(employess: list) -> dict:
    employess_shift = {}
    for emp in employess:
        if emp == 'Маша':
            masha_shift = ["раняя_маши", "дежурство", "выходной"]
            employess_shift[emp] = {shift: 0 for shift in masha_shift}
        else:
            regular_shift = ["раняя_1", "раняя_2", "средняя", "поздняя", "дежурство", "выходной"]
            employess_shift[emp] = {shift: 0 for shift in regular_shift}
    # employess_shift = {i: {shift_name: 0 for shift_name in shifts.keys()} for i in employess}
    print(employess_shift)
    return employess_shift

count_shift(employess)



def is_weekend(date: datetime, holidays) -> bool:
    """Проверяет, выходной ли день (сб, вс или праздник)"""
    is_weekend_day = date.weekday() >= 5  # 5=сб, 6=вс
    is_holiday = date.date() in holidays
    return is_weekend_day or is_holiday



def generate_schedule_skeleton(year: int, month: int, count_shift, holidays: set) -> dict[int, dict[str, str]]:
    days_in_month = calendar.monthrange(year, month)[1]

    final_schedule = {}
    for day in range(1, days_in_month + 1):
        final_schedule[day] = {name: "выходной" for name in employess}

        current_date = datetime(year, month, day)
        if is_weekend(current_date, holidays):
            chosen_shift_weekend = min(count_shift.keys(), key=lambda name: count_shift[name]["дежурство"])
            # print('новое', chosen_shift)
            count_shift[chosen_shift_weekend]["дежурство"] += 1
            for i in employess:
                if i != chosen_shift_weekend:
                    count_shift[i]["выходной"] += 1

            final_schedule[day][chosen_shift_weekend] = "дежурство"
            print(f'День {day} - выходной, дежурит - {chosen_shift_weekend}')
        else:
            count_shift["Маша"]["раняя_маши"] += 1
            final_schedule[day]["Маша"] = "раняя_маши"

            four_employess = ["Илья", "Люба", "Егор", "Шамиль"]
            for current_shift in weekday_shifts:
                chosen_shift_weekday = min(four_employess, key=lambda name: count_shift[name][current_shift])
                count_shift[chosen_shift_weekday][current_shift] += 1
                final_schedule[day][chosen_shift_weekday] = current_shift
                four_employess.remove(chosen_shift_weekday)

                print(f'День {day} - Будни, работает - {chosen_shift_weekday}, смена - {current_shift}')
            print(f'День {day} - Будни, работает - Маша, смена - раняя_маши')
    print(count_shift)
    return final_schedule



target_year = 2026
target_month = 6

holidays = {date(2026, 6, 12)}
shedule_data = generate_schedule_skeleton(target_year, target_month, count_shift(employess), holidays)
