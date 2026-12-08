from machine import ADC, I2C, PWM, Pin
import time

from mfrc522 import MFRC522
from pins import Pins
from ssd1306 import SSD1306_I2C

WIDTH = 128
HEIGHT = 32
SERVO_PERIOD_US = 20_000
SERVO_MIN_PULSE_US = 500
SERVO_MAX_PULSE_US = 2_500
LOCKED_ANGLE = 0
UNLOCKED_ANGLE = 90
SERVO_TEST_ON_STARTUP = False
DOOR_ALARM_DELAY_MS = 120_000
LIGHT_UPDATE_INTERVAL_MS = 100
ALARM_REPEAT_INTERVAL_MS = 5_000

ACCESS_TONE = ((1000, 150), (2000, 300))
DOOR_CLOSED_TONE = ((2000, 100), (1200, 100), (700, 250))
DOOR_ALARM_TONE = ((500, 100), (1000, 100), (500, 100))

servo = PWM(Pin(Pins.D5), freq=50)
buzzer = PWM(Pin(Pins.D3), freq=1000)
buzzer.duty_u16(0)
door_light = PWM(Pin(Pins.D4), freq=1000)
door_light.duty_u16(0)
photo_cell = ADC(Pin(Pins.A1))
photo_cell.atten(ADC.ATTN_11DB)

# D6-D8 are used by the current RFID wiring, so RGB uses free pins D11-D13.
rgb_red = Pin(Pins.D11, Pin.OUT)
rgb_green = Pin(Pins.D12, Pin.OUT)
rgb_blue = Pin(Pins.D13, Pin.OUT)
sound_steps = ()
sound_index = 0
sound_deadline = 0
sound_in_gap = False
sound_active = False


def set_servo_angle(angle):
    if not 0 <= angle <= 180:
        raise ValueError("Servo angle must be between 0 and 180 degrees")

    pulse_us = SERVO_MIN_PULSE_US + (
        (SERVO_MAX_PULSE_US - SERVO_MIN_PULSE_US) * angle / 180
    )
    servo.duty_u16(int(pulse_us * 65_535 / SERVO_PERIOD_US))


def set_rgb(red=False, green=False, blue=False):
    rgb_red.value(0 if red else 1)
    rgb_green.value(0 if green else 1)
    rgb_blue.value(0 if blue else 1)


def start_sound(pattern):
    global sound_steps, sound_index, sound_deadline, sound_in_gap, sound_active

    sound_steps = pattern
    sound_index = 0
    sound_in_gap = False
    sound_active = bool(pattern)
    if sound_active:
        frequency, duration = sound_steps[0]
        buzzer.freq(frequency)
        buzzer.duty_u16(32_768)
        sound_deadline = time.ticks_add(time.ticks_ms(), duration)


def update_sound(now):
    global sound_index, sound_deadline, sound_in_gap, sound_active

    if not sound_active or time.ticks_diff(now, sound_deadline) < 0:
        return

    if not sound_in_gap:
        buzzer.duty_u16(0)
        sound_in_gap = True
        sound_deadline = time.ticks_add(now, 100)
        return

    sound_index += 1
    if sound_index >= len(sound_steps):
        sound_active = False
        return

    frequency, duration = sound_steps[sound_index]
    buzzer.freq(frequency)
    buzzer.duty_u16(32_768)
    sound_in_gap = False
    sound_deadline = time.ticks_add(now, duration)


set_servo_angle(LOCKED_ANGLE)
set_rgb(blue=True)

if SERVO_TEST_ON_STARTUP:
    print("Test servo: deverrouillage")
    set_servo_angle(UNLOCKED_ANGLE)
    time.sleep(1)
    print("Test servo: verrouillage")
    set_servo_angle(LOCKED_ANGLE)
    time.sleep(1)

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
door_open_since = time.ticks_ms() if reed_state == 1 else None
last_light_update = 0
last_alarm = 0

print("Capteur de porte sur D2 (GPIO 5)")
door_status = "FERMEE" if reed_state == 0 else "OUVERTE"
print("Porte", door_status)
show_message("RFID pret", "Porte: " + door_status)

card_present = False
servo_unlocked = False
door_opened_since_unlock = False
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
            now = time.ticks_ms()
            if reed_state == 1:
                door_open_since = now
                set_rgb(red=not servo_unlocked, green=servo_unlocked)
            else:
                door_open_since = None
                door_light.duty_u16(0)

            if servo_unlocked and reed_state == 1:
                door_opened_since_unlock = True
            elif servo_unlocked and door_opened_since_unlock:
                set_servo_angle(LOCKED_ANGLE)
                servo_unlocked = False
                door_opened_since_unlock = False
                print("Serrure verrouillee")
                set_rgb(blue=True)
                start_sound(DOOR_CLOSED_TONE)

            message = "Acces autorise" if servo_unlocked else "RFID pret"
            show_message(message, "Porte: " + door_status)

    now = time.ticks_ms()
    if reed_state == 1 and time.ticks_diff(now, last_light_update) >= LIGHT_UPDATE_INTERVAL_MS:
        last_light_update = now
        light_level = photo_cell.read()
        door_light.duty_u16(light_level * 65_535 // 4_095)

    if door_open_since is not None and time.ticks_diff(now, door_open_since) >= DOOR_ALARM_DELAY_MS:
        if time.ticks_diff(now, last_alarm) >= ALARM_REPEAT_INTERVAL_MS:
            last_alarm = now
            start_sound(DOOR_ALARM_TONE)
        set_rgb(red=(now // 500) % 2 == 0, green=False, blue=False)
    elif reed_state == 0 and not servo_unlocked:
        set_rgb(blue=True)

    update_sound(now)

    if time.ticks_diff(now, last_rfid_check) >= 200:
        last_rfid_check = now
        stat, _ = rfid.request(rfid.REQIDL)

        if stat == rfid.OK:
            if not card_present:
                print("Carte lue !")
                if not servo_unlocked:
                    set_servo_angle(UNLOCKED_ANGLE)
                    servo_unlocked = True
                    door_opened_since_unlock = reed_state == 1
                    print("Serrure deverrouillee")
                    set_rgb(green=True)
                    start_sound(ACCESS_TONE)
                show_message("Acces autorise", "Porte: " + door_status)
            card_present = True
        else:
            if card_present:
                message = "Acces autorise" if servo_unlocked else "RFID pret"
                show_message(message, "Porte: " + door_status)
            card_present = False

    time.sleep_ms(10)
