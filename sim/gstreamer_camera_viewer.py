#!/usr/bin/env python3

import argparse
import cv2


def main():
    parser = argparse.ArgumentParser(
        description="Gazebo GStreamer kamera yayinini OpenCV ile gosterir."
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5600)
    args = parser.parse_args()

    pipeline = (
        f"udpsrc address={args.host} port={args.port} "
        "caps=application/x-rtp,media=video,clock-rate=90000,"
        "encoding-name=H264,payload=96 "
        "! rtph264depay "
        "! avdec_h264 "
        "! videoconvert "
        "! video/x-raw,format=BGR "
        "! appsink drop=true max-buffers=1 sync=false"
    )

    cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)

    if not cap.isOpened():
        raise SystemExit(
            "Kamera acilamadi. OpenCV GStreamer destegini ve UDP yayinini kontrol edin."
        )

    window_name = "Dron kamerasi"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(window_name, 960, 540)

    print(f"Kamera yayini bekleniyor: {args.host}:{args.port}")
    print("Cikmak icin Q tusuna basin.")

    try:
        while True:
            ok, frame = cap.read()

            if not ok:
                print("Kare alinamadi.")
                break

            cv2.imshow(window_name, frame)

            if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q")):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
