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
                print(f"{number}. {task}")
    elif choice == "2":
        title = input("Название задания: ").strip()
        if title:
            tasks.append(title)
            print("Задание добавлено.")
        else:
            print("Введи название задания.")
    elif choice == "0":
        break
    else:
        print("Введи 1, 2 или 0.")