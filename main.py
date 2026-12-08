from machine import I2C, Pin

from pins import Pins
from ssd1306 import SSD1306_I2C

WIDTH = 128
HEIGHT = 32

i2c = I2C(0, scl=Pin(Pins.A5), sda=Pin(Pins.A4), freq=100_000)
devices = i2c.scan()
print([hex(addr) for addr in devices])
address = next((addr for addr in (0x3C, 0x3D) if addr in devices), None)

if address is None:
    raise RuntimeError(
        "No OLED found at I2C address 0x3C or 0x3D; "
        "check SDA/SCK wiring and power."
    )

oled = SSD1306_I2C(WIDTH, HEIGHT, i2c, addr=address)

oled.fill(0)
oled.text("Bonjour!", 0, 0)
oled.text("OLED 0.91 128x32", 0, 16)
oled.rect(0, 0, WIDTH, HEIGHT, 1)
oled.show()
