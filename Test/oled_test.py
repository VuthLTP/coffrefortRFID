"""SSD1306 test for a 0.91-inch 128x32 I2C OLED on the Nano ESP32.

Wire OLED SDA to A4, SCK (I2C clock/SCL) to A5, VCC to 3V3, and GND to GND.
The MicroPython ssd1306.py driver must be available on the device.
"""

from machine import I2C, Pin
from time import sleep_ms

from pins import Pins
from ssd1306 import SSD1306_I2C

WIDTH = 128
HEIGHT = 32

i2c = I2C(0, scl=Pin(12), sda=Pin(11), freq=100_000)
print([hex(addr) for addr in i2c.scan()])
devices = i2c.scan()
address = next((addr for addr in (0x3C, 0x3D) if addr in devices), None)

if address is None:
    raise RuntimeError(
        "No OLED found at I2C address 0x3C or 0x3D; "
        "check SDA/SCK wiring and power."
    )

display = SSD1306_I2C(WIDTH, HEIGHT, i2c, addr=address)


def show_text_test():
    display.fill(0)
    display.text("OLED 128x32", 0, 0)
    display.text("SSD1306 I2C", 0, 8)
    display.text("Address: " + hex(address), 0, 16)
    display.text("Text test", 0, 24)
    display.show()


def show_graphics_test():
    display.fill(0)
    display.rect(0, 0, WIDTH, HEIGHT, 1)
    display.line(0, 0, WIDTH - 1, HEIGHT - 1, 1)
    display.line(WIDTH - 1, 0, 0, HEIGHT - 1, 1)
    display.pixel(1, 1, 1)
    display.pixel(WIDTH - 2, HEIGHT - 2, 1)
    display.show()


while True:
    show_text_test()
    sleep_ms(2000)
    show_graphics_test()
    sleep_ms(2000)