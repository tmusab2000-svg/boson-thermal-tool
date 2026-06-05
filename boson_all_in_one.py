import cv2
import numpy as np
import time
import os

# =============================
# Kamera finden
# =============================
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

CAM_INDEX = find_camera()

USE_CAMERA = CAM_INDEX != -1

# =============================
# Fake Temperatur erzeugen
# =============================
def generate_fake_temp():
    img = np.ones((480, 640), dtype=np.float32) * 20

    cv2.circle(img, (320, 240), 80, 80, -1)
    cv2.circle(img, (200, 150), 50, 50, -1)
    cv2.circle(img, (450, 300), 60, 60, -1)

    noise = np.random.normal(0, 1, img.shape)
    img += noise

    return img

# =============================
# Farbpalette
# =============================
COLORMAPS = [
    cv2.COLORMAP_JET,
    cv2.COLORMAP_INFERNO,
    cv2.COLORMAP_HOT,
    cv2.COLORMAP_RAINBOW
]

current_colormap = 0

# =============================
# Maus
# =============================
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

# =============================
# Screenshot
# =============================
def save_screenshot(frame):
    if not os.path.exists("screenshots"):
        os.makedirs("screenshots")
    filename = f"screenshots/img_{int(time.time())}.png"
    cv2.imwrite(filename, frame)
    print("📸 Screenshot:", filename)

# =============================
# MAIN
# =============================
def main():
    global rx1, ry1, rx2, ry2, current_colormap

    if USE_CAMERA:
        cap = cv2.VideoCapture(CAM_INDEX, cv2.CAP_DSHOW)
        print("🔥 Kamera erkannt → Live Modus")
    else:
        print("⚠️ Keine Kamera → Fake Modus")

    cv2.namedWindow("Boson Tool")
    cv2.setMouseCallback("Boson Tool", draw_rectangle)

    while True:

        # ===== Kamera =====
        if USE_CAMERA:
            ret, frame = cap.read()
            if not ret:
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.equalizeHist(gray)
            temp = gray

        # ===== Fake =====
        else:
            temp = generate_fake_temp()
            gray = cv2.normalize(temp, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

        vis = cv2.applyColorMap(gray, COLORMAPS[current_colormap])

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

                unit = "°C (fake)" if not USE_CAMERA else "raw"

                cv2.putText(vis, f"Min: {val_min:.2f} {unit}", (10,30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
                cv2.putText(vis, f"Max: {val_max:.2f} {unit}", (10,60),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
                cv2.putText(vis, f"Mean: {val_mean:.2f} {unit}", (10,90),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

        cv2.imshow("Boson Tool", vis)

        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            break
        elif key == ord('f'):
            current_colormap = (current_colormap + 1) % len(COLORMAPS)
        elif key == ord('s'):
            save_screenshot(vis)
        elif key == ord('c'):
            rx1 = ry1 = rx2 = ry2 = -1

    if USE_CAMERA:
        cap.release()

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()