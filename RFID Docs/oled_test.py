from machine import I2C, Pin
from time import sleep


class SSD1306:
    def __init__(self, i2c, address=0x3C, width=128, height=32):
        self.i2c = i2c
        self.address = address
        self.width = width
        self.height = height
        self.pages = height // 8
        self.buffer = bytearray(width * self.pages)

        for command in (
            0xAE,
            0xD5, 0x80,
            0xA8, height - 1,
            0xD3, 0x00,
            0x40,
            0x8D, 0x14,
            0x20, 0x00,
            0xA1,
            0xC8,
            0xDA, 0x02,
            0x81, 0xCF,
            0xD9, 0xF1,
            0xDB, 0x40,
            0xA4,
            0xA6,
            0xAF,
        ):
            self.i2c.writeto(self.address, bytes((0x00, command)))

    def clear(self):
        self.buffer[:] = b"\x00" * len(self.buffer)

    def pixel(self, x, y, color=1):
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return
        page = y >> 3
        bit = 1 << (y & 7)
        index = x + self.width * page
        if color:
            self.buffer[index] |= bit
        else:
            self.buffer[index] &= ~bit

    def text(self, string, x, y, scale=1):
        # Minimal 5x7 font for test text.
        font = {
            " ": 0x00, "A": 0x7E, "C": 0x7A, "D": 0x7F, "E": 0x7B,
            "H": 0x77, "I": 0x49, "K": 0x77, "L": 0x38, "M": 0x7F,
            "N": 0x76, "O": 0x3E, "P": 0x79, "R": 0x79, "S": 0x6D,
            "T": 0x39, "X": 0x63, "Y": 0x6B, "Z": 0x5B,
            "0": 0x3E, "1": 0x30, "2": 0x6D, "3": 0x79,
            "4": 0x33, "5": 0x5B, "6": 0x5F, "7": 0x70,
            "8": 0x7F, "9": 0x6F, ":": 0x14, "-": 0x08,
        }
        # True 5x7 font represented by a compact bitmap; use built-in ASCII patterns for common text.
        patterns = {
            ord("A"): b"\x1f\x05\x05\x1f\x00", ord("C"): b"\x1e\x21\x21\x21\x00",
            ord("D"): b"\x3e\x21\x21\x1e\x00", ord("E"): b"\x3f\x25\x25\x21\x00",
            ord("H"): b"\x3f\x04\x04\x3f\x00", ord("I"): b"\x21\x3f\x21\x00\x00",
            ord("K"): b"\x3f\x04\x0a\x11\x00", ord("L"): b"\x3f\x20\x20\x20\x00",
            ord("M"): b"\x3f\x02\x0c\x02\x3f", ord("N"): b"\x3f\x02\x04\x08\x3f",
            ord("O"): b"\x1e\x21\x21\x21\x1e", ord("P"): b"\x3f\x09\x09\x06\x00",
            ord("R"): b"\x3f\x09\x09\x36\x00", ord("S"): b"\x26\x29\x29\x31\x00",
            ord("T"): b"\x01\x01\x3f\x01\x01", ord("X"): b"\x33\x0c\x0c\x33\x00",
            ord("Y"): b"\x03\x04\x38\x04\x03", ord("Z"): b"\x31\x29\x25\x23\x00",
            ord("0"): b"\x1e\x29\x25\x23\x1e", ord("1"): b"\x22\x21\x3f\x20\x20",
            ord("2"): b"\x32\x29\x29\x29\x26", ord("3"): b"\x12\x21\x25\x25\x1a",
            ord("4"): b"\x0c\x0a\x09\x3f\x08", ord("5"): b"\x27\x25\x25\x25\x19",
            ord("6"): b"\x1e\x29\x29\x29\x10", ord("7"): b"\x30\x28\x24\x23\x20",
            ord("8"): b"\x26\x29\x29\x29\x26", ord("9"): b"\x26\x29\x29\x29\x1e",
            ord("!"): b"\x00\x00\x2f\x00\x00", ord("?"): b"\x02\x01\x29\x09\x06",
            ord(":"): b"\x00\x14\x00\x14\x00", ord("-"): b"\x08\x08\x08\x08\x08",
            ord("."): b"\x00\x20\x20\x00\x00",
        }

        cursor = x
        for char in string.upper():
            code = ord(char)
            if char == " ":
                cursor += 4 * scale
                continue
            pattern = patterns.get(code)
            if pattern is None:
                cursor += 4 * scale
                continue
            for column, value in enumerate(pattern):
                for py in range(7):
                    if value & (1 << py):
                        for sx in range(scale):
                            for sy in range(scale):
                                self.pixel(cursor + column * scale + sx,
                                           y + py * scale + sy)
            cursor += 6 * scale

    def show(self):
        for page in range(self.pages):
            self.i2c.writeto(self.address, bytes((0x00, 0xB0 | page, 0x00, 0x10)))
            start = page * self.width
            end = start + self.width
            self.i2c.writeto(self.address, bytes((0x40,)) + self.buffer[start:end])


i2c = I2C(0, scl=Pin(12), sda=Pin(11), freq=400000)
devices = i2c.scan()
print("I2C devices:", [hex(address) for address in devices])

address = 0x3C if 0x3C in devices else (0x3D if 0x3D in devices else None)
if address is None:
    raise RuntimeError("OLED not found - check 3.3V, GND, SDA=11, SCL=12")

oled = SSD1306(i2c, address=address, width=128, height=32)

oled.clear()
oled.text("OLED TEST", 3, 2, 2)
oled.text("128 X 32", 3, 20, 1)
oled.show()

counter = 0
while True:
    oled.clear()
    oled.text("OLED OK", 3, 2, 2)
    oled.text("COUNT: " + str(counter), 3, 20, 1)
    oled.show()
    counter = (counter + 1) % 100
    sleep(1)
