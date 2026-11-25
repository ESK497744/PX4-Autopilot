import sys
import threading
import time

import cv2
import numpy as np
from gz.transport13 import Node
from gz.msgs10.image_pb2 import Image

PENCERE = "Gazebo X500 Depth - Canli Kamera"
VARSAYILAN_TOPIC = "/world/avci_course/model/x500_depth_0/link/camera_link/sensor/IMX214/image"
UYARI_SURESI = 10.0

TOPIC = sys.argv[1] if len(sys.argv) > 1 else VARSAYILAN_TOPIC

kilit = threading.Lock()
son_kare = None
kare_sayaci = 0
gecersiz_sayaci = 0
ilk_kare_zamani = None


def geri_cagri(msg):
    global son_kare, kare_sayaci, gecersiz_sayaci, ilk_kare_zamani
    veri = bytes(msg.data)
    if msg.width <= 0 or msg.height <= 0 or len(veri) != msg.width * msg.height * 3:
        gecersiz_sayaci += 1
        return
    kare = np.frombuffer(veri, dtype=np.uint8).reshape(msg.height, msg.width, 3)
    with kilit:
        if ilk_kare_zamani is None:
            ilk_kare_zamani = time.time()
        son_kare = kare
        kare_sayaci += 1


node = Node()
if not node.subscribe(Image, TOPIC, geri_cagri):
    raise SystemExit("HATA: Abonelik kurulamadi. Topic: " + TOPIC)

print("Gazebo kamerasina baglanildi.")
print("Topic: " + TOPIC)
print("Canli goruntu bekleniyor... Cikmak icin Q tusuna basin.")

cv2.namedWindow(PENCERE, cv2.WINDOW_NORMAL)
baslangic = time.time()
onceki_zaman = baslangic
onceki_sayi = 0
fps = 0.0
bildirildi = False
uyari_verildi = False

while True:
    with kilit:
        kare = son_kare
        sayi = kare_sayaci

    simdi = time.time()
    if simdi - onceki_zaman >= 1.0:
        fps = (sayi - onceki_sayi) / (simdi - onceki_zaman)
        onceki_sayi = sayi
        onceki_zaman = simdi

    if kare is None:
        if not uyari_verildi and simdi - baslangic > UYARI_SURESI:
            print("UYARI: %d saniyedir kare gelmiyor. Topic adini kontrol et: gz topic -l | grep IMX214" % UYARI_SURESI)
            uyari_verildi = True
        goruntu = np.zeros((480, 854, 3), dtype=np.uint8)
        cv2.putText(goruntu, "Kare bekleniyor...", (40, 240),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
    else:
        if not bildirildi:
            print("Kamera baglandi: %dx%d" % (kare.shape[1], kare.shape[0]))
            bildirildi = True
        goruntu = cv2.cvtColor(kare, cv2.COLOR_RGB2BGR)
        cv2.putText(goruntu, "FPS: %.1f" % fps, (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    cv2.imshow(PENCERE, goruntu)
    tus = cv2.waitKey(1) & 0xFF
    if tus in (ord("q"), ord("Q")):
        break
    if cv2.getWindowProperty(PENCERE, cv2.WND_PROP_VISIBLE) < 1:
        break

cv2.destroyAllWindows()
with kilit:
    toplam = kare_sayaci
    ilk = ilk_kare_zamani
print("Toplam kare: %d" % toplam)
if ilk is not None and toplam > 1:
    print("Ortalama FPS: %.1f" % ((toplam - 1) / (time.time() - ilk)))
print("Gecersiz mesaj: %d" % gecersiz_sayaci)
print("Kapatildi.")
