import cv2
import time

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("Keine Kamera gefunden")
    exit()

last = None

while True:
    ret, frame = cap.read()
    if not ret:
        print("Kein Frame!")
        break

    now = frame.sum()
    print("Frame-Summe:", now)

    if last is not None:
        if now != last:
            print("🟢 Neues Bild erkannt!")
        else:
            print("🔴 Gleiches Bild wie vorher!")
    last = now

    cv2.imshow("Test", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
