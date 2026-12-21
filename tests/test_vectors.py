import io
import unittest
from pathlib import Path

from src.codec import encode
from src.interpreter import dump
from src.isa import Op
from src.machine import Machine
from src.parser import parse


VECTORS = (
    (0, 1, 2, 3, 4, 5, 6),
    (1, 2, 4, 8, 16, 32, 64),
    (33554431, 0, 65535, 255, 42, 16777216, 1234567),
)
FIRST = 100
COUNT = 7
LAST = FIRST + COUNT - 1


class Vectors(unittest.TestCase):
    def check_program(self, name, vector):
        with Path("examples", name).open(encoding="utf-8") as source:
            program = parse(source)
        vm = Machine(b"".join(map(encode, program)))
        before = vm.memory.copy()
        inputs = dict(enumerate(vector, FIRST))
        outputs = {i: -x - 1 for i, x in inputs.items()}
        count = 0
        for pc in range(vm.length):
            command = vm.fetch(pc)
            if command.op == Op.NOT:
                if not count:
                    self.assertEqual(vm.memory, before | inputs)
                count += 1
            vm.execute(command)
        self.assertEqual(count, COUNT)
        self.assertEqual(vm.memory, before | outputs)
        stream = io.BytesIO()
        dump(stream, vm, FIRST, LAST)
        self.assertEqual(stream.getvalue(), Path("results", name).read_bytes())

    def test_in_place(self):
        for number, vector in enumerate(VECTORS, 1):
            with self.subTest(number=number):
                self.check_program(f"vector{number}.csv", vector)
