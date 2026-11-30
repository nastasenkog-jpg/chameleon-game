# ХАМЕЛЕОН — учебный проект на Python и Tkinter.
# Цель: нажимать на кнопки того же цвета, что и центральный текст.
# Этапы урока: настройки → игровая логика → интерфейс → запуск.

import tkinter as tk  # Окно, надписи и кнопки
import random         # Случайные цвета и перемешивание
import time           # Измерение времени игры
import json           # Чтение и сохранение рекордов
from pathlib import Path  # Путь к файлу рядом с программой

# 1. НАСТРОЙКИ И ПЕРЕМЕННЫЕ
# Цвета задаются в формате HEX: #RRGGBB.
BG = "#111827"
PANEL = "#1F2937"
# Словарь: название цвета → его код для Tkinter.
COLORS = {
    "КРАСНЫЙ": "#F87171",
    "СИНИЙ": "#60A5FA",
    "ЗЕЛЁНЫЙ": "#4ADE80",
    "ЖЁЛТЫЙ": "#FACC15",
}
# Рекорды хранятся в отдельном файле рядом с игрой.
FILE = Path(__file__).with_name("chameleon_clean_records.json")
RULE = "Выбери цвет текста, а не значение слова!"

# Если файла ещё нет или он повреждён, начинаем без рекордов.
try:
    records = json.loads(FILE.read_text(encoding="utf-8"))
except (OSError, ValueError):
    records = {}

# Состояние игры: эти переменные меняются во время прохождения.
running = False                       # Идёт ли игра
round_number = total = mistakes = 0   # Пройдено, всего раундов, ошибок
start_time = 0                        # Момент начала игры
answer = ""                           # Название правильного цвета
order = list(COLORS)                  # Порядок цветов кнопок


# 2. ИГРОВАЯ ЛОГИКА
# global позволяет функции изменять переменные, созданные вне неё.
# config() меняет свойства уже созданного элемента окна.
def show_record():
    """Показывает лучший результат для выбранного количества раундов."""
    # get() вернёт None, если для этой дистанции ещё нет рекорда.
    best = records.get(rounds.get())
    record.config(text=f"Рекорд: {best:.2f} с" if best is not None else "Рекорд: —")


def new_word():
    """Создаёт новое задание и перемешивает цвета и надписи кнопок."""
    global answer
    # sample выбирает два разных названия: слово и правильный цвет.
    name, answer = random.sample(list(COLORS), 2)
    word.config(text=name, fg=COLORS[answer])

    # shuffle меняет порядок элементов списка случайным образом.
    # Повторяем перемешивание, если порядок остался прежним.
    previous = order.copy()
    while order == previous:
        random.shuffle(order)

    # Сдвигаем список названий на 1, 2 или 3 позиции.
    # Так ни одна надпись не совпадёт с цветом своей кнопки.
    shift = random.randint(1, len(COLORS) - 1)
    for i, button in enumerate(color_buttons):
        color = order[i]
        # % возвращает индекс в начало списка, если дошли до конца.
        caption = order[(i + shift) % len(COLORS)]
        # lambda c=color запоминает цвет именно этой кнопки.
        button.config(
            text=caption, bg=COLORS[color], activebackground=COLORS[color],
            command=lambda c=color: check(c), state="normal",
        )
    progress.config(text=f"РАУНД {round_number + 1} / {total}")


def start():
    """Начинает игру заново, сбрасывает счётчики и запускает отсчёт."""
    global running, round_number, total, mistakes, start_time
    # Получаем выбранное число раундов из выпадающего списка.
    total = int(rounds.get())
    round_number = mistakes = 0
    running = True
    # Во время игры нельзя изменить количество раундов.
    settings.config(state="disabled")
    start_button.config(text="Начать заново")
    feedback.config(text="Ошибок: 0", fg="#94A3B8")
    new_word()
    timer.config(text="0.00 с")
    # perf_counter() — точный секундомер; запоминаем момент старта.
    start_time = time.perf_counter()


def check(color):
    """Проверяет ответ игрока, меняет раунд или завершает игру.

    color — название цвета фона нажатой кнопки.
    """
    global round_number, mistakes, running
    # Если игра не запущена, нажатие ничего не делает.
    if not running:
        return
    # При ошибке остаёмся на том же раунде; время продолжает идти.
    if color != answer:
        mistakes += 1
        feedback.config(text=f"Неверно!  •  Ошибок: {mistakes}", fg="#F87171")
        return

    # Правильный ответ: засчитываем раунд.
    round_number += 1
    if round_number < total:
        feedback.config(text=f"Верно!  •  Ошибок: {mistakes}", fg="#4ADE80")
        new_word()
        return

    # Все раунды пройдены: вычисляем итоговое время в секундах.
    elapsed = round(time.perf_counter() - start_time, 2)
    running = False
    # В JSON ключи словаря — строки, например "10" или "30".
    key = str(total)
    # Новый рекорд возможен только без ошибок и при лучшем времени.
    best = mistakes == 0 and (key not in records or elapsed < records[key])
    if best:
        records[key] = elapsed
        # Записываем словарь рекордов в файл.
        try:
            FILE.write_text(json.dumps(records), encoding="utf-8")
        except OSError:
            pass  # Рекорд останется в памяти до закрытия игры.

    # Выводим итог и снова разрешаем выбор количества раундов.
    word.config(text="НОВЫЙ РЕКОРД!" if best else "ФИНИШ!", fg="#4ADE80")
    progress.config(text=f"ПРОЙДЕНО {total} / {total}")
    timer.config(text=f"{elapsed:.2f} с")
    if mistakes:
        feedback.config(text=f"Ошибок: {mistakes} — рекорд не засчитан", fg="#F87171")
    else:
        feedback.config(text="Отлично! Ни одной ошибки.", fg="#4ADE80")
    settings.config(state="normal")
    start_button.config(text="Играть снова")
    for button in color_buttons:
        button.config(state="disabled")
    show_record()


