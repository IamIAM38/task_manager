import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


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
            "4", "1", "д",
            "0"
        ])

        self.assertEqual(self.read_tasks(), [])

    def test_cancel_delete(self):
        self.run_program([
            "2", "Отчёт", "Физика", "",
            "4", "1", "н",
            "0"
        ])

        self.assertEqual(len(self.read_tasks()), 1)

    def test_complete_task(self):
        self.run_program([
            "2", "Лабораторная", "Физика", "",
            "5", "1",
            "0"
        ])

        self.assertTrue(self.read_tasks()[0]["completed"])

    def test_reopen_task(self):
        self.run_program([
            "2", "Лабораторная", "Физика", "",
            "5", "1",
            "5", "1",
            "0"
        ])

        self.assertFalse(self.read_tasks()[0]["completed"])


if __name__ == "__main__":
    unittest.main()