import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from Logic.Files.CsvTable import CSV_LOGIC_DIR, HEADER_ROWS, data_rows, read_rows

REPO_ROOT = Path(__file__).resolve().parents[1]


class CsvTableTests(unittest.TestCase):
    def test_assets_directory_exists(self):
        self.assertTrue(CSV_LOGIC_DIR.is_dir())

    def test_read_rows_returns_header_and_data(self):
        rows = read_rows("cards.csv")
        self.assertGreater(len(rows), 400)
        self.assertEqual(rows[0][0], "Name")
        self.assertTrue(all(isinstance(row, list) for row in rows))

    def test_data_rows_skips_header_rows(self):
        rows = read_rows("cards.csv")
        self.assertEqual(data_rows("cards.csv"), rows[HEADER_ROWS:])

    def test_missing_table_raises_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            read_rows("does_not_exist.csv")

    def test_loading_does_not_depend_on_working_directory(self):
        with tempfile.TemporaryDirectory() as workdir:
            env = dict(os.environ)
            env["PYTHONPATH"] = str(REPO_ROOT)
            result = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "from Logic.Files.CsvTable import data_rows; "
                    "print(len(data_rows('characters.csv')))",
                ],
                cwd=workdir,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "143")


if __name__ == "__main__":
    unittest.main()
