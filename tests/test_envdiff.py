import tempfile
import unittest
from pathlib import Path

from envdiff.core import compare, parse_env
from envdiff.cli import main


class T(unittest.TestCase):
    def test_parse(self):
        d = parse_env('# c\nA=1\nexport B="two"\n\nC=\nbad line\n')
        self.assertEqual(d, {"A": "1", "B": "two", "C": ""})

    def test_compare(self):
        m, e, em = compare({"A": "x", "B": "y"}, {"A": "", "C": "z"})
        self.assertEqual((m, e, em), (["B"], ["C"], ["A"]))

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            r, t = Path(d, "r"), Path(d, "t")
            r.write_text("A=1\nB=2\n")
            t.write_text("A=1\n")
            self.assertEqual(main([str(r), str(t)]), 1)
            t.write_text("A=1\nB=9\n")
            self.assertEqual(main([str(r), str(t)]), 0)
            self.assertEqual(main([str(r), str(Path(d, "nope"))]), 2)

    def test_cli_utf8_bom(self):
        # Editors such as Windows Notepad may save files with a UTF-8 BOM;
        # it must not become part of the first key.
        with tempfile.TemporaryDirectory() as d:
            r, t = Path(d, "r"), Path(d, "t")
            r.write_bytes(b"A=1\nB=2\n")
            t.write_bytes(b"\xef\xbb\xbfA=1\nB=2\n")
            self.assertEqual(main([str(r), str(t)]), 0)
            self.assertEqual(main([str(t), str(r)]), 0)


if __name__ == "__main__":
    unittest.main()
