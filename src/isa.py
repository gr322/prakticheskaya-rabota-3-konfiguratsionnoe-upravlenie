from dataclasses import dataclass
from enum import IntEnum


class Op(IntEnum):
    LOAD = 52
    READ = 60
    STORE = 169
    NOT = 88


OP_BITS = 8
REG_BITS = 4
ADDRESS_BITS = 30
INDEXED = (12, REG_BITS, REG_BITS)
WIDTHS = {
    Op.LOAD: (REG_BITS, 25),
    Op.READ: INDEXED,
    Op.STORE: (REG_BITS, ADDRESS_BITS),
    Op.NOT: INDEXED,
}


@dataclass(frozen=True)
class Instruction:
    op: Op
    operands: tuple[int, ...]

    def __post_init__(self):
        widths = WIDTHS[self.op]
        if len(self.operands) != len(widths):
            raise ValueError(f"{self.op.name}: нужно операндов {len(widths)}")
        for field, value, bits in zip("BCD", self.operands, widths):
            limit = (1 << bits) - 1
            if not 0 <= value <= limit:
                raise ValueError(f"{field}={value} вне диапазона 0..{limit}")

    def fields(self):
        values = (int(self.op), *self.operands)
        return ", ".join(f"{k}={v}" for k, v in zip("ABCD", values))
