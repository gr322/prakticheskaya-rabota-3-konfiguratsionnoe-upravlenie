from .isa import OP_BITS, WIDTHS, Instruction, Op


SIZE = 6
ORDER = "little"
OP_MASK = (1 << OP_BITS) - 1


def encode(command):
    word = int(command.op)
    shift = OP_BITS
    for value, width in zip(command.operands, WIDTHS[command.op]):
        word |= value << shift
        shift += width
    return word.to_bytes(SIZE, ORDER)


def decode(block):
    if len(block) != SIZE:
        raise ValueError(f"ожидается {SIZE} байт")
    word = int.from_bytes(block, ORDER)
    code = word & OP_MASK
    try:
        op = Op(code)
    except ValueError:
        raise ValueError(f"неизвестный код операции {code}") from None
    word >>= OP_BITS
    fields = []
    for bits in WIDTHS[op]:
        fields.append(word & ((1 << bits) - 1))
        word >>= bits
    if word:
        raise ValueError("резервные биты должны быть нулевыми")
    return Instruction(op, tuple(fields))


def listing(block):
    return ", ".join(f"0x{byte:02X}" for byte in block)
