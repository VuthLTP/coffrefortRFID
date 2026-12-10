from machine import Pin, ADC, PWM
from time import sleep

photoCell = ADC(Pin(2))              # GPIO2 = broche A1
photoCell.atten(ADC.ATTN_11DB)
pwm_led = PWM(Pin(7), freq=1000)     # GPIO7 = broche D4

try:
    while True:
        valeur = photoCell.read()
        pwm_led.duty(1023 - valeur // 4)
        print(valeur)
        sleep(0.3)
finally:
    pwm_led.deinit()