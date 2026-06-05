import cv2
import numpy as np
import time
import os

# ------------------------------
# Farbpaletten
# ------------------------------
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

# ------------------------------
# Mausvariablen
# ------------------------------
drawing = False
ix, iy = -1, -1
rx1, ry1, rx2, ry2 = -1, -1, -1, -1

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


# ------------------------------
# Screenshot speichern
# ------------------------------
def save_screenshot(frame):
    if not os.path.exists("screenshots"):
        os.makedirs("screenshots")
    filename = f"screenshots/screenshot_{int(time.time())}.png"
    cv2.imwrite(filename, frame)
    print(f"📸 Screenshot gespeichert: {filename}")


# ------------------------------
# CSV speichern (Helligkeitsmatrix)
# ------------------------------
def save_csv(data):
    if not os.path.exists("csv"):
        os.makedirs("csv")
    filename = f"csv/frame_{int(time.time())}.csv"
    np.savetxt(filename, data, delimiter=",", fmt="%d")
    print(f"📄 CSV gespeichert: {filename}")


# ------------------------------
# Hauptprogramm
# ------------------------------
def main():

    # Kamera öffnen (UVC)
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cap.isOpened():
        print("❌ Fehler: Kamera konnte nicht geöffnet werden!")
        return

    print("✅ Boson UVC-Modus gestartet.")
    print("➡ Mit der Maus ein Rechteck ziehen.")
    print("➡ S = Screenshot | C = löschen | F = Farbpalette | D = CSV")

    cv2.namedWindow("Boson Live")
    cv2.setMouseCallback("Boson Live", draw_rectangle)

    global current_colormap, rx1, ry1, rx2, ry2

    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Kein Frame erhalten!")
            break

        # UVC-Video ist 3-Kanal RGB → wir wandeln in Graustufen um
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Farbpalette anwenden
        vis = cv2.applyColorMap(gray, COLORMAPS[current_colormap])

        # Rechteck zeichnen und Werte berechnen
        if rx1 != rx2 and ry1 != ry2:
            cv2.rectangle(vis, (rx1, ry1), (rx2, ry2), (255, 255, 255), 2)

            x1, y1 = min(rx1, rx2), min(ry1, ry2)
            x2, y2 = max(rx1, rx2), max(ry1, ry2)

            roi = gray[y1:y2, x1:x2]

            if roi.size > 0:
                val_min = int(np.min(roi))
                val_max = int(np.max(roi))
                val_mean = float(np.mean(roi))

                cv2.putText(vis, f"Min: {val_min}", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)
                cv2.putText(vis, f"Max: {val_max}", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)
                cv2.putText(vis, f"Mean: {val_mean:.1f}", (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)

        cv2.imshow("Boson Live", vis)

        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            break
        if key == ord('c'):
            rx1, ry1, rx2, ry2 = -1, -1, -1, -1
        if key == ord('s'):
            save_screenshot(vis)
        if key == ord('d'):
            save_csv(gray)
        if key == ord('f'):
            current_colormap = (current_colormap + 1) % len(COLORMAPS)
            print("🎨 Farbpalette geändert.")

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
