from micropython import const
import framebuf
# Exemple avec ESP32 : SDA = GPIO 21, SCL = GPIO 22
# (Sur Raspberry Pi Pico, utilisez par ex. sda=Pin(0), scl=Pin(1) ou Pin(4)/Pin(5))
i2c = SoftI2C(sda=Pins.A1, scl=Pins.A2)
 
oled = ssd1306.SSD1306_I2C(128, 32, i2c)




oled.fill(0)                  # Efface l'écran
oled.text("Bonjour!", 0, 0)    # Ligne 1 (y = 0)
oled.text("OLED 0.91 128x32", 0, 16)  # Ligne 2 (y = 16)
oled.rect(0, 0, 128, 32, 1)   # Bordure autour de l'écran
oled.show()                   
