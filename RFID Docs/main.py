from machine import Pin, ADC, I2C, SoftSPI, PWM
from time import sleep, time, ticks_ms, ticks_diff, ticks_add
from mfrc522 import MFRC522
from ssd1306 import SSD1306_I2C

# Servo : alimentation 5 V externe rÃ©gulÃ©e, masses communes.
SERVO_PIN = 8
PERIOD_US = 20000  # 50 Hz
MIN_PULSE_US = 500
MAX_PULSE_US = 2500

angle = 90  # Angle initial du servo (0 à 180 degres)
servo = PWM(Pin(SERVO_PIN), freq=50, duty_u16=0)

# Photocell Sensor
photoCell = ADC(Pin(2))  
photoCell.atten(ADC.ATTN_11DB)  # Plage complete

# Broche pour le lecteur RFID
spi = SoftSPI( # Serial Peripheral Interface (SPI) configuration - Protocole de communication qui connecte un microcontroleur a un RFID reader
    baudrate=100000,
    polarity=0,
    phase=0,
    sck=Pin(Pin.board.D13),
    mosi=Pin(Pin.board.D11),
    miso=Pin(Pin.board.D12),
)
reader = MFRC522(spi=spi, gpioRst=Pin.board.D9, gpioCs=Pin.board.D10)

# Reed Switch
reed = Pin(5, Pin.IN, Pin.PULL_UP)

# Buzzer
buzzer = Pin(6,Pin.OUT)  # Initialisation du buzzer avec une frequence de 1000 Hz et une intensite nulle

# Tableau des sons
tableau_son = {
    "accepte": [(1000, 0.15), (2000, 0.3)],
    "refuse": [(300, 0.25), (300, 0.5)],
    "long_ouvert": [(500, 0.1), (1000, 0.1), (500, 0.1)],
    "rejet": [(1500, 0.2), (300, 0.2)]*5,
    "renforce": [(1000, 0.15), (2000, 0.3), (3000, 0.5)],
    "ferme": [(2000, 0.1), (1200, 0.1), (700, 0.25)],
}

# LED
pwm_led = PWM(Pin(7, Pin.OUT), freq=1000, duty_u16=0)

# RGB
rgb_rouge = Pin(Pin.board.D6, Pin.OUT)
rgb_vert = Pin(Pin.board.D7, Pin.OUT)
rgb_bleu = Pin(Pin.board.D8, Pin.OUT)

# OLED
WIDTH = 128
HEIGHT = 32
i2c = I2C(0, scl=Pin(12), sda=Pin(11), freq=100_000)
devices = i2c.scan()
print([hex(addr) for addr in devices])
address = next((addr for addr in (0x3C, 0x3D) if addr in devices), None)
if address is None:
    raise RuntimeError(
        "No OLED found at I2C address 0x3C or 0x3D; "
        "check SDA/SCK wiring and power."
    )
oled = SSD1306_I2C(WIDTH, HEIGHT, i2c, addr=address)



# Constantes
BON_UID = (0x0C, 0x0A, 0x16, 0x9F) # FAUX TEST
# BON_UID = (0x33, 0x59, 0x97, 0x13) # VRAI
MAX_ESSAIS = 2
LOCK_TIME = 60
DELAI_ALARME = 12000

LUMIERE_MIN = 1500
LUMIERE_MAX = 65535
PHOTO_SOMBRE = 2000
PHOTO_CLAIR = 40000


### SECTION METHODES ###
def set_angle(angle):
    pulse_width = MIN_PULSE_US + (angle / 180) * (MAX_PULSE_US - MIN_PULSE_US)
    duty_cycle = int((pulse_width / PERIOD_US) * 65535)
    servo.duty_u16(duty_cycle)

def show_message(line1, line2=""):
    oled.fill(0)
    line1 = line1[:14]     
    line2 = line2[:14]     

    x1 = (WIDTH - len(line1) * 8) // 2

    if line2: 
        x2 = (WIDTH - len(line2) * 8) // 2
        oled.text(line1, x1, 6)
        oled.text(line2, x2, 18)
        oled.rect(0, 0, WIDTH, HEIGHT, 1)
    else:
        oled.text(line1, x1, 12)
    oled.show()

def coffre_breach():
    show_message("INTRUSION", "COFFRE-FORT")
    alterne = False
    while reed.value() == 1:
        for freq, duration in tableau_son["renforce"]:
            b = PWM(buzzer, freq=freq, duty_u16=32768)
            for _ in range (max(1, int(duration/0.1))):
                if reed.value() == 0:
                    break
                alterne = not alterne
                couleur_rgb(0, 1, 1) if alterne else couleur_rgb(1, 1, 0)
                sleep(0.1)
            b.deinit()
            if reed.value() == 0:
                break
    couleur_rgb(1, 1, 1)
    type_buzzer("ferme")

    show_message("BREACH", "TERMINEE")
    sleep(2)
    show_message("VEUILLEZ", "SCANNEE BADGE")

