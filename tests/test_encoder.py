"""Тесты кодирования и декодирования машинного кода (этап 2)."""

import unittest

from uvm.assembler import assemble
from uvm.encoder import decode_at, decode_program, encode, encode_program
from uvm.errors import DecodeError
from uvm.formatting import format_bytes
from uvm.isa import Instruction

SPEC_CASES = (
    ("load 14", b"\x02\x0e\x00", "0x02, 0x0E, 0x00"),
    ("read", b"\x8f", "0x8F"),
    ("write 127", b"\x13\x7f\x00", "0x13, 0x7F, 0x00"),
    ("bitreverse 132", b"\x1a\x84\x00", "0x1A, 0x84, 0x00"),
)


class SpecificationTest(unittest.TestCase):
    def test_bytes_of_every_test(self):
        for line, expected, _ in SPEC_CASES:
            with self.subTest(line=line):
                self.assertEqual(encode(assemble(line)[0]), expected)

    def test_text_format_of_every_test(self):
        for line, expected, text in SPEC_CASES:
            with self.subTest(line=line):
                self.assertEqual(format_bytes(expected), text)


class BoundaryTest(unittest.TestCase):
    def test_largest_operands(self):
        cases = {
            "load 1023": b"\x02\xff\x03",
            "write 2047": b"\x13\xff\x07",
            "bitreverse 511": b"\x1a\xff\x01",
        }
        for line, expected in cases.items():
            with self.subTest(line=line):
                self.assertEqual(encode(assemble(line)[0]), expected)

    def test_program_size(self):
        program = assemble("load 1\nread\nwrite 2\nbitreverse 3")
        self.assertEqual(len(encode_program(program)), 10)


class DecodeTest(unittest.TestCase):
    def test_round_trip(self):
        program = assemble("load 1023\nread\nwrite 2047\nbitreverse 511")
        self.assertEqual(decode_program(encode_program(program)), program)

    def test_decode_at_returns_size(self):
        instruction, size = decode_at(b"\x8f\x02\x0e\x00", 1)
        self.assertEqual(instruction, Instruction(2, 14))
        self.assertEqual(size, 3)

    def test_unknown_opcode(self):
        with self.assertRaises(DecodeError):
            decode_program(b"\xff")

    def test_truncated_instruction(self):
        with self.assertRaises(DecodeError):
            decode_program(b"\x02\x0e")

    def test_empty_code(self):
        self.assertEqual(decode_program(b""), [])


if __name__ == "__main__":
    unittest.main()
