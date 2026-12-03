"""Тесты ассемблера (этап 1): перевод текста во внутренний вид."""

import unittest

from uvm.assembler import assemble
from uvm.errors import AssemblerError
from uvm.formatting import format_fields
from uvm.isa import Instruction


def fields(text):
    """Разбирает одну строку и возвращает поля команды текстом."""
    return format_fields(assemble(text)[0])


class SpecificationTest(unittest.TestCase):
    def test_load_constant(self):
        self.assertEqual(fields("load 14"), "A=2, B=14")

    def test_read(self):
        self.assertEqual(fields("read"), "A=143")

    def test_write(self):
        self.assertEqual(fields("write 127"), "A=19, B=127")

    def test_bitreverse(self):
        self.assertEqual(fields("bitreverse 132"), "A=26, B=132")


class SyntaxTest(unittest.TestCase):
    def test_internal_representation(self):
        result = assemble("load 1\nread")
        self.assertEqual(result, [Instruction(2, 1), Instruction(143)])

    def test_comments_and_empty_lines(self):
        text = "; header\n\nload 5 ; five\n   \n; end\nread"
        self.assertEqual(len(assemble(text)), 2)

    def test_empty_text(self):
        self.assertEqual(assemble(""), [])

    def test_mnemonic_case_is_ignored(self):
        self.assertEqual(fields("LOAD 3"), "A=2, B=3")

    def test_hex_and_binary_operands(self):
        self.assertEqual(fields("write 0x7F"), "A=19, B=127")
        self.assertEqual(fields("load 0b101"), "A=2, B=5")

    def test_comma_between_mnemonic_and_argument(self):
        self.assertEqual(fields("load, 7"), "A=2, B=7")


class OperandRangeTest(unittest.TestCase):
    def test_limits_are_accepted(self):
        for line in ("load 1023", "write 2047", "bitreverse 511", "load 0"):
            with self.subTest(line=line):
                self.assertEqual(len(assemble(line)), 1)

    def test_over_limits_are_rejected(self):
        for line in ("load 1024", "write 2048", "bitreverse 512"):
            with self.subTest(line=line):
                with self.assertRaises(AssemblerError):
                    assemble(line)

    def test_negative_operand(self):
        with self.assertRaises(AssemblerError):
            assemble("load -1")


class ErrorTest(unittest.TestCase):
    def test_unknown_mnemonic(self):
        with self.assertRaises(AssemblerError):
            assemble("jump 1")

    def test_missing_operand(self):
        with self.assertRaises(AssemblerError):
            assemble("load")

    def test_extra_operand(self):
        with self.assertRaises(AssemblerError):
            assemble("read 1")

    def test_two_operands(self):
        with self.assertRaises(AssemblerError):
            assemble("write 1 2")

    def test_not_a_number(self):
        with self.assertRaises(AssemblerError):
            assemble("load abc")

    def test_error_contains_line_number(self):
        with self.assertRaises(AssemblerError) as context:
            assemble("load 1\nread\nbad")
        self.assertIn("строка 3", str(context.exception))


if __name__ == "__main__":
    unittest.main()
