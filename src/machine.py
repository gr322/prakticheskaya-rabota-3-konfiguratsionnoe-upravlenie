from .codec import ORDER, SIZE, decode
from .isa import ADDRESS_BITS, REG_BITS, Op


MAX_ADDRESS = (1 << ADDRESS_BITS) - 1
REGISTERS = 1 << REG_BITS


def check_address(address):
    if not 0 <= address <= MAX_ADDRESS:
        raise ValueError(f"адрес {address} вне диапазона 0..{MAX_ADDRESS}")


class Machine:
    def __init__(self, binary):
        if not binary or len(binary) % SIZE:
            raise ValueError(f"нужен непустой файл из блоков по {SIZE} байт")
        self.length = len(binary) // SIZE
        check_address(self.length - 1)
        self.registers = [0] * REGISTERS
        self.memory = {}
        for address in range(self.length):
            start = address * SIZE
            block = binary[start:start + SIZE]
            self.memory[address] = int.from_bytes(block, ORDER, signed=True)

    def read(self, address):
        check_address(address)
        return self.memory.get(address, 0)

    def fetch(self, pc):
        block = self.read(pc).to_bytes(SIZE, ORDER, signed=True)
        return decode(block)

    def execute(self, command):
        regs = self.registers
        b, c, *rest = command.operands
        if command.op == Op.LOAD:
            regs[b] = c
        elif command.op == Op.STORE:
            self.memory[c] = regs[b]
        elif command.op == Op.READ:
            regs[rest[0]] = self.read(regs[c] + b)
        else:
            raise ValueError("операция АЛУ ещё не реализована")

    def run(self):
        for pc in range(self.length):
            try:
                self.execute(self.fetch(pc))
            except ValueError as error:
                raise ValueError(f"Команда по адресу {pc}: {error}") from error
