import csv
import re

from .isa import Instruction, Op, REG_BITS, WIDTHS


def operand(text, bits):
    if bits == REG_BITS:
        text = text.upper().removeprefix("R")
    if not re.fullmatch("[0-9]+", text):
        raise ValueError(f"ожидалось целое число, получено {text!r}")
    return int(text)


def instruction(row):
    name, *args = (cell.strip() for cell in row)
    try:
        op = Op[name.upper()]
    except KeyError:
        raise ValueError(f"неизвестная команда {name!r}") from None
    widths = WIDTHS[op]
    if len(args) != len(widths):
        raise ValueError(f"{op.name}: нужно операндов {len(widths)}")
    values = tuple(operand(arg, bits) for arg, bits in zip(args, widths))
    return Instruction(op, values)


def parse(stream):
    rows = csv.reader(stream, strict=True, skipinitialspace=True)
    program = []
    try:
        for row in rows:
            if row:
                program.append(instruction(row))
    except (ValueError, csv.Error) as error:
        raise ValueError(f"Строка {rows.line_num}: {error}") from error
    if not program:
        raise ValueError("пустая программа")
    return program
