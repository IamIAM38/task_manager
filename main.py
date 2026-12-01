from datetime import datetime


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


tasks = []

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

        tasks.append({
            "title": title,
            "subject": subject,
            "deadline": deadline,
        })
        print("Задание добавлено.")

    elif choice == "0":
        break

    else:
        print("Введи 1, 2 или 0.")