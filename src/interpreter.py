import argparse
import csv
from io import TextIOWrapper
from pathlib import Path

from .files import check_paths, save
from .machine import Machine, check_address


def arguments():
    cli = argparse.ArgumentParser(description="Интерпретатор УВМ")
    cli.add_argument("-i", "--input", type=Path, required=True, help="BIN")
    cli.add_argument("-o", "--output", type=Path, required=True, help="CSV")
    cli.add_argument("--start", type=int, required=True, help="первый адрес")
    cli.add_argument("--end", type=int, required=True, help="последний адрес")
    return cli.parse_args()


def dump(stream, machine, first, last):
    text = TextIOWrapper(stream, encoding="utf-8", newline="")
    try:
        writer = csv.writer(text, lineterminator="\n")
        writer.writerow(["address", "value"])
        for address in range(first, last + 1):
            writer.writerow([address, machine.read(address)])
    finally:
        text.detach()


def main():
    args = arguments()
    check_paths(args.input, args.output)
    check_address(args.start)
    check_address(args.end)
    if args.start > args.end:
        raise ValueError("начало диапазона больше конца")
    machine = Machine(args.input.read_bytes())
    machine.run()
    save(args.output, lambda f: dump(f, machine, args.start, args.end))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Ошибка: {error}")
