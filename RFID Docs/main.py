from machine import Pin, ADC, SoftSPI, PWM
from time import sleep, time, ticks_ms, ticks_diff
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

buzzer = PWM(Pin(6, Pin.OUT), freq=1000, duty=0)  # Initialisation du buzzer avec une fréquence de 1000 Hz et une intensité nulle

tableau_son = {
    "accepte": [(1000, 0.15), (2000, 0.3)],
    "refuse": [(300, 0.25), (300, 0.5)],
    "long_ouvert": [(500, 0.1), (1000, 0.1), (500, 0.1)],
    "rejet": [(1500, 0.2), (300, 0.2)]*5,
    "renforce": [(1000, 0.15), (2000, 0.3), (3000, 0.5)],
    "ferme": [(2000, 0.1), (1200, 0.1), (700, 0.25)],
}

pwm_led = PWM(Pin(7, Pin.OUT))
pwm_led.freq(1000)

rgb_rouge = Pin(Pin.board.D6, Pin.OUT)
rgb_vert = Pin(Pin.board.D7, Pin.OUT)
rgb_bleu = Pin(Pin.board.D8, Pin.OUT)


### SECTION METHODES ###

# def set_angle(angle):
#     # Calcul de la largeur d'impulsion en microsecondes
#     pulse_width = MIN_PULSE_US + (angle / 180) * (MAX_PULSE_US - MIN_PULSE_US)
    
#     # Conversion de la largeur d'impulsion en valeur de rapport cyclique pour PWM
#     duty_cycle = int((pulse_width / PERIOD_US) * 65535)
    
#     # Définition du rapport cyclique pour le servo
#     servo.duty_u16(duty_cycle)

# Methode Scanner
def scanner():
    BON_UID = (0xDE, 0xAD, 0xBE, 0xEF) # FAUX
    #BON_UID = (0x33, 0x59, 0x97, 0x13) # VRAI
    spi = SoftSPI( # Serial Peripheral Interface (SPI) configuration - Protocole de communication qui connecte un microcontroleur a un RFID reader
       baudrate=100000,
        polarity=0,
        phase=0,
        sck=Pin(Pin.board.D13),
        mosi=Pin(Pin.board.D11),
        miso=Pin(Pin.board.D12),
    )
    reader = MFRC522(spi=spi, gpioRst=Pin.board.D9, gpioCs=Pin.board.D10)
    while True:
        status, _ = reader.request(reader.REQIDL)
        if status == reader.OK:
            status, serial = reader.anticoll()
            if status == reader.OK:
                if serial[0] == 0x88:
                    print("This tag has a longer UID; this example supports 4-byte UIDs only.")
                else:
                    print("UID:", " ".join("{:02X}".format(byte) for byte in serial[:4]))
                    if tuple(serial[:4]) == BON_UID:
                        print("Accès autorisé")
                        return True
                    else:
                        print("Accès refusé")
                        return False
            else:
                print("Tag detected but UID could not be ready; try one tag at a time.")
            sleep(1)
        else:
            sleep(0.1)

# Methode Couleur RGB
def couleur_rgb(r=0, g=0, b=0):
    rgb_rouge.value(r)
    rgb_vert.value(g)
    rgb_bleu.value(b)

# Methode Accès au Coffre
def acces_coffre():
    MAX_ESSAIS = 3
    LOCK_TIME = 120
    compteur_essais = 0
    while True:
        if scanner():
            couleur_rgb(1, 0, 1)
            type_buzzer("accepte")
            return True
        couleur_rgb(0, 1, 1)
        type_buzzer("refuse")
        couleur_rgb(1, 1, 1)
        compteur_essais += 1

        if compteur_essais >= MAX_ESSAIS:
            print("Nombre maximum d'essais atteint. Coffre verrouillé pour {} secondes.".format(LOCK_TIME)) #LCD SHOWS THE MESSAGE
            couleur_rgb(0, 1, 1)
            type_buzzer("rejet")
            sleep(LOCK_TIME)
            couleur_rgb(1, 1, 1)
            compteur_essais = 0

# Changement luminosite avec la photocell
def change_intensite_luminosite():
        while True:
            valeur = photoCell.read()
            pwm_led.duty(valeur) 
            print(valeur)

# Clignotement RGB lors d'une violation
def clignotement_rgb():
    while True:
        type_buzzer("renforce")
        couleur_rgb(0, 1, 1)
        sleep(0.2)
        couleur_rgb(1, 1, 0)
        print("BREACH DETECTED")

# Coffre ouvert
def coffre_ouvert():
    DELAI_ALARME = 120000
    debut_ouverture = ticks_ms()
    change_intensite_luminosite()
    while True:
        if reed.value() == 1: 
            print("Coffre ouvert") #MESSAGE ON LCD
            if ticks_diff(ticks_ms(), debut_ouverture) > DELAI_ALARME:
                print("Délai d'alarme dépassé!")
                type_buzzer("long_ouvert")
            sleep(1)
        else:
            print("Coffre fermé")
            couleur_rgb(1, 1, 1)
            type_buzzer("ferme")
            pwm_led.duty(0)
            sleep(1)  

# Methode Buzzer
def type_buzzer(situation):
    buzzer.duty(0)  
    for freq, duration in tableau_son[situation]:
        buzzer.freq(freq)
        buzzer.duty(512)  
        sleep(duration)
        buzzer.duty(0)  
        sleep(0.1) 

# Main program
try :
    pwm_led.duty(0)
    rgb_rouge.value(1)
    rgb_vert.value(1)
    rgb_bleu.value(1)
    print("Scanner prêt. Approchez votre badge.") 
    scanner()
    while True:
        if acces_coffre():
            # set_angle(90)
            coffre_ouvert()
            # set_angle(0)
except KeyboardInterrupt:
    print('Arrêt du programme')
    pwm_led.deinit()
    servo.deinit()