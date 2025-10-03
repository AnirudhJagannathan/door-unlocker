import cv2
import time
import json
import os

AUTHORIZED_FILE = "authorized.json"

# Load existing authorized users or start empty
if os.path.exists(AUTHORIZED_FILE):
    with open(AUTHORIZED_FILE, "r") as f:
        AUTHORIZED = json.load(f)
else:
    AUTHORIZED = {}

def save_authorized():
    with open(AUTHORIZED_FILE, "w") as f:
        json.dump(AUTHORIZED, f, indent=2)

def validate_qr(qr_data):
    try:
        secret, ts = qr_data.split(":")
        ts = int(ts)
    except Exception:
        return None, None

    now = int(time.time() * 1000)
    if abs(now - ts) > 30000:  # 30-second freshness window
        return None, None

    return secret, ts

def main():
    cap = cv2.VideoCapture(0)
    qr_detector = cv2.QRCodeDetector()

    print("[INFO] Show QR code to the camera. Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        label = "No QR detected"
        color = (0, 0, 255)

        # OpenCV QR decode
        data, points, _ = qr_detector.detectAndDecode(frame)
        if data:
            secret, ts = validate_qr(data)
            if secret:
                if secret in AUTHORIZED:
                    user = AUTHORIZED[secret]
                    label = f"✅ Unlock for {user}"
                    color = (0, 255, 0)
                else:
                    # Auto-enroll new device
                    AUTHORIZED[secret] = f"User-{len(AUTHORIZED)+1}"
                    save_authorized()
                    label = f"🆕 New device enrolled: {AUTHORIZED[secret]}"
                    color = (255, 165, 0)

        cv2.putText(frame, label, (30, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.imshow("QR Unlock Validator", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
