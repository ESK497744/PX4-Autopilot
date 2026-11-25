# Gazebo Kamera Görüntüsünü Python'da Canlı İzleme

Bu belge, Gazebo'daki X500 Depth İHA'nın OakD-Lite kamerasını Python penceresinde canlı göstermek için gereken adımları anlatır.

## Amaç

Simülasyondaki İHA kamerasının görüntüsünü OpenCV penceresinde gerçek zamanlı göstermek.

## Sistem mimarisi

```
Gazebo (gz sim) → X500 Depth → OakD-Lite / IMX214 kamera → gz-transport topic → camera_viewer.py → OpenCV penceresi
```

- Kamera: IMX214, 1920×1080, 30 Hz, RGB_INT8
- `camera_viewer.py` topic'e abone olur, her kareyi RGB'den BGR'ye çevirir ve ekranda gösterir.

## Ortam

Bu belge aşağıdaki ortamda test edildi:

- Windows 11, WSL2, Ubuntu 24.04.5 LTS
- PX4-Autopilot: `~/PX4-Autopilot`
- Python 3.12, sanal ortam: `~/px4-venv`
- Gazebo Harmonic (gz sim 8.15.0)
- GPU: NVIDIA RTX 4050 Laptop, 6 GB
- OpenCV 5.0.0

## Gerekli yazılımlar

- PX4 SITL (derlenmiş)
- Gazebo Harmonic
- Python bağlamaları: `gz.transport13`, `gz.msgs10`
- Python paketleri: `numpy`, `opencv` (`cv2`)

> Kurulum adımları henüz doğrulanmadı. PX4, Gazebo ve Python bağlamalarının kurulumu için takımın mevcut kurulum belgelerini kullanın.

## Python sanal ortamı

```bash
source ~/px4-venv/bin/activate
```

Prompt'ta `(px4-venv)` görünmeli. Bağlamaların erişilebildiğini şu komutla kontrol edin, `OK` yazmalı:

```bash
python3 -c "from gz.transport13 import Node; from gz.msgs10.image_pb2 import Image; print('OK')"
```

## Simülasyonu başlatma

Eski Gazebo süreci kalmış olabilir. Önce kontrol et, çıktı boş olmalı:

```bash
ps -ef | grep "gz sim" | grep -v grep
```

Çıktı doluysa kapat:

```bash
pkill -f "gz sim"
```

Avcı parkuru dünyasıyla başlat:

```bash
cd ~/PX4-Autopilot
GALLIUM_DRIVER=d3d12 MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA PX4_GZ_SIM_RENDER_ENGINE=ogre PX4_GZ_WORLD=avci_course make px4_sitl gz_x500_depth
```

`pxh>` istemi göründüğünde simülasyon hazırdır. Bu pencereye komut yazarken Ctrl+C'ye basma, simülasyon kapanır.

Başka bir dünya için `PX4_GZ_WORLD` değerini değiştir (ör. `walls`, `default`).

## Kamera topic'ini bulma

Simülasyon çalışırken:

```bash
gz topic -l | grep IMX214
```

Avcı parkurunda çıktı şuna benzer:

```
/world/avci_course/model/x500_depth_0/link/camera_link/sensor/IMX214/image
```

Çıktı boş dönerse simülasyonun çalışıp çalışmadığını kontrol et.

## Görüntüleyiciyi çalıştırma

```bash
cd ~/PX4-Autopilot/sim
python3 camera_viewer.py
```

Varsayılan topic avcı parkurudur. Başka bir dünya için topic'i argüman olarak ver:

```bash
python3 camera_viewer.py "/world/walls/model/x500_depth_0/link/camera_link/sensor/IMX214/image"
```

Pencere açılır, sol üstte FPS görünür.

## Kapatma

Pencereye tıklayıp `Q` tuşuna bas. Terminalde şu özet çıkar:

- `Toplam kare`
- `Ortalama FPS`
- `Gecersiz mesaj`

## Test sonuçları

Ortam: `avci_course`, 1920×1080, İHA yerde.

| Test | Sonuç |
|---|---|
| Görüntüleyici ortalama FPS | 30.0 (945 kare) |
| Geçersiz mesaj | 0 |
| Renk analizi (tek kare) | Maks \|R-G\| 121, Maks \|G-B\| 197, 228 farklı değer |
| Gri piksel oranı | %60.4 (büyük ihtimalle zemin ve gökyüzü) |
| Kamera canlılığı | İHA yerinde 90° döndürüldüğünde kare istatistikleri değişti (Maks \|R-G\| 102 → 246) |

Canlılık testi `renkli_test` dünyasında `gz service -s /world/renkli_test/set_pose` ile yapıldı. Bu test dünyası repoda yok.

Kalkıştan sonra görüntü değişimi henüz PX4 kalkışıyla test edilmedi.

## Sık karşılaşılan sorunlar

- **Pencere siyah kalıyor, kare gelmiyor:** Topic adı yanlış ya da simülasyon kapalı. `gz topic -l | grep IMX214` ile topic'i kontrol et.
- **Görüntü gri:** Dünyadaki malzemeler gri olabilir. `default` dünyası yalnızca zemin içerir. `walls` dünyasındaki malzemeler gri. `avci_course` renkli engeller içerir.
- **`QFontDatabase: Cannot find font directory` uyarıları:** Zararsız, görüntüyü etkilemez.
- **`gz gui -s ImageDisplay` çöküyor:** Bu eklenti bu ortamda Segmentation fault ile çöktü. Kullanma.
- **Gereksiz Gazebo süreçleri:** `ps -ef | grep "gz sim" | grep -v grep` ile kontrol et, fazlaları kapat.
