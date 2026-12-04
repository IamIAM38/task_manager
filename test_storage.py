import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class StorageValidationTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

        shutil.copy(
            Path(__file__).with_name("main.py"),
            self.folder / "main.py"
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def check_invalid_storage(self, content):
        file = self.folder / "tasks.json"
        file.write_text(content, encoding="utf-8")

        result = subprocess.run(
            [sys.executable, "main.py"],
            input="1\n0\n",
            capture_output=True,
            encoding="utf-8",
            cwd=self.folder,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            timeout=10
        )

        self.assertEqual(result.returncode, 1)
        self.assertIn("Не удалось прочитать tasks.json.", result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(file.read_text(encoding="utf-8"), content)

    def test_broken_json(self):
        self.check_invalid_storage("{broken json")

    def test_wrong_storage_type(self):
        self.check_invalid_storage('{"title": "Отчёт"}')

    def test_missing_task_fields(self):
        self.check_invalid_storage('[{"title": "Отчёт"}]')

    def test_wrong_field_type(self):
        self.check_invalid_storage(
            '[{"title": 123, "subject": "Физика", "deadline": "Не указан"}]'
        )


if __name__ == "__main__":
    unittest.main()