from machine import I2C, Pin
import time

from mfrc522 import MFRC522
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


def show_message(line1, line2=""):
    oled.fill(0)
    oled.text(line1, 0, 0)
    oled.text(line2, 0, 16)
    oled.rect(0, 0, WIDTH, HEIGHT, 1)
    oled.show()


show_message("OLED 0.91 128x32", "Initialisation RFID")

rfid = MFRC522(Pins.D8, Pins.D7, Pins.D6, Pins.D9, Pins.D10)
print("RFID pret")
reed = Pin(Pins.D2, Pin.IN, Pin.PULL_UP)
reed_state = reed.value()

print("Capteur de porte sur D2 (GPIO 5)")
door_status = "FERMEE" if reed_state == 0 else "OUVERTE"
print("Porte", door_status)
show_message("RFID pret", "Porte: " + door_status)

card_present = False
last_rfid_check = time.ticks_ms()

while True:
    current_state = reed.value()

    if current_state != reed_state:
        time.sleep_ms(30)
        current_state = reed.value()

        if current_state != reed_state:
            reed_state = current_state
            door_status = "FERMEE" if reed_state == 0 else "OUVERTE"
            print("Porte", door_status)
            message = "Carte lue !" if card_present else "RFID pret"
            show_message(message, "Porte: " + door_status)

    now = time.ticks_ms()
    if time.ticks_diff(now, last_rfid_check) >= 200:
        last_rfid_check = now
        stat, _ = rfid.request(rfid.REQIDL)

        if stat == rfid.OK:
            if not card_present:
                print("Carte lue !")
                show_message("Carte lue !", "Porte: " + door_status)
            card_present = True
        else:
            if card_present:
                show_message("RFID pret", "Porte: " + door_status)
            card_present = False

    time.sleep_ms(10)
