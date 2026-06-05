import cv2

cap = cv2.VideoCapture(2, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("❌ Kamera 2 konnte nicht geöffnet werden!")
    exit()

ret, frame = cap.read()
print("Kamera 2 geöffnet:", ret)

if ret:
    print("Frame shape:", frame.shape, "dtype:", frame.dtype)
    cv2.imshow("Kamera 2", frame)
    cv2.waitKey(3000)

cap.release()
cv2.destroyAllWindows()
