import random
import unittest
from pathlib import Path

from src.codec import SIZE, decode, encode
from src.isa import WIDTHS, Instruction, Op
from src.parser import parse


REFERENCE = bytes.fromhex(
    "34 0D 02 00 00 00 "
    "3C 16 F3 0F 00 00 "
    "A9 3F 17 00 00 00 "
    "58 D7 62 0F 00 00"
)


class Encoding(unittest.TestCase):
    def test_exact_bytes(self):
        with Path("examples/spec.csv").open() as stream:
            commands = parse(stream)
        self.assertEqual(b"".join(map(encode, commands)), REFERENCE)

    def test_decode(self):
        with Path("examples/spec.csv").open() as stream:
            commands = parse(stream)
        blocks = range(0, len(REFERENCE), SIZE)
        actual = [decode(REFERENCE[i:i + SIZE]) for i in blocks]
        self.assertEqual(actual, commands)

    def test_boundaries(self):
        for op, widths in WIDTHS.items():
            for top in [False, True]:
                args = tuple((1 << w) - 1 if top else 0 for w in widths)
                cmd = Instruction(op, args)
                self.assertEqual(decode(encode(cmd)), cmd)

    def test_random(self):
        generator = random.Random(21)
        for op, widths in WIDTHS.items():
            for _ in range(500):
                args = tuple(generator.getrandbits(w) for w in widths)
                cmd = Instruction(op, args)
                self.assertEqual(decode(encode(cmd)), cmd)

    def test_invalid_binary(self):
        for block in [b"", bytes(SIZE), b"\x34" + b"\xff" * 5]:
            with self.subTest(block=block), self.assertRaises(ValueError):
                decode(block)

    def test_invalid_operands(self):
        with self.assertRaises(ValueError):
            Instruction(Op.STORE, (0, -1))
        with self.assertRaises(ValueError):
            Instruction(Op.READ, (1, 2))
