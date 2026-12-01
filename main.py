from machine import Pin
from time import sleep_ms, sleep_us

# Nano ESP32 GPIOs for physical pins D7-D12
rs = Pin(10, Pin.OUT)  # LCD RS -> Nano D7
en = Pin(17, Pin.OUT)  # LCD E  -> Nano D8
d4 = Pin(18, Pin.OUT)  # LCD D4 -> Nano D9
d5 = Pin(21, Pin.OUT)  # LCD D5 -> Nano D10
d6 = Pin(38, Pin.OUT)  # LCD D6 -> Nano D11
d7 = Pin(47, Pin.OUT)  # LCD D7 -> Nano D12

for pin in (rs, en, d4, d5, d6, d7):
    pin.value(0)


def write_nibble(value):
    d4.value((value >> 0) & 1)
    d5.value((value >> 1) & 1)
    d6.value((value >> 2) & 1)
    d7.value((value >> 3) & 1)

    en.value(1)
    sleep_us(2)
    en.value(0)
    sleep_us(100)


def send_byte(value, is_data):
    rs.value(1 if is_data else 0)
    write_nibble((value >> 4) & 0x0F)
    write_nibble(value & 0x0F)


def command(value):
    send_byte(value, False)


def write_text(text):
    for char in text:
        send_byte(ord(char), True)


# Initialize an HD44780-compatible LCD in 4-bit mode
sleep_ms(100)
rs.value(0)

write_nibble(0x03)
sleep_ms(5)
write_nibble(0x03)
sleep_ms(5)
write_nibble(0x03)
sleep_ms(5)
write_nibble(0x03)
sleep_ms(5)
write_nibble(0x02)
sleep_ms(5)

command(0x28)  # 4-bit, 2 rows
command(0x0C)  # Display on, cursor off
command(0x06)  # Advance cursor after each character
command(0x01)  # Clear display
sleep_ms(3)

while True:
    command(0x80)  # Start of first row
    write_text("12345678")
    command(0xC0)  # Start of second row
    write_text("ABCDEFGH")
    sleep_ms(1000)