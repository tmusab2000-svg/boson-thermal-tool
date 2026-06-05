import cv2
import numpy as np
import time
import os

# Boson ist bei dir Kamera 2
CAM_INDEX = 2

# Farbpaletten
COLORMAPS = [
    cv2.COLORMAP_JET,
    cv2.COLORMAP_INFERNO,
    cv2.COLORMAP_HOT,
    cv2.COLORMAP_RAINBOW,
    cv2.COLORMAP_OCEAN,
    cv2.COLORMAP_BONE,
    cv2.COLORMAP_PINK
]
current_colormap = 0

# Rechteck-Koordinaten
drawing = False
ix = iy = -1
rx1 = ry1 = rx2 = ry2 = -1

def draw_rectangle(event, x, y, flags, param):
    global drawing, ix, iy, rx1, ry1, rx2, ry2

    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        ix, iy = x, y
        rx1, ry1, rx2, ry2 = x, y, x, y

    elif event == cv2.EVENT_MOUSEMOVE and drawing:
        rx2, ry2 = x, y

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        rx2, ry2 = x, y


def save_screenshot(frame):
    if not os.path.exists("screenshots"):
        os.makedirs("screenshots")
    filename = f"screenshots/boson_{int(time.time())}.png"
    cv2.imwrite(filename, frame)
    print("📸 Screenshot gespeichert:", filename)


def main():

    global rx1, ry1, rx2, ry2, current_colormap

    cap = cv2.VideoCapture(CAM_INDEX, cv2.CAP_DSHOW)

    if not cap.isOpened():
        print("❌ Fehler: Boson Kamera konnte nicht geöffnet werden!")
        return

    print("✅ Boson Kamera gestartet.")
    print("➡ Ziehe ein Rechteck mit der Maus")
    print("➡ F = Farbpalette wechseln")
    print("➡ S = Screenshot speichern")
    print("➡ C = Rechteck löschen")
    print("➡ ESC = beenden")

    cv2.namedWindow("Boson Live")
    cv2.setMouseCallback("Boson Live", draw_rectangle)

    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Kein Frame erhalten!")
            break

        # Wärmebild = Graustufen
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)

        # Farbpalette
        vis = cv2.applyColorMap(gray, COLORMAPS[current_colormap])

        # Rechteck + Werte
        if rx1 != -1 and ry1 != -1 and rx2 != -1 and ry2 != -1 and (rx1 != rx2 and ry1 != ry2):

            cv2.rectangle(vis, (rx1, ry1), (rx2, ry2), (255, 255, 255), 2)

            x1, y1 = min(rx1, rx2), min(ry1, ry2)
            x2, y2 = max(rx1, rx2), max(ry1, ry2)

            roi = gray[y1:y2, x1:x2]

            if roi.size > 0:
                val_min = int(np.min(roi))
                val_max = int(np.max(roi))
                val_mean = float(np.mean(roi))

                cv2.putText(vis, f"Min: {val_min}", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)
                cv2.putText(vis, f"Max: {val_max}", (10, 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)
                cv2.putText(vis, f"Mean: {val_mean:.1f}", (10, 90),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)

        cv2.imshow("Boson Live", vis)

        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            break

        if key == ord('f'):
            current_colormap = (current_colormap + 1) % len(COLORMAPS)
            print("🎨 Farbpalette geändert:", current_colormap)

        if key == ord('s'):
            save_screenshot(vis)

        if key == ord('c'):
            rx1 = ry1 = rx2 = ry2 = -1

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
