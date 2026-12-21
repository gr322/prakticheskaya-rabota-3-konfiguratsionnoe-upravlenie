import argparse
from pathlib import Path

from .parser import parse


def arguments():
    cli = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 21")
    cli.add_argument("-i", "--input", required=True, type=Path, help="CSV")
    cli.add_argument("-o", "--output", required=True, type=Path, help="BIN")
    cli.add_argument("-t", "--test", action="store_true", help="показ команд")
    return cli.parse_args()


def main():
    args = arguments()
    with args.input.open(encoding="utf-8-sig", newline="") as stream:
        program = parse(stream)
    if args.test:
        for command in program:
            print(command.fields())


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Ошибка: {error}")
