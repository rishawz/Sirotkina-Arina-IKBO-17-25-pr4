"""Перевод текста на ассемблере во внутреннее представление команд."""

from typing import List, Optional

from uvm.errors import AssemblerError
from uvm.isa import (
    MIN_OPERAND,
    SPECS_BY_MNEMONIC,
    Instruction,
    InstructionSpec,
)

COMMENT_CHAR = ";"
SEPARATORS = ","


def strip_comment(line: str) -> str:
    """Убирает комментарий после ';' и лишние пробелы по краям."""
    return line.split(COMMENT_CHAR, 1)[0].strip()


def parse_number(token: str) -> int:
    """Превращает строку в число (десятичное, 0x, 0o или 0b)."""
    try:
        return int(token, 0)
    except ValueError:
        raise AssemblerError(f"неверное число '{token}'") from None


def build_instruction(
    spec: InstructionSpec, arguments: List[str]
) -> Instruction:
    """Проверяет аргументы команды и собирает объект Instruction."""
    expected = int(spec.has_operand)
    if len(arguments) != expected:
        raise AssemblerError(
            f"'{spec.mnemonic}': ожидается аргументов: {expected}, "
            f"получено: {len(arguments)}"
        )
    if not spec.has_operand:
        return Instruction(spec.opcode)
    value = parse_number(arguments[0])
    if not MIN_OPERAND <= value <= spec.max_operand:
        raise AssemblerError(
            f"'{spec.mnemonic}': аргумент {value} вне диапазона "
            f"{MIN_OPERAND}..{spec.max_operand}"
        )
    return Instruction(spec.opcode, value)


def parse_line(line: str) -> Optional[Instruction]:
    """Разбирает одну строку программы; для пустой возвращает None."""
    code = strip_comment(line)
    if not code:
        return None
    mnemonic, *arguments = code.replace(SEPARATORS, " ").split()
    spec = SPECS_BY_MNEMONIC.get(mnemonic.lower())
    if spec is None:
        raise AssemblerError(f"неизвестная команда '{mnemonic}'")
    return build_instruction(spec, arguments)


def assemble(text: str) -> List[Instruction]:
    """Переводит весь текст программы в список команд."""
    program = []
    for number, line in enumerate(text.splitlines(), start=1):
        try:
            instruction = parse_line(line)
        except AssemblerError as error:
            raise AssemblerError(f"строка {number}: {error}") from None
        if instruction is not None:
            program.append(instruction)
    return program
