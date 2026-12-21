import io
import unittest
from pathlib import Path

from src.codec import encode
from src.machine import MAX_ADDRESS, Machine
from src.parser import parse


def run(source):
    program = parse(io.StringIO(source))
    machine = Machine(b"".join(map(encode, program)))
    machine.run()
    return machine


class Execution(unittest.TestCase):
    def test_copy(self):
        machine = run(Path("examples/copy.csv").read_text())
        data = [machine.read(i) for i in range(100, 108)]
        self.assertEqual(data, [7, 0, 42, 1024] * 2)

    def test_last_cell(self):
        vm = run(f"LOAD,15,33554431\nSTORE,15,{MAX_ADDRESS}")
        self.assertEqual(vm.read(MAX_ADDRESS), 33554431)
        self.assertEqual(vm.read(MAX_ADDRESS - 1), 0)

    def test_shared_memory(self):
        vm = run("LOAD,1,7\nREAD,0,0,2\nSTORE,2,100")
        self.assertEqual(vm.read(100), 0x7134)

    def test_overwrite_next_command(self):
        vm = run("LOAD,1,7\nREAD,0,0,2\nSTORE,2,3\nLOAD,1,99")
        self.assertEqual(vm.registers[1], 7)
        self.assertEqual(vm.read(3), vm.read(0))

    def test_indexed(self):
        vm = run("LOAD,0,32\nSTORE,0,4127\nREAD,4095,0,0")
        self.assertEqual(vm.registers[0], 32)

    def test_bad_address(self):
        for address in [-1, MAX_ADDRESS + 1]:
            with self.assertRaises(ValueError):
                Machine(bytes(6)).read(address)

    def test_bad_program(self):
        for code in [b"", bytes(7), bytes(6)]:
            with self.assertRaises(ValueError):
                Machine(code).run()
