"""Тесты интерпретатора и операции bitreverse (этапы 3 и 4)."""

import unittest

from uvm.assembler import assemble
from uvm.encoder import encode_program
from uvm.errors import DecodeError, ExecutionError
from uvm.interpreter import Machine, reverse_bits
from uvm.isa import WORD_BITS


HUGE_ACCUMULATOR = "load 1\nwrite 1\nload 1\nbitreverse 0\n"


def run(text):
    """Собирает и выполняет программу, возвращает состояние машины."""
    machine = Machine(encode_program(assemble(text)))
    machine.run()
    return machine


def reference_reverse(value):
    """Эталонный переворот бит обычным циклом для сверки."""
    result = 0
    for _ in range(WORD_BITS):
        result = (result << 1) | (value & 1)
        value >>= 1
    return result


class BasicCommandsTest(unittest.TestCase):
    def test_load_sets_accumulator(self):
        self.assertEqual(run("load 14").accumulator, 14)

    def test_write_stores_accumulator(self):
        self.assertEqual(run("load 9\nwrite 127").data[127], 9)

    def test_read_uses_accumulator_as_address(self):
        machine = run("load 9\nwrite 50\nload 50\nread")
        self.assertEqual(machine.accumulator, 9)

    def test_empty_program(self):
        self.assertEqual(run("").accumulator, 0)

    def test_copy_array(self):
        text = "load 5\nwrite 10\nload 6\nwrite 11\n"
        text += "load 10\nread\nwrite 20\nload 11\nread\nwrite 21"
        machine = run(text)
        self.assertEqual(machine.data[20:22], [5, 6])
        self.assertEqual(machine.data[10:12], [5, 6])


class MemoryModelTest(unittest.TestCase):
    def test_code_and_data_are_separate(self):
        code = encode_program(assemble("load 7\nwrite 0"))
        machine = Machine(code)
        machine.run()
        self.assertEqual(machine.code, code)
        self.assertEqual(machine.data[0], 7)

    def test_read_outside_memory(self):
        with self.assertRaises(ExecutionError):
            run(HUGE_ACCUMULATOR + "read")

    def test_bitreverse_address_outside_memory(self):
        with self.assertRaises(ExecutionError):
            run(HUGE_ACCUMULATOR + "bitreverse 0")

    def test_broken_binary(self):
        with self.assertRaises(DecodeError):
            Machine(b"\x02\x01").run()


class BitReverseTest(unittest.TestCase):
    def test_reverse_bits_function(self):
        for value in (0, 1, 2, 3, 255, 1023, 0xDEADBEEF, 0xFFFFFFFF):
            with self.subTest(value=value):
                self.assertEqual(reverse_bits(value), reference_reverse(value))

    def test_one_becomes_highest_bit(self):
        self.assertEqual(reverse_bits(1), 1 << (WORD_BITS - 1))

    def test_command_with_offset(self):
        text = "load 1\nwrite 51\nload 50\nbitreverse 1\nwrite 60"
        self.assertEqual(run(text).data[60], 1 << (WORD_BITS - 1))

    def test_command_with_zero_offset(self):
        text = "load 3\nwrite 50\nload 50\nbitreverse 0\nwrite 60"
        self.assertEqual(run(text).data[60], 0xC0000000)

    def test_double_reverse_is_identity(self):
        text = "load 123\nwrite 10\nload 10\nbitreverse 0\nwrite 11\n"
        text += "load 11\nbitreverse 0\nwrite 12"
        self.assertEqual(run(text).data[12], 123)

    def test_zero_stays_zero(self):
        self.assertEqual(run("load 5\nbitreverse 0").accumulator, 0)


if __name__ == "__main__":
    unittest.main()
