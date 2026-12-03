"""Тесты формирования XML-дампа памяти данных."""

import unittest
import xml.etree.ElementTree as et

from uvm.dump import dump_to_xml
from uvm.errors import ExecutionError
from uvm.isa import DATA_MEMORY_SIZE


def memory_with(values):
    """Создаёт память данных с заданными числами в начале."""
    memory = [0] * DATA_MEMORY_SIZE
    memory[:len(values)] = values
    return memory


class DumpTest(unittest.TestCase):
    def test_structure(self):
        text = dump_to_xml(memory_with([5, 6, 7]), 0, 2)
        root = et.fromstring(text.encode("utf-8"))
        self.assertEqual(root.tag, "memory")
        self.assertEqual(root.get("first"), "0")
        self.assertEqual(root.get("last"), "2")
        cells = [(c.get("address"), c.text) for c in root]
        self.assertEqual(cells, [("0", "5"), ("1", "6"), ("2", "7")])

    def test_single_cell(self):
        root = et.fromstring(dump_to_xml(memory_with([9]), 0, 0).encode())
        self.assertEqual(len(root), 1)

    def test_last_cell_of_memory(self):
        last = DATA_MEMORY_SIZE - 1
        text = dump_to_xml(memory_with([]), last, last)
        self.assertIn(f'address="{last}"', text)

    def test_declaration(self):
        text = dump_to_xml(memory_with([]), 0, 0)
        self.assertTrue(text.startswith('<?xml version="1.0"'))

    def test_bad_ranges(self):
        for first, last in ((2, 1), (-1, 3), (0, DATA_MEMORY_SIZE)):
            with self.subTest(first=first, last=last):
                with self.assertRaises(ExecutionError):
                    dump_to_xml(memory_with([]), first, last)


if __name__ == "__main__":
    unittest.main()
