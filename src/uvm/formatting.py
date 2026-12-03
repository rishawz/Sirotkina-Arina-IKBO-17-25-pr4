"""Красивый вывод команд и байтов для режима тестирования."""

from uvm.isa import Instruction

FIELD_A = "A"
FIELD_B = "B"


def format_fields(instruction: Instruction) -> str:
    """Оформляет поля команды строкой вида ``A=2, B=14``."""
    text = f"{FIELD_A}={instruction.opcode}"
    if instruction.spec.has_operand:
        text += f", {FIELD_B}={instruction.operand}"
    return text


def format_bytes(data: bytes) -> str:
    """Оформляет байты строкой как в методичке: ``0x02, 0x0E``."""
    return ", ".join(f"0x{byte:02X}" for byte in data)
