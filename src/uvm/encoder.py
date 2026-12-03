"""Упаковка команд в машинный код (байты) и обратный разбор."""

from typing import Iterable, List, Tuple

from uvm.errors import DecodeError
from uvm.isa import (
    BYTE_ORDER,
    OPCODE_BITS,
    SPECS_BY_OPCODE,
    Instruction,
)


def encode(instruction: Instruction) -> bytes:
    """Переводит одну команду в последовательность байтов."""
    spec = instruction.spec
    word = instruction.opcode
    if spec.has_operand:
        word |= instruction.operand << OPCODE_BITS
    return word.to_bytes(spec.size, BYTE_ORDER)


def encode_program(program: Iterable[Instruction]) -> bytes:
    """Собирает все команды программы в один массив байтов."""
    return b"".join(encode(instruction) for instruction in program)


def decode_at(code: bytes, position: int) -> Tuple[Instruction, int]:
    """Читает одну команду из байтов и возвращает её вместе с длиной."""
    opcode = code[position]
    spec = SPECS_BY_OPCODE.get(opcode)
    if spec is None:
        raise DecodeError(
            f"неизвестный код операции {opcode} по смещению {position}"
        )
    chunk = code[position:position + spec.size]
    if len(chunk) < spec.size:
        raise DecodeError(f"оборвана команда по смещению {position}")
    if not spec.has_operand:
        return Instruction(opcode), spec.size
    word = int.from_bytes(chunk, BYTE_ORDER)
    operand = (word >> OPCODE_BITS) & spec.max_operand
    return Instruction(opcode, operand), spec.size


def decode_program(code: bytes) -> List[Instruction]:
    """Разбирает весь массив байтов обратно в список команд."""
    program = []
    position = 0
    while position < len(code):
        instruction, size = decode_at(code, position)
        program.append(instruction)
        position += size
    return program
