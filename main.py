import json
from datetime import date, datetime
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


def read_deadline(current=None):
    prompt = "Срок сдачи (ДД.ММ.ГГГГ): "
    if current is not None:
        prompt = f"Срок сдачи [{current}]: "

    while True:
        deadline = input(prompt).strip()
        if not deadline:
            return current if current is not None else "Не указан"
        if deadline == "-" and current is not None:
            return "Не указан"

        try:
            parsed_date = datetime.strptime(deadline, "%d.%m.%Y")
        except ValueError:
            print("Введи существующую дату, например 09.12.2026.")
            continue

        if parsed_date.strftime("%d.%m.%Y") == deadline:
            return deadline

        print("Используй формат ДД.ММ.ГГГГ, например 09.12.2026.")


def task_status(task):
    return "Выполнено" if task.get("completed", False) else "В работе"


def is_overdue(task, today):
    if task.get("completed", False) or task["deadline"] == "Не указан":
        return False

    try:
        deadline = datetime.strptime(task["deadline"], "%d.%m.%Y").date()
    except ValueError:
        return False

    return deadline < today


def show_tasks(tasks, completed=None, subject=None, overdue=False):
    if not tasks:
        print("Заданий пока нет.")
        return

    today = date.today()
    shown = False
    for number, task in enumerate(tasks, start=1):
        if completed is not None and task.get("completed", False) != completed:
            continue
        if subject is not None and task["subject"].casefold() != subject.casefold():
            continue
        if overdue and not is_overdue(task, today):
            continue

        print(
            f"{number}. {task['title']} | Предмет: {task['subject']} | "
            f"Срок: {task['deadline']} | Статус: {task_status(task)}"
        )
        shown = True

    if not shown:
        if overdue:
            print("Просроченных заданий нет.")
        elif subject is not None:
            print("Заданий по этому предмету нет.")
        else:
            print("Заданий с таким статусом нет.")


def select_task(tasks):
    show_tasks(tasks)
    if not tasks:
        return None

    try:
        number = int(input("Номер задания (0 — отмена): ").strip())
    except ValueError:
        print("Введи номер задания.")
        return None

    if number == 0:
        return None
    if not 1 <= number <= len(tasks):
        print("Задания с таким номером нет.")
        return None

    return number - 1


try:
    tasks = load_tasks()
except (OSError, ValueError):
    print("Не удалось прочитать tasks.json.")
    raise SystemExit(1)


while True:
    print("\nМенеджер учебных задач")
    print("1. Показать задания")
    print("2. Добавить задание")
    print("3. Редактировать задание")
    print("4. Удалить задание")
    print("5. Изменить статус задания")
    print("6. Показать задания по статусу")
    print("7. Показать задания по предмету")
    print("8. Показать просроченные задания")
    print("0. Выйти")

    choice = input("Выбери пункт: ").strip()

    if choice == "1":
        show_tasks(tasks)

    elif choice == "2":
        title = input("Название задания: ").strip()
        if not title:
            print("Введи название задания.")
            continue

        subject = input("Предмет: ").strip() or "Не указан"
        deadline = read_deadline()
        task = {
            "title": title,
            "subject": subject,
            "deadline": deadline,
            "completed": False,
        }
        new_tasks = tasks + [task]

        try:
            save_tasks(new_tasks)
        except OSError:
            print("Не удалось сохранить задание.")
            continue

        tasks = new_tasks
        print("Задание добавлено.")

    elif choice == "3":
        index = select_task(tasks)
        if index is None:
            continue

        task = tasks[index]
        print("Enter оставляет прежнее значение. Минус убирает предмет или срок.")

        title = input(f"Название [{task['title']}]: ").strip() or task["title"]
        subject = input(f"Предмет [{task['subject']}]: ").strip() or task["subject"]
        if subject == "-":
            subject = "Не указан"

        deadline = read_deadline(task["deadline"])
        new_tasks = tasks.copy()
        new_tasks[index] = {
            **task,
            "title": title,
            "subject": subject,
            "deadline": deadline,
        }

        try:
            save_tasks(new_tasks)
        except OSError:
            print("Не удалось сохранить изменения.")
            continue

        tasks = new_tasks
        print("Задание изменено.")

    elif choice == "4":
        index = select_task(tasks)
        if index is None:
            continue

        title = tasks[index]["title"]
        answer = input(f"Удалить «{title}»? (д/н): ").strip().lower()
        if answer != "д":
            print("Удаление отменено.")
            continue

        new_tasks = tasks.copy()
        del new_tasks[index]

        try:
            save_tasks(new_tasks)
        except OSError:
            print("Не удалось сохранить список после удаления.")
            continue

        tasks = new_tasks
        print("Задание удалено.")

    elif choice == "5":
        index = select_task(tasks)
        if index is None:
            continue

        task = tasks[index]
        updated_task = {**task, "completed": not task.get("completed", False)}
        new_tasks = tasks.copy()
        new_tasks[index] = updated_task

        try:
            save_tasks(new_tasks)
        except OSError:
            print("Не удалось сохранить статус.")
            continue

        tasks = new_tasks
        print(f"Новый статус: {task_status(updated_task)}.")

    elif choice == "6":
        status = input("1 — в работе, 2 — выполнено, 0 — отмена: ").strip()
        if status == "0":
            continue
        if status not in ("1", "2"):
            print("Введи 1, 2 или 0.")
            continue

        show_tasks(tasks, completed=(status == "2"))

    elif choice == "7":
        subject = input("Название предмета (Enter — отмена): ").strip()
        if subject:
            show_tasks(tasks, subject=subject)

    elif choice == "8":
        show_tasks(tasks, overdue=True)

    elif choice == "0":
        break

    else:
        print("Введи 1, 2, 3, 4, 5, 6, 7, 8 или 0.")