"""Описание системы команд УВМ: коды, размеры и границы полей."""

from dataclasses import dataclass
from typing import Dict, Optional

BYTE_ORDER = "little"
OPCODE_BITS = 8
WORD_BITS = 32
DATA_MEMORY_SIZE = 1 << 11
MIN_OPERAND = 0
MIN_ADDRESS = 0

OP_LOAD = 2
OP_READ = 143
OP_WRITE = 19
OP_BITREVERSE = 26


@dataclass(frozen=True)
class InstructionSpec:
    """Справочное описание одной команды УВМ.

    Поле B занимает ``operand_bits`` бит сразу после кода операции.
    Если поля B нет, то ``operand_bits`` равно нулю.
    """

    mnemonic: str
    opcode: int
    size: int
    operand_bits: int

    @property
    def has_operand(self) -> bool:
        """Проверяет, нужен ли команде аргумент (поле B)."""
        return bool(self.operand_bits)

    @property
    def max_operand(self) -> int:
        """Возвращает максимальное число, которое помещается в поле B."""
        return (1 << self.operand_bits) - 1


@dataclass(frozen=True)
class Instruction:
    """Внутреннее представление команды: код (A) и аргумент (B)."""

    opcode: int
    operand: Optional[int] = None

    @property
    def spec(self) -> InstructionSpec:
        """Возвращает описание команды по её коду операции."""
        return SPECS_BY_OPCODE[self.opcode]


SPECS = (
    InstructionSpec("load", OP_LOAD, 3, 10),
    InstructionSpec("read", OP_READ, 1, 0),
    InstructionSpec("write", OP_WRITE, 3, 11),
    InstructionSpec("bitreverse", OP_BITREVERSE, 3, 9),
)
SPECS_BY_MNEMONIC: Dict[str, InstructionSpec] = {
    spec.mnemonic: spec for spec in SPECS
}
SPECS_BY_OPCODE: Dict[int, InstructionSpec] = {
    spec.opcode: spec for spec in SPECS
}
