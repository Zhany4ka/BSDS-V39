import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_DIRS = {".git", "__pycache__", ".venv", "venv"}


def python_sources():
    for path in sorted(REPO_ROOT.rglob("*.py")):
        if EXCLUDED_DIRS.intersection(path.parts):
            continue
        yield path


class CompileTests(unittest.TestCase):
    def test_all_sources_compile_with_current_interpreter(self):
        sources = list(python_sources())
        self.assertGreater(len(sources), 80)
        for path in sources:
            with self.subTest(path=str(path.relative_to(REPO_ROOT))):
                source = path.read_text(encoding="utf-8")
                compile(source, str(path), "exec")


if __name__ == "__main__":
    unittest.main()
