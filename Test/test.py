from machine import Pin, ADC, SoftSPI, PWM
from time import sleep
from mfrc522 import MFRC522


# Servo : alimentation 5 V externe rÃ©gulÃ©e, masses communes.
SERVO_PIN = 8
PERIOD_US = 20000  # 50 Hz

MIN_PULSE_US = 500
MAX_PULSE_US = 2500

angle = 90  # Angle initial du servo (0 à 180 degrés)
 
servo = PWM(Pin(SERVO_PIN), freq=50, duty_u16=0)

# Broche où est connecté le capteur
photoCell = ADC(Pin(2))  
photoCell.atten(ADC.ATTN_11DB)  # Plage complète
reed = Pin(5, Pin.IN, Pin.PULL_UP)
buzzer = Pin(6, Pin.OUT)

pwm_led = PWM(Pin(7, Pin.OUT))
pwm_led.freq(1000)

# Test RFID
def run():
    spi = SoftSPI( # Serial Peripheral Interface (SPI) configuration - Protocole de communication qui connecte un microcontroleur a un RFID reader
        baudrate=100000,
        polarity=0,
        phase=0,
        sck=Pin(Pin.board.D13),
        mosi=Pin(Pin.board.D11),
        miso=Pin(Pin.board.D12),
    )
    reader = MFRC522(spi=spi, gpioRst=Pin.board.D9, gpioCs=Pin.board.D10)

    version = reader._rreg(0x37)
    if version in (0x00, 0xFF):
        raise RuntimeError(
            "RC522 not responding (version 0x{:02X}); check power and SPI wiring".format(version)
        )

    print("RC522 ready. Hold one 4-byte UID tag near the reader.")
    while True:
        status, _ = reader.request(reader.REQIDL)
        if status == reader.OK:
            status, serial = reader.anticoll()
            if status == reader.OK:
                if serial[0] == 0x88:
                    print("This tag has a longer UID; this example supports 4-byte UIDs only.")
                else:
                    print("UID:", " ".join("{:02X}".format(byte) for byte in serial[:4]))
            else:
                print("Tag detected but UID could not be ready; try one tag at a time.")
            sleep(1)
        else:
            sleep(0.1)


if __name__ == "__main__":
    run()


# # Test photocell
# print("Test photocell démarré")

# while True:
#     valeur = photoCell.read()
#     print("Lumière =", valeur)

#     if valeur < 1000:
#         print("=> Sombre")
#     else:
#         print("=> Lumineux")

#     sleep(0.5)

# def change_intensite_luminosite():
#     while True:
#         valeur = photoCell.read()
#         print("Lumière =", valeur)

#         if valeur < 1000:
#             print("=> Sombre")
#             pwm_led.duty(valeur)
#         else:
#             print("=> Lumineux")
#             pwm_led.duty(1023)  # Intensité maximale
#         sleep(0.2)

# change_intensite_luminosite()

# # Reed Switch test
# print("Test reed switch started")
# last_state = reed.value()
# print("Reed switch:", "OPEN" if last_state else "CLOSED")

# while True:
#     state = reed.value()
#     if state != last_state:
#         print("Reed switch:", "OPEN" if state else "CLOSED")
#         last_state = state
#     sleep(0.1)

# Test buzzer
# print("Test buzzer démarré")
   
# while True:
#     buzzer.on()
#     sleep(0.5)
#     buzzer.off()
#     sleep(0.5)

# # Test reed switch
# while True:
#     if reed.value() == 0:
#         print("Porte fermee")
#     else:
#         print("Porte ouverte")

#     sleep(0.5)
 
 
# # Test servo
# def set_angle(angle):
#     print("Setting servo angle to:", angle)
#     """Set an approximate servo angle between 0 and 180 degrees."""
#     if not 0 <= angle <= 180:
#         raise ValueError("Servo angle must be between 0 and 180 degrees")
 
#     pulse_us = MIN_PULSE_US + (MAX_PULSE_US - MIN_PULSE_US) * angle / 180
#     servo.duty_u16(int(pulse_us * 65535 / PERIOD_US))
 
# try:
#     while True:
#         for angle in (0, 90, 180, 90):
#             set_angle(angle)
#             sleep(1)
# finally:
#     servo.deinit()

# # Test servo
# def set_angle(angle):
#     print("Setting servo angle to:", angle)
#     """Set an approximate servo angle between 0 and 180 degrees."""
#     if not 0 <= angle <= 180:
#         raise ValueError("Servo angle must be between 0 and 180 degrees")
 
#     pulse_us = MIN_PULSE_US + (MAX_PULSE_US - MIN_PULSE_US) * angle / 180
#     servo.duty_u16(int(pulse_us * 65535 / PERIOD_US))

# try:
#     while True:
#         for angle in (0, 90, 180, 90):
#             set_angle(angle)
#             sleep(1)
# finally:
#     servo.deinit()
    
# # Test reed switch
# while True:
#     if reed.value() == 0:
#         print("Porte fermee")
#     else:
#         print("Porte ouverte")

#     sleep(0.5)
 