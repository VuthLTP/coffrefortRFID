# from mfrc522 import MFRC522
# import time

# rfid = MFRC522(17, 10, 9, 18, 21)

# while True:
#     version = rfid._rreg(0x37)

#     if version != 0:
#         print("✅ RC522 détecté :", hex(version))
#     else:
#         print("❌ Pas de réponse du RC522")

#     time.sleep(1)

from mfrc522 import MFRC522
import time

rfid = MFRC522(17, 10, 9, 18, 21)

print("RFID prêt")

while True:
    stat, _ = rfid.request(rfid.REQIDL)

    if stat == rfid.OK:
        print("✅ Carte lue !")

    time.sleep(0.2)