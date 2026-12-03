"""Запуск интерпретатора из командной строки."""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from uvm.dump import dump_to_xml
from uvm.errors import UvmError
from uvm.interpreter import Machine

EXIT_OK = 0
EXIT_ERROR = 1


def build_arg_parser() -> argparse.ArgumentParser:
    """Настраивает аргументы командной строки для интерпретатора."""
    parser = argparse.ArgumentParser(
        prog="uvm.vm_cli", description="Интерпретатор учебной ВМ (УВМ)."
    )
    parser.add_argument("program", help="путь к двоичному файлу программы")
    parser.add_argument("dump", help="путь к XML-файлу с дампом памяти")
    parser.add_argument(
        "--range",
        nargs=2,
        type=int,
        required=True,
        metavar=("FIRST", "LAST"),
        help="диапазон адресов памяти данных для дампа (включительно)",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Запускает программу в УВМ и сохраняет дамп памяти в XML."""
    args = build_arg_parser().parse_args(argv)
    first, last = args.range
    try:
        machine = Machine(Path(args.program).read_bytes())
        machine.run()
        text = dump_to_xml(machine.data, first, last)
        Path(args.dump).write_text(text, encoding="utf-8")
    except (UvmError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
