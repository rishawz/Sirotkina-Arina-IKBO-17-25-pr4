"""Интерпретатор УВМ: раздельная память и выполнение команд."""

from typing import Callable, Dict, List

from uvm.encoder import decode_at
from uvm.errors import ExecutionError
from uvm.isa import (
    DATA_MEMORY_SIZE,
    MIN_ADDRESS,
    OP_BITREVERSE,
    OP_LOAD,
    OP_READ,
    OP_WRITE,
    WORD_BITS,
    Instruction,
)


def reverse_bits(value: int, width: int = WORD_BITS) -> int:
    """Переворачивает порядок младших ``width`` бит числа."""
    return int(format(value, f"0{width}b")[::-1], 2)


class Machine:
    """Состояние УВМ: память команд, память данных и аккумулятор."""

    def __init__(self, code: bytes) -> None:
        """Загружает байты программы и обнуляет память данных."""
        self.code = bytes(code)
        self.data: List[int] = [MIN_ADDRESS] * DATA_MEMORY_SIZE
        self.accumulator = 0
        self.position = 0
        self.handlers: Dict[int, Callable[[Instruction], None]] = {
            OP_LOAD: self.execute_load,
            OP_READ: self.execute_read,
            OP_WRITE: self.execute_write,
            OP_BITREVERSE: self.execute_bitreverse,
        }

    def check_address(self, address: int) -> int:
        """Проверяет, что адрес существует в памяти данных."""
        if not MIN_ADDRESS <= address < DATA_MEMORY_SIZE:
            raise ExecutionError(
                f"адрес {address} вне памяти данных "
                f"({MIN_ADDRESS}..{DATA_MEMORY_SIZE - 1})"
            )
        return address

    def execute_load(self, instruction: Instruction) -> None:
        """Кладёт число из поля B в аккумулятор."""
        self.accumulator = instruction.operand

    def execute_read(self, instruction: Instruction) -> None:
        """Читает из памяти значение по адресу из аккумулятора."""
        address = self.check_address(self.accumulator)
        self.accumulator = self.data[address]

    def execute_write(self, instruction: Instruction) -> None:
        """Записывает число из аккумулятора в память по адресу B."""
        address = self.check_address(instruction.operand)
        self.data[address] = self.accumulator

    def execute_bitreverse(self, instruction: Instruction) -> None:
        """Берёт число по адресу (аккумулятор + B) и переворачивает биты."""
        address = self.check_address(self.accumulator + instruction.operand)
        self.accumulator = reverse_bits(self.data[address])

    def step(self) -> None:
        """Читает следующую команду из памяти команд и выполняет её."""
        instruction, size = decode_at(self.code, self.position)
        self.position += size
        self.handlers[instruction.opcode](instruction)

    def run(self) -> None:
        """Выполняет команды по очереди до конца программы."""
        while self.position < len(self.code):
            self.step()
