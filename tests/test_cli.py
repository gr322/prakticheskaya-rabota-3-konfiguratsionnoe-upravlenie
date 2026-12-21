import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


def invoke(module, source, target, *options):
    return subprocess.run(
        [sys.executable, "-m", "src." + module,
         "-i", source, "-o", target, *options],
        capture_output=True, text=True, encoding="utf-8"
    )


class CommandLine(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.binary = Path(folder.name, "program.bin")
        self.target = Path(folder.name, "dump.csv")
        self.target.write_bytes(b"old")

    def test_listing(self):
        result = invoke("assembler", "examples/spec.csv", self.binary, "-t")
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual(lines[0], "Размер файла в байтах: 24")
        self.assertEqual(self.binary.stat().st_size, 24)
        self.assertEqual(lines[1], "0x34, 0x0D, 0x02, 0x00, 0x00, 0x00")
        self.assertEqual(len(lines), 5)

    def test_single_address(self):
        result = invoke("assembler", "examples/vector3.csv", self.binary)
        self.assertEqual(result.returncode, 0, result.stderr)
        result = invoke("interpreter", self.binary, self.target,
                        "--start", "104", "--end", "104")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.target.read_bytes(), b"address,value\n104,-43\n")

    def test_same_file(self):
        self.target.write_bytes(b"LOAD,R1,1\n")
        result = invoke("assembler", self.target, self.target)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.target.read_bytes(), b"LOAD,R1,1\n")

    def test_interpreter_errors(self):
        valid = bytes.fromhex("34 0D 02 00 00 00")
        for code, first, last in [(valid, 2, 1), (valid[:-1], 0, 1)]:
            with self.subTest(code=code):
                self.binary.write_bytes(code)
                result = invoke("interpreter", self.binary, self.target,
                                "--start", str(first), "--end", str(last))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Ошибка", result.stderr)
                self.assertEqual(self.target.read_bytes(), b"old")
