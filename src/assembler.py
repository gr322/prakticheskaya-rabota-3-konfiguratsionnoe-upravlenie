import argparse
from pathlib import Path

from .codec import encode, listing
from .files import check_paths, save
from .parser import parse


def arguments():
    cli = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 21")
    cli.add_argument("-i", "--input", required=True, type=Path, help="CSV")
    cli.add_argument("-o", "--output", required=True, type=Path, help="BIN")
    cli.add_argument("-t", "--test", action="store_true", help="показ команд")
    return cli.parse_args()


def main():
    args = arguments()
    check_paths(args.input, args.output)
    with args.input.open(encoding="utf-8-sig", newline="") as stream:
        program = parse(stream)
    blocks = [encode(command) for command in program]
    save(args.output, lambda stream: stream.writelines(blocks))
    print(f"Размер файла в байтах: {args.output.stat().st_size}")
    if args.test:
        for block in blocks:
            print(listing(block))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Ошибка: {error}")
