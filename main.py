import calendar
import random
import json
import os

from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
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



def is_weekend(date: datetime, holidays: set) -> bool:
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
            # random.shuffle(weekday_shifts) # как-то надо перемешивать, но чтоб не повторялись смены
            for current_shift in weekday_shifts:
                chosen_shift_weekday = min(four_employess, key=lambda name: count_shift[name][current_shift])
                count_shift[chosen_shift_weekday][current_shift] += 1
                final_schedule[day][chosen_shift_weekday] = current_shift
                four_employess.remove(chosen_shift_weekday)

                print(f'День {day} - Будни, работает - {chosen_shift_weekday}, смена - {current_shift}')
            print(f'День {day} - Будни, работает - Маша, смена - раняя_маши')
    print('график', count_shift)
    print('распсание', final_schedule)
    return final_schedule

def export_to_excel(final_schedule: dict, employess: list, year: int, month: int, filename="schedule.xlsx"):
    # 1. Создаем новую книгу и выбираем активный лист
    wb = Workbook()
    ws = wb.active
    ws.title = "График смен"

    # Включаем сетку таблицы (чтобы границы ячеек были видны)
    ws.views.sheetView[0].showGridLines = True

    weekdays_ru = ["пн", "вт", "ср", "чт", "пт", "сб", "вс",]

    # 2. Карта цветов для смен
    COLOR_MAP = {
        "раняя_маши": "8c7ac1",  # Фиолетовый
        "раняя_1": "ddead4",  # Мягкий зеленый
        "раняя_2": "abc2e7",  # Светло-зеленый
        "средняя": "cba8bd",  # Персиковый
        "поздняя": "f7e89d",  # Желтый
        "дежурство": "5772d6",  # Синий
        "выходной": "eacecc"  # Светло-серый
    }

    # Стили для текста и границ
    font_main = Font(name="Calibri", size=11)
    font_header = Font(name="Calibri", size=11, bold=True, color="333333")
    align_center = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style='thin', color='000000'),
        right=Side(style='thin', color='000000'),
        top=Side(style='thin', color='000000'),
        bottom=Side(style='thin', color='000000')
    )

    # 3. Создаем шапку таблицы: "День" и имена сотрудников
    headers = ["День"] + employess
    ws.append(headers)

    # Стилизуем шапку таблицы (делаем темно-серой с белым текстом)
    header_fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
    for col_num in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_num)
        cell.font = font_header
        cell.fill = header_fill
        cell.alignment = align_center
        cell.border = thin_border

    # 4. Заполняем таблицу данными построчно
    for day, workers in final_schedule.items():
        current_date = datetime(year, month, day)
        weekday_name = weekdays_ru[current_date.weekday()]
        formatted_date = f'{day:02d}.{month:02d} ({weekday_name})'
        row_data = [formatted_date] + ['' for _ in employess]
        ws.append(row_data)
        current_row = ws.max_row

        cell_day = ws.cell(row=current_row, column=1)
        cell_day.alignment = align_center
        cell_day.font = font_main
        cell_day.border = thin_border

        # 5. Красим ячейки со сменами
        for col_idx, emp in enumerate(employess, start=2):
            cell = ws.cell(row=current_row, column=col_idx)
            shift_name = workers.get(emp, 'выходной')

            # Накладываем цвет в зависимости от смены
            if shift_name in COLOR_MAP:
                cell.fill = PatternFill(start_color=COLOR_MAP[shift_name], end_color=COLOR_MAP[shift_name],
                                        fill_type="solid")

            cell.font = font_main
            cell.alignment = align_center
            cell.border = thin_border

    # Автоматически выравниваем ширину колонок под текст
    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = col[0].column_letter
        ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

    # 6. Сохраняем файл на диск
    wb.save(filename)
    print(f"Таблица успешно сохранена в файл: {filename}")


if __name__ == "__main__":
    history_file = 'history_counts.json'

    if os.path.exists(history_file):
        try:
            with open(history_file, 'r', encoding="utf-8") as f:
                my_global_counts = json.load(f)
            print('Данные загружены из истории прошлого месяца')
        except json.JSONDecodeError:
            print("Файл поврежден или содержит некорректный JSON.")

    else:
        print('Истории нет, создаем новый счетчик')
        my_global_counts = count_shift(employess)

    target_year = 2026
    target_month = 7
    file_name = 'График_июль_2026.xlsx'
    holidays = {}  # date(2026, 6, 12) - например 12 июня день россии или пусто

    shedule_data = generate_schedule_skeleton(target_year, target_month, my_global_counts, holidays)
    export_to_excel(shedule_data, employess, target_year, target_month, file_name)

    with open(history_file, 'w', encoding="utf-8") as f:
        json.dump(my_global_counts, f, ensure_ascii=False, indent=4)
    print('История смен сохранена')