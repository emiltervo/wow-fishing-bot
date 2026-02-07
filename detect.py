"""YOLO-based fishing0 detection."""

import cv2
from ultralytics import YOLO
import config


class BobberDetector:
    """Detects the fishing fishing0 in a screen capture using a trained YOLOv8 model."""

    def __init__(self, model_path=None, confidence=None):
        path = model_path or config.MODEL_PATH
        self.confidence = confidence or config.DETECTION_CONFIDENCE
        self.model = YOLO(path)
        # Get class names from the model itself
        self.class_names = self.model.names  # Dict like {0: 'fishing0', 1: 'fishing1'}

    def detect(self, frame, target_class=None):
        """Run inference on a BGR frame.

        Args:
            frame: numpy.ndarray in BGR format.
            target_class: Optional class name to filter for ("fishing0" or "fishing1").
                         If None, returns the best detection of any class.

        Returns:
            Tuple (center_x, center_y, bbox, conf, class_name) of the best detection,
            or None if no detection found above the confidence threshold.
            bbox is (x1, y1, x2, y2) in pixel coordinates.
        """
        # YOLO expects BGR which is what we already have from mss.
        results = self.model.predict(frame, verbose=False, conf=self.confidence)

        best = None
        best_conf = 0.0

        for result in results:
            for box in result.boxes:
                conf = float(box.conf[0])
                cls_id = int(box.cls[0])
                cls_name = self.class_names.get(cls_id, "unknown")

                # Filter by target class if specified
                if target_class and cls_name != target_class:
                    continue

                if conf > best_conf:
                    best_conf = conf
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    cx = (x1 + x2) / 2
                    cy = (y1 + y2) / 2
                    best = (cx, cy, (x1, y1, x2, y2), conf, cls_name)

        return best

    def detect_all(self, frame):
        """Run inference and return all detections.

        Returns:
            List of (center_x, center_y, bbox, conf, class_name) tuples.
        """
        results = self.model.predict(frame, verbose=False, conf=self.confidence)
        detections = []

        for result in results:
            for box in result.boxes:
                conf = float(box.conf[0])
                cls_id = int(box.cls[0])
                cls_name = self.class_names.get(cls_id, "unknown")
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                cx = (x1 + x2) / 2
                cy = (y1 + y2) / 2
                detections.append((cx, cy, (x1, y1, x2, y2), conf, cls_name))

        return detections


if __name__ == "__main__":
    # Quick standalone test: capture screen and try to detect fishing0/fishing1.
    from capture import grab_screen

    detector = BobberDetector()
    frame = grab_screen()

    # Detect all objects
    detections = detector.detect_all(frame)
    if detections:
        for cx, cy, bbox, conf, cls_name in detections:
            x1, y1, x2, y2 = [int(v) for v in bbox]
            color = (0, 255, 0) if cls_name == "fishing0" else (0, 0, 255)  # Green for fishing0, red for fishing1
            print(f"{cls_name} found at ({cx:.0f}, {cy:.0f}) conf={conf:.2f}")
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, f"{cls_name} {conf:.2f}", (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        cv2.imwrite("detection_test.png", frame)
        print("Saved detection_test.png")
    else:
        print("No detections found.")
