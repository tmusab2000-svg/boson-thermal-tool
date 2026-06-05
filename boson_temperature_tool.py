import cv2
import numpy as np
import time
import os

# ===== Versuch echte Boson Temperatur =====
USE_REAL_TEMP = False

try:
    from flirpy.camera.boson import Boson
    cam = Boson()
    USE_REAL_TEMP = True
    print("🔥 Radiometric Mode aktiv (echte Temperatur)")
except:
    print("⚠️ Kein Radiometric Mode → fallback aktiv")

# ===== Kamera fallback =====
def find_camera():
    for i in range(5):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        if cap.isOpened():
            ret, _ = cap.read()
            if ret:
                cap.release()
                return i
        cap.release()
    return -1

if not USE_REAL_TEMP:
    CAM_INDEX = find_camera()
    cap = cv2.VideoCapture(CAM_INDEX, cv2.CAP_DSHOW)

# ===== Farbpalette =====
COLORMAPS = [cv2.COLORMAP_JET, cv2.COLORMAP_INFERNO, cv2.COLORMAP_HOT]
current_colormap = 0

# ===== Maus =====
drawing = False
rx1 = ry1 = rx2 = ry2 = -1

def draw_rectangle(event, x, y, flags, param):
    global drawing, rx1, ry1, rx2, ry2
    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        rx1, ry1 = x, y
        rx2, ry2 = x, y
    elif event == cv2.EVENT_MOUSEMOVE and drawing:
        rx2, ry2 = x, y
    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        rx2, ry2 = x, y

cv2.namedWindow("Boson Temperature Tool")
cv2.setMouseCallback("Boson Temperature Tool", draw_rectangle)

while True:

    # ===== REAL TEMPERATURE =====
    if USE_REAL_TEMP:
        raw = cam.grab()
        temp = raw / 100.0  # echte °C

        gray = cv2.normalize(temp, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        vis = cv2.applyColorMap(gray, COLORMAPS[current_colormap])

    # ===== FALLBACK =====
    else:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)
        vis = cv2.applyColorMap(gray, COLORMAPS[current_colormap])
        temp = gray

    # ===== ROI =====
    if rx1 != -1 and ry1 != -1 and rx2 != -1 and ry2 != -1:

        x1, y1 = min(rx1, rx2), min(ry1, ry2)
        x2, y2 = max(rx1, rx2), max(ry1, ry2)

        roi = temp[y1:y2, x1:x2]

        if roi.size > 0:
            val_min = np.min(roi)
            val_max = np.max(roi)
            val_mean = np.mean(roi)

            cv2.rectangle(vis, (x1, y1), (x2, y2), (255,255,255), 2)

            unit = "°C" if USE_REAL_TEMP else "raw"

            cv2.putText(vis, f"Min: {val_min:.2f} {unit}", (10,30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
            cv2.putText(vis, f"Max: {val_max:.2f} {unit}", (10,60),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
            cv2.putText(vis, f"Mean: {val_mean:.2f} {unit}", (10,90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

    cv2.imshow("Boson Temperature Tool", vis)

    key = cv2.waitKey(1) & 0xFF

    if key == 27:
        break
    elif key == ord('f'):
        current_colormap = (current_colormap + 1) % len(COLORMAPS)
    elif key == ord('c'):
        rx1 = ry1 = rx2 = ry2 = -1

if not USE_REAL_TEMP:
    cap.release()

cv2.destroyAllWindows()