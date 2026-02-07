"""Train a YOLOv8 model to detect the fishing bobber.

Prerequisites:
    1. Collect screenshots with collect_data.py.
    2. Label them in YOLO format (one .txt per image in dataset/labels/).
    3. Create dataset/classes.txt containing: bobber
    4. Run: python train.py

The trained weights will be saved to models/bobber_best.pt.
"""

import os
import shutil
from ultralytics import YOLO


def get_dataset_yaml():
    """Get the path to the Roboflow dataset.yaml file."""
    dataset_dir = os.path.abspath(os.path.join("dataset", "wow-fishing.v1i.yolov8"))
    yaml_path = os.path.join(dataset_dir, "data.yaml")

    if not os.path.exists(yaml_path):
        raise FileNotFoundError(f"Dataset not found at {yaml_path}. "
                                "Please download the Roboflow dataset first.")

    print(f"Using Roboflow dataset: {yaml_path}")
    print("Classes: fishing0 (bobber), fishing1 (splash)")
    return yaml_path


def get_device():
    """Detect the best available device for training."""
    import torch
    if torch.cuda.is_available():
        print(f"Using NVIDIA GPU: {torch.cuda.get_device_name(0)}")
        return 0
    elif torch.xpu.is_available():
        # Ultralytics doesn't support XPU directly, but we can try via IPEX
        print(f"Intel XPU detected: {torch.xpu.get_device_name(0)}")
        print("Note: Ultralytics has limited XPU support. Using CPU for compatibility.")
        print("Training will still be reasonably fast with your CPU.")
        return "cpu"
    else:
        print("Using CPU")
        return "cpu"


def main():
    yaml_path = get_dataset_yaml()
    device = get_device()

    # Start from the YOLOv8 nano model (fast inference).
    model = YOLO("yolov8n.pt")

    model.train(
        data=yaml_path,
        epochs=50,
        imgsz=640,
        batch=16,
        name="bobber_detector",
        project="runs",
        device=device,
    )

    # Copy best weights to the models directory.
    # Find the best.pt file - it may be in different locations depending on run
    import glob
    possible_paths = [
        os.path.join("runs", "bobber_detector", "weights", "best.pt"),
        os.path.join("runs", "detect", "bobber_detector", "weights", "best.pt"),
        os.path.join("runs", "detect", "runs", "bobber_detector", "weights", "best.pt"),
    ]
    # Also check for numbered runs (bobber_detector2, bobber_detector3, etc.)
    for pattern in ["runs/**/bobber_detector*/weights/best.pt"]:
        possible_paths.extend(glob.glob(pattern, recursive=True))

    best_weights = None
    for path in possible_paths:
        if os.path.exists(path):
            best_weights = path
            break

    os.makedirs("models", exist_ok=True)
    dest = os.path.join("models", "bobber_best.pt")
    if best_weights:
        shutil.copy2(best_weights, dest)
        print(f"Best weights copied from {best_weights} to {dest}")
    else:
        # Find the most recent best.pt
        all_best = glob.glob("runs/**/best.pt", recursive=True)
        if all_best:
            # Get the most recently modified one
            latest = max(all_best, key=os.path.getmtime)
            shutil.copy2(latest, dest)
            print(f"Best weights copied from {latest} to {dest}")
        else:
            print("Warning: best.pt not found. Check training output in runs/")


if __name__ == "__main__":
    main()
