import unittest
from pathlib import Path

from tests.test_machine import run


class Inversion(unittest.TestCase):
    def test_double_not(self):
        machine = run(Path("examples/invert.csv").read_text())
        self.assertEqual([machine.read(i) for i in [103, 104, 105]],
                         [42, -43, 42])

    def test_zero(self):
        vm = run("NOT,100,0,15\nSTORE,15,101")
        self.assertEqual(vm.read(101), -1)

    def test_same_register(self):
        vm = run("LOAD,6,100\nLOAD,2,7\nSTORE,2,827\nNOT,727,6,6")
        self.assertEqual(vm.registers[6], -8)

    def test_largest_constant(self):
        vm = run("LOAD,1,33554431\nSTORE,1,100\nNOT,100,0,2")
        self.assertEqual(vm.registers[2], -33554432)

    def test_negative_address(self):
        with self.assertRaisesRegex(ValueError, "адрес -1"):
            run("NOT,99,0,1\nREAD,0,1,0")

    def test_signed_read(self):
        vm = run("NOT,10,0,1\nSTORE,1,10\nREAD,10,0,2")
        self.assertEqual(vm.registers[2], -1)
