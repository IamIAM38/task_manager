import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from openpyxl import load_workbook


class TaskManagerTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

        shutil.copy(
            Path(__file__).with_name("main.py"),
            self.folder / "main.py"
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def run_program(self, commands):
        result = subprocess.run(
            [sys.executable, "main.py"],
            input="\n".join(commands) + "\n",
            capture_output=True,
            encoding="utf-8",
            cwd=self.folder,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            timeout=10
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def read_tasks(self):
        file = self.folder / "tasks.json"
        return json.loads(file.read_text(encoding="utf-8"))

    def test_empty_list(self):
        output = self.run_program(["1", "0"])
        self.assertIn("Заданий пока нет.", output)

    def test_add_task(self):
        self.run_program([
            "2", "Лабораторная работа", "Физика",
            "09.12.2026", "0"
        ])

        tasks = self.read_tasks()

        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["title"], "Лабораторная работа")
        self.assertEqual(tasks[0]["subject"], "Физика")
        self.assertEqual(tasks[0]["deadline"], "09.12.2026")
        self.assertFalse(tasks[0]["completed"])

    def test_load_saved_tasks(self):
        self.run_program([
            "2", "Отчёт", "Информатика",
            "09.12.2026", "0"
        ])

        output = self.run_program(["1", "0"])

        self.assertIn("Отчёт", output)
        self.assertIn("Информатика", output)
        self.assertIn("09.12.2026", output)

    def test_edit_task(self):
        self.run_program([
            "2", "Лаба 1", "Физика", "09.12.2026",
            "3", "1", "Лаба 2", "", "",
            "0"
        ])

        tasks = self.read_tasks()

        self.assertEqual(tasks[0]["title"], "Лаба 2")
        self.assertEqual(tasks[0]["subject"], "Физика")
        self.assertEqual(tasks[0]["deadline"], "09.12.2026")

    def test_delete_task(self):
        self.run_program([
            "2", "Отчёт", "Физика", "",
            "4", "1", "д", "0"
        ])

        self.assertEqual(self.read_tasks(), [])

    def test_cancel_delete(self):
        self.run_program([
            "2", "Отчёт", "Физика", "",
            "4", "1", "н", "0"
        ])

        self.assertEqual(len(self.read_tasks()), 1)

    def test_complete_task(self):
        self.run_program([
            "2", "Лабораторная", "Физика", "",
            "5", "1", "0"
        ])

        self.assertTrue(self.read_tasks()[0]["completed"])

    def test_reopen_task(self):
        self.run_program([
            "2", "Лабораторная", "Физика", "",
            "5", "1", "5", "1", "0"
        ])

        self.assertFalse(self.read_tasks()[0]["completed"])

    def test_filter_by_subject(self):
        self.run_program([
            "2", "Лаба по физике", "Физика", "",
            "2", "Пример по математике", "Математика", "",
            "0"
        ])

        output = self.run_program(["7", "физика", "0"])

        self.assertIn("Лаба по физике", output)
        self.assertNotIn("Пример по математике", output)

    def test_filter_by_status(self):
        self.run_program([
            "2", "Готовый отчёт", "Физика", "",
            "2", "Новая лабораторная", "Информатика", "",
            "5", "1", "0"
        ])

        output = self.run_program(["6", "2", "0"])

        self.assertIn("Готовый отчёт", output)
        self.assertNotIn("Новая лабораторная", output)

        output = self.run_program(["6", "1", "0"])

        self.assertIn("Новая лабораторная", output)
        self.assertNotIn("Готовый отчёт", output)

    def test_overdue_tasks(self):
        yesterday = (date.today() - timedelta(days=1)).strftime("%d.%m.%Y")
        tomorrow = (date.today() + timedelta(days=1)).strftime("%d.%m.%Y")
        today = date.today().strftime("%d.%m.%Y")

        self.run_program([
            "2", "Просроченный отчёт", "Физика", yesterday,
            "2", "Будущий отчёт", "Математика", tomorrow,
            "2", "Готовый отчёт", "Физика", yesterday,
            "2", "Задание без срока", "Информатика", "",
            "2", "Задание на сегодня", "Физика", today,
            "5", "3", "0"
        ])

        output = self.run_program(["8", "0"])

        self.assertIn("Просроченный отчёт", output)
        self.assertNotIn("Будущий отчёт", output)
        self.assertNotIn("Готовый отчёт", output)
        self.assertNotIn("Задание без срока", output)
        self.assertNotIn("Задание на сегодня", output)

    def test_invalid_deadline(self):
        output = self.run_program([
            "2", "Лабораторная", "Физика",
            "31.02.2026", "09.12.2026", "0"
        ])

        self.assertIn("Введи существующую дату", output)
        self.assertEqual(
            self.read_tasks()[0]["deadline"],
            "09.12.2026"
        )

    def test_empty_title(self):
        output = self.run_program(["2", "", "0"])

        self.assertIn("Введи название задания.", output)
        self.assertFalse((self.folder / "tasks.json").exists())

    def test_invalid_task_number(self):
        self.run_program([
            "2", "Отчёт", "Физика", "", "0"
        ])

        output = self.run_program(["3", "99", "0"])

        self.assertIn("Задания с таким номером нет.", output)
        self.assertEqual(len(self.read_tasks()), 1)

    def test_csv_export(self):
        self.run_program([
            "2", "Лабораторная работа", "Физика",
            "09.12.2026", "5", "1", "9", "0"
        ])

        file = self.folder / "tasks.csv"
        self.assertTrue(file.exists())

        with file.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.reader(stream, delimiter=";"))

        self.assertEqual(
            rows[0],
            ["Номер", "Название", "Предмет", "Срок сдачи", "Статус"]
        )

        self.assertEqual(
            rows[1],
            ["1", "Лабораторная работа", "Физика",
             "09.12.2026", "Выполнено"]
        )

    def test_excel_export(self):
        self.run_program([
            "2", "Лабораторная работа", "Физика",
            "09.12.2026", "9", "0"
        ])

        file = self.folder / "tasks.xlsx"
        self.assertTrue(file.exists())

        workbook = load_workbook(file)

        try:
            sheet = workbook.active

            self.assertEqual(sheet["B2"].value, "Лабораторная работа")
            self.assertEqual(sheet["C2"].value, "Физика")
            self.assertEqual(sheet["D2"].value, "09.12.2026")
            self.assertEqual(sheet["E2"].value, "В работе")
            self.assertTrue(sheet["A1"].font.bold)

            self.assertGreaterEqual(
                sheet.column_dimensions["B"].width,
                len("Лабораторная работа")
            )

            self.assertGreaterEqual(
                sheet.column_dimensions["D"].width,
                len("09.12.2026")
            )

        finally:
            workbook.close()

    def test_empty_export(self):
        output = self.run_program(["9", "0"])

        self.assertIn("Нет заданий для экспорта.", output)
        self.assertFalse((self.folder / "tasks.csv").exists())
        self.assertFalse((self.folder / "tasks.xlsx").exists())


if __name__ == "__main__":
    unittest.main()