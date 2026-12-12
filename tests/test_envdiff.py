import tempfile
import unittest
from pathlib import Path

from envdiff.core import compare, parse_env
from envdiff.cli import main


class T(unittest.TestCase):
    def test_parse(self):
        d = parse_env('# c\nA=1\nexport B="two"\n\nC=\nbad line\n')
        self.assertEqual(d, {"A": "1", "B": "two", "C": ""})

    def test_parse_export_with_tab_or_extra_spaces(self):
        d = parse_env('export\tA=1\nexport   B=2\nexportC=3\n')
        self.assertEqual(d, {"A": "1", "B": "2", "exportC": "3"})

    def test_parse_multiline_quoted_value(self):
        d = parse_env('K="-----BEGIN KEY-----\nMIIEvQ==\n-----END KEY-----"\nB=1\n')
        self.assertEqual(set(d), {"K", "B"})
        self.assertEqual(d["K"], "-----BEGIN KEY-----\nMIIEvQ==\n-----END KEY-----")
        # Closing quote followed by a comment stays a single-line value.
        self.assertEqual(set(parse_env('A="x" # note\nB=1\n')), {"A", "B"})
        # An unterminated quote does not swallow the rest of the file.
        self.assertEqual(set(parse_env('A="x\nB=1\n')), {"A", "B"})

    def test_parse_inline_comments(self):
        d = parse_env('A= # todo\nB=#x\nC=abc # note\nD=a#b\nE="" # note\nF="x # y" # z\n')
        self.assertEqual(d, {"A": "", "B": "", "C": "abc", "D": "a#b", "E": "", "F": "x # y"})
        _, _, empty = compare({"A": "1", "E": "1"}, d)
        self.assertEqual(empty, ["A", "E"])

    def test_cli_json(self):
        import contextlib
        import io
        import json
        with tempfile.TemporaryDirectory() as d:
            r, t = Path(d, "r"), Path(d, "t")
            r.write_text("A=1\nB=2\nC=3\n")
            t.write_text("A=\nC=3\nD=secret\n")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["--json", str(r), str(t)]), 1)
            data = json.loads(out.getvalue())
            self.assertEqual(data, {"missing": ["B"], "empty": ["A"], "extra": ["D"]})
            self.assertNotIn("secret", out.getvalue())

    def test_cli_non_utf8(self):
        # A Latin-1 encoded value must not crash the comparison.
        with tempfile.TemporaryDirectory() as d:
            r, t = Path(d, "r"), Path(d, "t")
            r.write_bytes(b"A=caf\xe9\nB=2\n")
            t.write_bytes(b"A=caf\xe9\n")
            self.assertEqual(main([str(r), str(t)]), 1)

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