# Methode Scanner
def scanner():
    while True:
        if reed.value() == 1 :
            coffre_breach()
            continue
        status, _ = reader.request(reader.REQIDL)
        if status == reader.OK:
            status, serial = reader.anticoll()
            if status == reader.OK:
                if serial[0] == 0x88:
                    print("This tag has a longer UID; this example supports 4-byte UIDs only.")
                else:
                    print("UID:", " ".join("{:02X}".format(byte) for byte in serial[:4]))
                    if tuple(serial[:4]) == BON_UID:
                        show_message("ACCES", "AUTORISE")
                        return True
                    else:
                        show_message("ACCES", "REFUSE")
                        return False
            sleep(1)
        else:
            sleep(0.1)

# Methode Couleur RGB
def couleur_rgb(r=0, g=0, b=0):
    rgb_rouge.value(r)
    rgb_vert.value(g)
    rgb_bleu.value(b)

def changement_luminosite():
    brut = photoCell.read_u16()
    ratio = (brut - PHOTO_SOMBRE) / (PHOTO_CLAIR - PHOTO_SOMBRE)
    ratio = max(0, min(1, ratio))
    obscure = 1 - ratio
    valeur_finale = int(LUMIERE_MIN + (obscure ** 2) * (LUMIERE_MAX-LUMIERE_MIN))
    pwm_led.duty_u16(valeur_finale)
    print(valeur_finale)

# Methode Buzzer
def type_buzzer(situation):
    for freq, duration in tableau_son[situation]:
        b = PWM(buzzer, freq=freq, duty_u16=32768)
        sleep(duration)
        b.deinit()
        sleep(0.1) 

# Methode Acces au Coffre
def acces_refuse(essais):
    essais += 1
    couleur_rgb(0, 1, 1)
    type_buzzer("refuse")
    couleur_rgb(1, 1, 1)
    print("Essai {}/3".format(essais, MAX_ESSAIS))
    
    if essais > MAX_ESSAIS:
        show_message("TROP D'ESSAIS", "FERME POUR {}".format(LOCK_TIME)) #LCD SHOWS THE MESSAGE
        fin = ticks_add(ticks_ms(), LOCK_TIME * 1000)
        type_buzzer("rejet")

        while ticks_diff(fin, ticks_ms()) > 0:
            couleur_rgb(0,1,1)
            if reed.value() == 1:
                coffre_breach()
            sleep(0.1)

        couleur_rgb(1, 1, 1)
        show_message("VERROUILLE", "APPROCHEZ BADGE")
        essais = 0
    return essais

def coffre_ouvert_fermer():
    debut_ouverture = ticks_ms()
    est_ouvert = False
    prochain_bip = debut_ouverture

    while True:
        if reed.value() == 1:
            changement_luminosite()
            if not est_ouvert:
                est_ouvert = True
                show_message("COFFRE", "OUVERT")
            if ((ticks_diff(ticks_ms(), debut_ouverture) > DELAI_ALARME) 
                    and ticks_diff(ticks_ms(), prochain_bip) >= 0):
                show_message("FERME LE", "COFFRE-FORT!")
                type_buzzer("long_ouvert")
                prochain_bip = ticks_add(ticks_ms(), 2000)
        else :
            pwm_led.duty_u16(0)

            if est_ouvert:
                sleep(0.2)
                if reed.value() == 0:
                    return True
            elif ticks_diff(ticks_ms(), debut_ouverture) > DELAI_ALARME:
                return False 
        sleep(0.05)

# Coffre ouvert
def coffre_ouvert():
    set_angle(0)
    coffre_ouvert_fermer()
    fermer_coffre()

# Coffre ferme
def fermer_coffre():
    set_angle(90)
    couleur_rgb(1, 1, 1)
    pwm_led.duty_u16(0)
    type_buzzer("ferme")
    show_message("COFFRE", "FERME")

# Main program
# Reed = 0 - Aimant (fermer)
# Reed = 1 - Pas aimant (ouvert)
try :
    set_angle(90)
    pwm_led.duty_u16(0)
    couleur_rgb(1, 1, 1)
    show_message("SCANNER PRET", "APPROCHEZ BADGE") 
    essais = 0
    while True: 
        if scanner():
            couleur_rgb(1, 0, 1)
            type_buzzer("accepte")
            coffre_ouvert()
        else:
            essais = acces_refuse(essais)

except KeyboardInterrupt:
    print('Arrêt du programme')
    show_message("ARRET", "COFFRE-FORT")
    couleur_rgb(1, 1, 1)
    pwm_led.deinit()
    servo.deinit()