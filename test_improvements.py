import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path


class ImprovementsTests(unittest.TestCase):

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

    def test_sort_by_deadline(self):
        self.run_program([
            "2", "Позднее задание", "Физика", "20.12.2026",
            "2", "Задание без срока", "Математика", "",
            "2", "Раннее задание", "Информатика", "09.12.2026",
            "0"
        ])

        output = self.run_program(["10", "0"])

        early = output.index("3. Раннее задание")
        late = output.index("1. Позднее задание")
        no_deadline = output.index("2. Задание без срока")

        self.assertLess(early, late)
        self.assertLess(late, no_deadline)

    def test_sort_empty_list(self):
        output = self.run_program(["10", "0"])
        self.assertIn("Заданий пока нет.", output)

    def test_statistics(self):
        yesterday = (date.today() - timedelta(days=1)).strftime("%d.%m.%Y")

        output = self.run_program([
            "2", "Первое задание", "Физика", yesterday,
            "2", "Второе задание", "Математика", "",
            "2", "Третье задание", "Информатика", "",
            "2", "Четвертое задание", "Физика", "",
            "5", "2",
            "5", "3",
            "11",
            "0"
        ])

        self.assertIn("Всего заданий: 4", output)
        self.assertIn("Выполнено: 2", output)
        self.assertIn("В работе: 2", output)
        self.assertIn("Просрочено: 1", output)
        self.assertIn("Процент выполнения: 50.0%", output)

    def test_empty_statistics(self):
        output = self.run_program(["11", "0"])

        self.assertIn("Всего заданий: 0", output)
        self.assertIn("Выполнено: 0", output)
        self.assertIn("В работе: 0", output)
        self.assertIn("Просрочено: 0", output)
        self.assertIn("Процент выполнения: 0.0%", output)

    def test_all_tasks_completed(self):
        output = self.run_program([
            "2", "Лабораторная", "Физика", "01.01.2000",
            "5", "1",
            "11",
            "0"
        ])

        self.assertIn("Всего заданий: 1", output)
        self.assertIn("Выполнено: 1", output)
        self.assertIn("В работе: 0", output)
        self.assertIn("Просрочено: 0", output)
        self.assertIn("Процент выполнения: 100.0%", output)


if __name__ == "__main__":
    unittest.main()