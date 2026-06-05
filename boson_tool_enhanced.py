import cv2
import numpy as np
import time
import random
import os

# ---------------------------------------------------
# TRUE  = echte Boson Kamera
# FALSE = Fake-Bilder zum Testen
# ---------------------------------------------------
REAL_MODE = True

# Farbpaletten
COLORMAPS = [
    cv2.COLORMAP_JET,
    cv2.COLORMAP_INFERNO,
    cv2.COLORMAP_HOT,
    cv2.COLORMAP_TWILIGHT,
    cv2.COLORMAP_RAINBOW,
    cv2.COLORMAP_OCEAN,
    cv2.COLORMAP_BONE,
    cv2.COLORMAP_PARULA,
    cv2.COLORMAP_PINK,
]
current_colormap = 0

# -------------------------------
# Globale Variablen (für Maus)\# -------------------------------
drawing = False
ix, iy = -1, -1
rx1, ry1, rx2, ry2 = -1, -1, -1, -1


# ------------------------------------------
# Mausfunktion für Rechteckauswahl
# ------------------------------------------
def draw_rectangle(event, x, y, flags, param):
    global ix, iy, rx1, ry1, rx2, ry2, drawing

    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        ix, iy = x, y
        rx1, ry1, rx2, ry2 = x, y, x, y

    elif event == cv2.EVENT_MOUSEMOVE:
        if drawing:
            rx2, ry2 = x, y

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        rx2, ry2 = x, y


# -------------------------------------------------
# Fake-Bild erzeugen (zum Testen ohne Kamera)
# -------------------------------------------------
def generate_fake_frame(width=320, height=256):
    base = np.random.randint(18000, 26000, (height, width), dtype=np.uint16)
    for _ in range(4):
        x = random.randint(0, width - 40)
        y = random.randint(0, height - 40)
        base[y:y+40, x:x+40] += random.randint(3000, 8000)
    return base


# -------------------------------------------------
# Temperatur in echte Celsius umrechnen (Boson approx)
# -------------------------------------------------
def boson_raw_to_celsius(raw):
    return (raw - 8192) / 50.0


# -------------------------------
# Screenshot speichern
# -------------------------------
def save_screenshot(frame):
    if not os.path.exists("screenshots"):
        os.makedirs("screenshots")
    filename = f"screenshots/screenshot_{int(time.time())}.png"
    cv2.imwrite(filename, frame)
    print(f"Screenshot gespeichert als {filename}")


# -------------------------------
# CSV speichern
# -------------------------------
def save_csv(data):
    if not os.path.exists("csv"):
        os.makedirs("csv")
    filename = f"csv/temperatur_{int(time.time())}.csv"
    np.savetxt(filename, data, delimiter=",")
    print(f"CSV gespeichert: {filename}")


# -------------------------------
# Hauptprogramm
# -------------------------------
def main():
    global rx1, ry1, rx2, ry2, current_colormap

    if REAL_MODE:
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not cap.isOpened():
            print("❌ Fehler: Kamera konnte nicht geöffnet werden.")
            return
        print("✅ Boson Kamera gestartet...")
    else:
        print("🟦 FAKE-MODUS AKTIV — Kamera wird simuliert 🟦")

    print("➡ Ziehe mit der Maus ein Rechteck, um Temperaturwerte zu messen.")
    print("➡ Drücke 'S' für Screenshot, 'F' für Farbwechsel, 'D' für CSV.")

    cv2.namedWindow("Boson Live")
    cv2.setMouseCallback("Boson Live", draw_rectangle)

    while True:
        if REAL_MODE:
            ret, frame = cap.read()
            if not ret:
                print("❌ Kein Frame erhalten!")
                break
            temp_frame = frame.view(np.uint16)
        else:
            temp_frame = generate_fake_frame()

        vis = cv2.normalize(temp_frame, None, 0, 255, cv2.NORM_MINMAX)
        vis = vis.astype(np.uint8)

        vis = cv2.applyColorMap(vis, COLORMAPS[current_colormap])

        if rx1 != rx2 and ry1 != ry2:
            cv2.rectangle(vis, (rx1, ry1), (rx2, ry2), (255, 255, 255), 2)

            x1, y1 = min(rx1, rx2), min(ry1, ry2)
            x2, y2 = max(rx1, rx2), max(ry1, ry2)
            roi = temp_frame[y1:y2, x1:x2]

            if roi.size > 0:
                t_min = boson_raw_to_celsius(np.min(roi))
                t_max = boson_raw_to_celsius(np.max(roi))
                t_mean = boson_raw_to_celsius(np.mean(roi))

                cv2.putText(vis, f"Min:  {t_min:.1f}C", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)
                cv2.putText(vis, f"Max:  {t_max:.1f}C", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)
                cv2.putText(vis, f"Mean: {t_mean:.1f}C", (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)

        cv2.imshow("Boson Live", vis)
        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            break
        if key == ord('c'):
            rx1, ry1, rx2, ry2 = -1, -1, -1, -1
        if key == ord('s'):
            save_screenshot(vis)
        if key == ord('d'):
            save_csv(temp_frame)
        if key == ord('f'):
            current_colormap = (current_colormap + 1) % len(COLORMAPS)
            print(f"Neue Farbpalette: {current_colormap}")

    if REAL_MODE:
        cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
