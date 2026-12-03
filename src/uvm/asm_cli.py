"""Запуск ассемблера из командной строки."""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from uvm.assembler import assemble
from uvm.encoder import encode
from uvm.errors import UvmError
from uvm.formatting import format_bytes, format_fields

EXIT_OK = 0
EXIT_ERROR = 1


def build_arg_parser() -> argparse.ArgumentParser:
    """Настраивает аргументы командной строки для ассемблера."""
    parser = argparse.ArgumentParser(
        prog="uvm.asm_cli", description="Ассемблер учебной ВМ (УВМ)."
    )
    parser.add_argument("source", help="путь к файлу с текстом программы")
    parser.add_argument("output", help="путь к двоичному файлу-результату")
    parser.add_argument(
        "--test",
        action="store_true",
        help="режим тестирования: вывести результат на экран",
    )
    parser.add_argument(
        "--fields",
        action="store_true",
        help="в режиме тестирования выводить поля и значения команд",
    )
    return parser


def print_listing(program, show_fields: bool) -> None:
    """Выводит команды на экран в режиме тестирования."""
    for instruction in program:
        if show_fields:
            print(format_fields(instruction))
        else:
            print(format_bytes(encode(instruction)))


def main(argv: Optional[List[str]] = None) -> int:
    """Читает исходник, собирает бинарный файл и возвращает код выхода."""
    args = build_arg_parser().parse_args(argv)
    try:
        text = Path(args.source).read_text(encoding="utf-8-sig")
        program = assemble(text)
        code = b"".join(encode(instruction) for instruction in program)
        Path(args.output).write_bytes(code)
    except (UvmError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    if args.test:
        print_listing(program, args.fields)
    print(f"Размер двоичного файла: {len(code)} байт")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
