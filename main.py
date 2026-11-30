while True:
    print("\nМенеджер учебных задач")
    print("1. Показать задания")
    print("0. Выйти")

    choice = input("Выбери пункт: ").strip()

    if choice == "1":
        print("Заданий пока нет.")
    elif choice == "0":
        break
    else:
        print("Введи 1 или 0.")