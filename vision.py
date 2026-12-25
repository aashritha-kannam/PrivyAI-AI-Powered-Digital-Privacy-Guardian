
import cv2
import os
import numpy as np

# Load face detection model
face_cascade_path = os.path.join(
    cv2.data.haarcascades,
    "haarcascade_frontalface_default.xml"
)

face_model = cv2.CascadeClassifier(face_cascade_path)

if face_model.empty():
    raise RuntimeError("Face detection model could not be loaded")


def detect_faces(image):
    img = np.array(image.convert("RGB"))
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

    faces = face_model.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )

    results = []

    for x, y, w, h in faces:
        results.append({
            "category": "Face",
            "text": "Detected Face",
            "risk": "High",
            "confidence": 0.85,
            "box": (int(x), int(y), int(x+w), int(y+h))
        })

    return results


def detect_qr_codes(image):
    img = np.array(image.convert("RGB"))
    detector = cv2.QRCodeDetector()
    results = []

    try:
        success, decoded, points, _ = detector.detectAndDecodeMulti(img)

        if success and points is not None:
            for point in points:
                x1 = int(point[:, 0].min())
                y1 = int(point[:, 1].min())
                x2 = int(point[:, 0].max())
                y2 = int(point[:, 1].max())

                results.append({
                    "category": "QR Code",
                    "text": "QR Code Detected",
                    "risk": "Medium",
                    "confidence": 0.95,
                    "box": (x1, y1, x2, y2)
                })

    except cv2.error:
        pass

    if not results:
        value, points, _ = detector.detectAndDecode(img)

        if points is not None:
            points = points.reshape(-1, 2)

            x1 = int(points[:, 0].min())
            y1 = int(points[:, 1].min())
            x2 = int(points[:, 0].max())
            y2 = int(points[:, 1].max())

            results.append({
                "category": "QR Code",
                "text": "QR Code Detected",
                "risk": "Medium",
                "confidence": 0.95,
                "box": (x1, y1, x2, y2)
            })

    return results


def analyze_image(image):
    results = []
    results.extend(detect_faces(image))
    results.extend(detect_qr_codes(image))

    return results

