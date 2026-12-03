"""Тесты готовых примеров программ из папки examples (этапы 2–5)."""

import unittest
from pathlib import Path

from uvm.assembler import assemble
from uvm.encoder import encode_program
from uvm.interpreter import Machine
from uvm.isa import WORD_BITS

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"
SPEC_BYTES = b"\x02\x0e\x00\x8f\x13\x7f\x00\x1a\x84\x00"
SOURCE_BASE = 100
RESULT_BASE = 200
VECTOR_LENGTH = 6
VECTORS = {
    "vector_a": [1, 2, 3, 4, 5, 6],
    "vector_b": [0, 1023, 256, 7, 8, 100],
    "vector_c": [255, 128, 64, 32, 16, 8],
}


def execute(name):
    """Загружает пример из examples/, выполняет и возвращает машину."""
    text = (EXAMPLES / f"{name}.asm").read_text(encoding="utf-8")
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


class ExamplesTest(unittest.TestCase):
    def test_spec_tests_file(self):
        text = (EXAMPLES / "spec_tests.asm").read_text(encoding="utf-8")
        self.assertEqual(encode_program(assemble(text)), SPEC_BYTES)

    def test_copy_array(self):
        data = execute("copy_array").data
        source = [11, 22, 33, 44, 55]
        self.assertEqual(data[100:105], source)
        self.assertEqual(data[200:205], source)

    def test_bitreverse_program(self):
        data = execute("bitreverse_test").data
        self.assertEqual(data[60], 0x80000000)
        self.assertEqual(data[61], 0xC0000000)

    def test_vectors(self):
        for name, values in VECTORS.items():
            with self.subTest(name=name):
                data = execute(name).data
                source = data[SOURCE_BASE:SOURCE_BASE + VECTOR_LENGTH]
                result = data[RESULT_BASE:RESULT_BASE + VECTOR_LENGTH]
                self.assertEqual(source, values)
                self.assertEqual(
                    result, [reference_reverse(v) for v in values]
                )


if __name__ == "__main__":
    unittest.main()
