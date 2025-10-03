import cv2

# Dictionary of allowed QR secrets -> user names
ALLOWED_QR = {
    "anirudh_secret_token_12345": "Anirudh",
    "roommate1_secret_abc": "Roommate1",
    "roommate2_secret_xyz": "Roommate2"
}

qr_detector = cv2.QRCodeDetector()

def check_qr(frame):
    """Return decoded QR string if valid, else None."""
    data, points, _ = qr_detector.detectAndDecode(frame)
    if data:   # data is a string; empty string if nothing found
        return data
    return None

def qr_loop():
    cap = cv2.VideoCapture(0)
    print("[INFO] Show your QR code to the camera. Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        qr_result = check_qr(frame)
        if qr_result:
            color = (0, 255, 0)
            label = qr_result
        else:
            color = (0, 0, 255)
            label = "No valid QR detected"

        cv2.putText(frame, label, (30, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.imshow("QR Unlock", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    qr_loop()
