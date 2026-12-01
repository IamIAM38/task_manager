import json
from datetime import datetime
from pathlib import Path


TASKS_FILE = Path(__file__).with_name("tasks.json")


def load_tasks():
    try:
        return json.loads(TASKS_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []


def save_tasks(tasks):
    temp_file = TASKS_FILE.with_suffix(".json.tmp")
    temp_file.write_text(
        json.dumps(tasks, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    temp_file.replace(TASKS_FILE)


def read_deadline():
    while True:
        deadline = input("Срок сдачи (ДД.ММ.ГГГГ): ").strip()
        if not deadline:
            return "Не указан"

        try:
            date = datetime.strptime(deadline, "%d.%m.%Y")
        except ValueError:
            print("Введи существующую дату, например 09.12.2026.")
            continue

        if date.strftime("%d.%m.%Y") == deadline:
            return deadline

        print("Используй формат ДД.ММ.ГГГГ, например 09.12.2026.")


try:
    tasks = load_tasks()
except (OSError, ValueError):
    print("Не удалось прочитать tasks.json.")
    raise SystemExit(1)


while True:
    print("\nМенеджер учебных задач")
    print("1. Показать задания")
    print("2. Добавить задание")
    print("0. Выйти")

    choice = input("Выбери пункт: ").strip()

    if choice == "1":
        if not tasks:
            print("Заданий пока нет.")
        else:
            for number, task in enumerate(tasks, start=1):
                print(
                    f"{number}. {task['title']} | "
                    f"Предмет: {task['subject']} | Срок: {task['deadline']}"
                )

    elif choice == "2":
        title = input("Название задания: ").strip()
        if not title:
            print("Введи название задания.")
            continue

        subject = input("Предмет: ").strip() or "Не указан"
        deadline = read_deadline()

        new_tasks = tasks + [{
            "title": title,
            "subject": subject,
            "deadline": deadline,
        }]

        try:
            save_tasks(new_tasks)
        except OSError:
            print("Не удалось сохранить задание.")
            continue

        tasks = new_tasks
        print("Задание добавлено.")

    elif choice == "0":
        break

    else:
        print("Введи 1, 2 или 0.")