import cv2

# Kameraindex 0 = erste Kamera
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("❌ Kamera konnte nicht geöffnet werden!")
    exit()

print("✅ Boson Kamera gefunden.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Kein Frame erhalten!")
        break

    # ZEIGE FRAME-INFORMATIONEN
    print("Frame shape:", frame.shape, "dtype:", frame.dtype)
    print("Erste Pixelwerte:", frame[0, 0])

    # Zeige das Live-Bild
    cv2.imshow("Boson Live", frame)

    # Taste drücken zum Beenden
    if cv2.waitKey(1) & 0xFF == 27:  # ESC
        break

cap.release()
cv2.destroyAllWindows()
