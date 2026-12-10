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

#Test RFID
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
