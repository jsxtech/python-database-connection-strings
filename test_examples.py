import re
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from db_connections import EXAMPLES


class ReferenceTests(unittest.TestCase):
    def test_snippets_compile_independently(self):
        sections = re.split(r"^# --- (.+?) ---$", EXAMPLES, flags=re.MULTILINE)
        self.assertGreater(len(sections) // 2, 200)
        for name, code in zip(sections[1::2], sections[2::2]):
            with self.subTest(name=name):
                compile(code, name, "exec")

    def test_sqlite(self):
        code = EXAMPLES.split("# --- SQLite ---")[1].split("# ---")[0]
        with TemporaryDirectory() as directory:
            path = Path(directory) / "database.db"
            scope = {}
            exec(code.replace('"database.db"', repr(str(path))), scope)
            with closing(scope["conn"]) as connection:
                self.assertTrue(path.exists())
                self.assertEqual(connection.execute("SELECT 1").fetchone(), (1,))
