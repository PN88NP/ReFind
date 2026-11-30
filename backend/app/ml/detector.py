from functools import lru_cache

from PIL import Image
from ultralytics import YOLO

from app.ml.preprocessing import prepare_image


@lru_cache(maxsize=1)
def get_detector():

    print("Loading YOLO...")

    model = YOLO("yolo11n.pt")

    print("YOLO loaded")

    return model


def detect_objects(image: Image.Image, confidence=0.50):

    model = get_detector()

    image = prepare_image(image)

    result = model.predict(
        source=image, conf=confidence, imgsz=640, device="cpu", verbose=False
    )[0]

    detections = []

    for box in result.boxes:
        class_id = int(box.cls.item())

        coordinates = [int(value) for value in box.xyxy[0].tolist()]

        detections.append(
            {
                "category": result.names[class_id],
                "confidence": round(float(box.conf.item()), 4),
                "box": coordinates,
            }
        )

    return detections


def crop_objects(image: Image.Image):

    image = prepare_image(image)

    detections = detect_objects(image)

    results = []

    for detection in detections:
        cropped = image.crop(tuple(detection["box"]))

        results.append(
            {
                "category": detection["category"],
                "confidence": detection["confidence"],
                "image": cropped,
            }
        )

    return results
