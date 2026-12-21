import io
import unittest
from pathlib import Path

from src.parser import parse


class Parsing(unittest.TestCase):
    def test_reference(self):
        with Path("examples/spec.csv").open() as stream:
            actual = [cmd.fields() for cmd in parse(stream)]
        self.assertEqual(actual, [
            "A=52, B=13, C=32",
            "A=60, B=790, C=15, D=15",
            "A=169, B=15, C=371",
            "A=88, B=727, C=6, D=15",
        ])

    def test_csv(self):
        source = io.StringIO('load, "r0", "7"')
        self.assertEqual(parse(source)[0].operands, (0, 7))

    def test_bad_rows(self):
        cases = ["", "JUMP,1", "LOAD,0", "NOT,0,1,2,3", "READ,0,0,",
                 "LOAD,R16,1", "LOAD,0,33554432", "STORE,1,1073741824",
                 "NOT,4096,0,1", "READ,-1,0,0", "STORE,R0,R1", 'LOAD,"1']
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                parse(io.StringIO(case))

    def test_line(self):
        with self.assertRaisesRegex(ValueError, "Строка 3"):
            parse(io.StringIO("LOAD,0,1\n\nNOT,0,16,0"))
