import cv2
import numpy as np
import mediapipe as mp
import insightface
import json
import os
from numpy.linalg import norm

DB_FILE = "face_db.json"

# ---------- Utilities ----------
def cosine_similarity(a, b):
    return np.dot(a, b) / (norm(a) * norm(b) + 1e-6)

def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            data = json.load(f)
        return {k: np.array(v) for k, v in data.items()}
    return {}

def save_db(db):
    with open(DB_FILE, "w") as f:
        json.dump({k: v.tolist() for k, v in db.items()}, f)

# ---------- Init models ----------
detector = mp.solutions.face_mesh.FaceMesh(refine_landmarks=True)
rec_model = insightface.app.FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
rec_model.prepare(ctx_id=0)

# ---------- Enrollment ----------
def enroll_person(name, cap, num_frames=30):
    print(f"[INFO] Enrolling {name}...")
    embeddings = []
    count = 0
    while count < num_frames:
        ret, frame = cap.read()
        if not ret:
            break
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        faces = rec_model.get(rgb)
        if len(faces) > 0:
            emb = faces[0].normed_embedding
            embeddings.append(emb)
            count += 1
            cv2.putText(frame, f"Captured {count}/{num_frames}", (30, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Enrollment", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cv2.destroyWindow("Enrollment")
    if embeddings:
        return np.mean(embeddings, axis=0)
    return None

# ---------- Liveness (blink check) ----------
def detect_blink(landmarks, width, height):
    # EAR (Eye Aspect Ratio) using simple eye landmarks
    left_ids = [33, 160, 158, 133, 153, 144]
    right_ids = [362, 385, 387, 263, 373, 380]

    def eye_aspect_ratio(pts):
        A = np.linalg.norm(pts[1] - pts[5])
        B = np.linalg.norm(pts[2] - pts[4])
        C = np.linalg.norm(pts[0] - pts[3])
        return (A + B) / (2.0 * C)

    lm = np.array([(int(l.x * width), int(l.y * height)) for l in landmarks])
    left_eye = lm[left_ids]
    right_eye = lm[right_ids]
    ear = (eye_aspect_ratio(left_eye) + eye_aspect_ratio(right_eye)) / 2.0
    return ear < 0.2  # threshold for blink

# ---------- Verification loop ----------
def verify_loop(db, cap, threshold=0.45):
    blinked = False
    print("[INFO] Press 'q' to quit.")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, _ = frame.shape
        # detect face + embedding
        faces = rec_model.get(rgb)
        if len(faces) > 0:
            emb = faces[0].normed_embedding
            scores = {name: cosine_similarity(emb, temp) for name, temp in db.items()}
            best_person, best_score = max(scores.items(), key=lambda x: x[1])
            # check liveness
            results = detector.process(rgb)
            if results.multi_face_landmarks:
                if detect_blink(results.multi_face_landmarks[0].landmark, w, h):
                    blinked = True
            if best_score > threshold and blinked:
                label = f"Unlock for {best_person} ({best_score:.2f})"
                color = (0, 255, 0)
            else:
                label = "Access denied"
                color = (0, 0, 255)
            cv2.putText(frame, label, (30, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.imshow("Verification", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cv2.destroyAllWindows()

# ---------- Main ----------
if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    db = load_db()
    choice = input("Mode: (e)nroll or (v)erify? ")
    if choice.lower().startswith("e"):
        name = input("Enter person’s name: ")
        template = enroll_person(name, cap)
        if template is not None:
            db[name] = template
            save_db(db)
            print(f"[INFO] Enrolled {name}")
    else:
        if not db:
            print("[ERROR] No enrolled users. Run enrollment first.")
        else:
            verify_loop(db, cap)
    cap.release()
