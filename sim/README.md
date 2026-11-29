# Gazebo Kamera Görüntüsünü Python'da Canlı İzleme

Bu belge, PX4 SITL ve Gazebo Harmonic ortamındaki X500 Depth İHA kamerasından alınan görüntünün GStreamer üzerinden UDP ile Python/OpenCV penceresine aktarılmasını açıklar.

## 1. Sistem mimarisi

```text
Gazebo
  |
  v
X500 Depth - IMX214 kamera
  |
  v
Gazebo GstCameraSystem
  |
  v
GStreamer - H.264 / RTP
  |
  v
UDP 127.0.0.1:5600
  |
  v
sim/gstreamer_camera_viewer.py
  |
  v
OpenCV görüntü penceresi
