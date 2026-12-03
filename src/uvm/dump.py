"""Сохранение выбранного участка памяти данных в XML."""

import xml.etree.ElementTree as et
from typing import List

from uvm.errors import ExecutionError
from uvm.isa import MIN_ADDRESS

XML_DECLARATION = '<?xml version="1.0" encoding="UTF-8"?>\n'


def check_range(memory: List[int], first: int, last: int) -> None:
    """Проверяет, что границы диапазона не выходят за память."""
    if not MIN_ADDRESS <= first <= last < len(memory):
        raise ExecutionError(
            f"неверный диапазон адресов {first}..{last} "
            f"(память: {MIN_ADDRESS}..{len(memory) - 1})"
        )


def dump_to_xml(memory: List[int], first: int, last: int) -> str:
    """Формирует текст XML с ячейками от first до last включительно."""
    check_range(memory, first, last)
    root = et.Element("memory", first=str(first), last=str(last))
    for address in range(first, last + 1):
        cell = et.SubElement(root, "cell", address=str(address))
        cell.text = str(memory[address])
    et.indent(root)
    return XML_DECLARATION + et.tostring(root, encoding="unicode") + "\n"
