"""Тесты запуска ассемблера и интерпретатора из командной строки."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from uvm import asm_cli, vm_cli

ARGPARSE_EXIT_CODE = 2


class CliTestCase(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.source = self.path("program.asm")
        self.binary = self.path("program.bin")
        self.dump = self.path("dump.xml")

    def path(self, name):
        return Path(self.directory.name) / name

    def call(self, module, arguments):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out):
            with contextlib.redirect_stderr(err):
                code = module.main([str(a) for a in arguments])
        return code, out.getvalue(), err.getvalue()


class AssemblerCliTest(CliTestCase):
    def assemble(self, text, *flags):
        self.source.write_text(text, encoding="utf-8")
        return self.call(asm_cli, [self.source, self.binary, *flags])

    def test_binary_file_and_size(self):
        code, out, _ = self.assemble("load 14\nread")
        self.assertEqual(code, asm_cli.EXIT_OK)
        self.assertEqual(self.binary.read_bytes(), b"\x02\x0e\x00\x8f")
        self.assertIn("4 байт", out)

    def test_test_mode_prints_bytes(self):
        text = "load 14\nread\nwrite 127\nbitreverse 132"
        _, out, _ = self.assemble(text, "--test")
        expected = [
            "0x02, 0x0E, 0x00",
            "0x8F",
            "0x13, 0x7F, 0x00",
            "0x1A, 0x84, 0x00",
        ]
        self.assertEqual(out.splitlines()[:4], expected)

    def test_test_mode_prints_fields(self):
        _, out, _ = self.assemble("load 14\nread", "--test", "--fields")
        self.assertEqual(out.splitlines()[:2], ["A=2, B=14", "A=143"])

    def test_no_listing_without_test_mode(self):
        _, out, _ = self.assemble("load 14")
        self.assertEqual(len(out.splitlines()), 1)

    def test_error_in_source(self):
        code, _, err = self.assemble("oops")
        self.assertEqual(code, asm_cli.EXIT_ERROR)
        self.assertIn("строка 1", err)
        self.assertFalse(self.binary.exists())

    def test_missing_source_file(self):
        code, _, err = self.call(asm_cli, [self.source, self.binary])
        self.assertEqual(code, asm_cli.EXIT_ERROR)
        self.assertIn("Ошибка", err)

    def test_missing_arguments(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as context:
                asm_cli.main([])
        self.assertEqual(context.exception.code, ARGPARSE_EXIT_CODE)


class InterpreterCliTest(CliTestCase):
    def execute(self, text, first, last):
        self.source.write_text(text, encoding="utf-8")
        self.call(asm_cli, [self.source, self.binary])
        arguments = [self.binary, self.dump, "--range", first, last]
        return self.call(vm_cli, arguments)

    def test_dump_is_written(self):
        code, _, _ = self.execute("load 9\nwrite 3", 2, 4)
        self.assertEqual(code, vm_cli.EXIT_OK)
        text = self.dump.read_text(encoding="utf-8")
        self.assertIn('<cell address="3">9</cell>', text)
        self.assertIn('<cell address="2">0</cell>', text)

    def test_bad_range(self):
        code, _, err = self.execute("load 9", 5, 1)
        self.assertEqual(code, vm_cli.EXIT_ERROR)
        self.assertIn("диапазон", err)

    def test_missing_binary(self):
        arguments = [self.binary, self.dump, "--range", 0, 1]
        code, _, _ = self.call(vm_cli, arguments)
        self.assertEqual(code, vm_cli.EXIT_ERROR)

    def test_range_is_required(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as context:
                vm_cli.main([str(self.binary), str(self.dump)])
        self.assertEqual(context.exception.code, ARGPARSE_EXIT_CODE)


if __name__ == "__main__":
    unittest.main()