def update_timer():
    """Обновляет секундомер на экране каждые 30 миллисекунд."""
    if running:
        timer.config(text=f"{time.perf_counter() - start_time:.2f} с")
    # after вызывает функцию позже, не останавливая работу окна.
    root.after(30, update_timer)


# 3. ГРАФИЧЕСКИЙ ИНТЕРФЕЙС
# Tk — главное окно, Frame — контейнер, Label — текст, Button — кнопка.
# pack размещает элементы друг за другом, grid — по строкам и столбцам.
# bg — фон, fg — цвет текста, padx/pady — отступы по X/Y.
root = tk.Tk()
root.title("Хамелеон")
root.config(bg=BG)
root.resizable(False, False)


def label(parent, text, size, fg="#F8FAFC", bg=BG):
    """Создаёт надпись заданного размера и цвета внутри parent."""
    return tk.Label(parent, text=text, font=("Arial", size, "bold"), fg=fg, bg=bg)


# Основной контейнер с отступами и заголовком.
body = tk.Frame(root, bg=BG, padx=28, pady=24)
body.pack(fill="both", expand=True)
label(body, "ХАМЕЛЕОН", 28, "#4ADE80").pack(pady=(0, 3))
label(body, "Игра на внимание и скорость", 11, "#94A3B8").pack()

# Верхняя строка: выбор числа раундов и текущий рекорд.
bar = tk.Frame(body, bg=BG)
bar.pack(fill="x", pady=(22, 16))
label(bar, "Раундов:", 12).pack(side="left", padx=(0, 8))
# StringVar хранит значение, связанное с элементом интерфейса.
rounds = tk.StringVar(value="10")
settings = tk.OptionMenu(
    bar, rounds, "5", "10", "15", "20", "30", "50",
    command=lambda value: show_record(),
)
settings.config(
    bg=PANEL, fg="white", activebackground="#374151",
    activeforeground="white", relief="flat", highlightthickness=0,
    width=5, font=("Arial", 12, "bold"), cursor="hand2",
)
settings["menu"].config(bg=PANEL, fg="white", font=("Arial", 12))
settings.pack(side="left")
record = label(bar, "", 12, "#FACC15")
record.pack(side="right")

# Центральная панель: номер раунда, цветное слово, секундомер.
panel = tk.Frame(body, bg=PANEL)
panel.pack(fill="x")
progress = label(panel, "ГОТОВ К ИГРЕ?", 11, "#94A3B8", PANEL)
progress.pack(pady=(16, 0))
word = label(panel, "СТАРТ", 27, "#F8FAFC", PANEL)
word.config(width=18)
word.pack(pady=14)
timer = label(panel, "0.00 с", 22, "#F8FAFC", PANEL)
timer.pack(pady=(0, 16))

# Правила игры и сообщение о правильном/неправильном ответе.
label(body, RULE, 11, "#CBD5E1").pack(pady=(16, 5))
feedback = label(body, "Нажми «Начать игру»", 11, "#94A3B8")
feedback.pack(pady=(0, 12))

# Сетка из четырёх одинаковых по размеру кнопок.
buttons = tk.Frame(body, bg=BG)
buttons.pack(fill="x")
buttons.columnconfigure(0, weight=1, uniform="colors")
buttons.columnconfigure(1, weight=1, uniform="colors")
color_buttons = []
# enumerate даёт номер кнопки (i) и название её начального цвета.
for i, color in enumerate(COLORS):
    button = tk.Button(
        buttons, text=color, bg=COLORS[color], fg=BG,
        font=("Arial", 15, "bold"), width=12, height=2,
        relief="flat", cursor="hand2", activebackground=COLORS[color],
        activeforeground=BG, disabledforeground=BG, borderwidth=0,
        highlightthickness=0, state="disabled",
    )
    # i // 2 — номер строки, i % 2 — номер столбца.
    button.grid(
        row=i // 2, column=i % 2, sticky="ew",
        padx=(0, 5) if i % 2 == 0 else (5, 0), pady=(0, 10),
    )
    # Сохраняем кнопку в списке, чтобы менять её свойства в new_word().
    color_buttons.append(button)

# Кнопка вызывает функцию start при нажатии.
start_button = tk.Button(
    body, text="Начать игру", command=start,
    bg="#374151", fg="white", font=("Arial", 13, "bold"),
    activebackground="#475569", activeforeground="white",
    relief="flat", cursor="hand2", borderwidth=0, highlightthickness=0,
)
start_button.pack(fill="x", pady=(6, 0), ipady=9)

# 4. ЗАПУСК ПРОГРАММЫ
# Показываем рекорд и включаем регулярное обновление секундомера.
show_record()
update_timer()
# Окно подстраивается под размеры шрифтов и элементов.
root.update_idletasks()
width, height = root.winfo_reqwidth(), root.winfo_reqheight()
x = (root.winfo_screenwidth() - width) // 2
y = max(0, (root.winfo_screenheight() - height) // 2)
root.geometry(f"{width}x{height}+{max(0, x)}+{y}")

# mainloop ждёт действий пользователя и поддерживает работу окна.
if __name__ == "__main__":
    root.mainloop()
