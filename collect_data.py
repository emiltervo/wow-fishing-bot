"""Screenshot collector for building a bobber training dataset.

Usage:
    1. Open WoW and start fishing manually.
    2. Run: python collect_data.py
    3. Press F9 to save a screenshot of the current screen.
    4. Press F10 to stop collecting.
    5. Screenshots are saved to dataset/images/.

After collecting, label the images with a tool like LabelImg:
    pip install labelImg
    labelImg dataset/images dataset/classes.txt

Use YOLO format when labeling. Save label .txt files to dataset/labels/.
Create dataset/classes.txt with a single line: bobber
"""

import os
import time
from pynput import keyboard
from capture import grab_screen
import cv2
import config

SAVE_DIR = os.path.join("dataset", "images")
os.makedirs(SAVE_DIR, exist_ok=True)

_running = True
_capture_flag = False


def _on_press(key):
    global _running, _capture_flag
    try:
        if key == keyboard.Key.f9:
            _capture_flag = True
        elif key == keyboard.Key.f10:
            _running = False
    except AttributeError:
        pass


def main():
    global _running, _capture_flag

    region = None
    if config.CAPTURE_REGION:
        region = {
            "left": config.CAPTURE_REGION[0],
            "top": config.CAPTURE_REGION[1],
            "width": config.CAPTURE_REGION[2],
            "height": config.CAPTURE_REGION[3],
        }

    listener = keyboard.Listener(on_press=_on_press)
    listener.start()

    print("Dataset collector ready.")
    print("  F9  = save screenshot")
    print("  F10 = stop")
    count = 0

    while _running:
        if _capture_flag:
            frame = grab_screen(region)
            filename = os.path.join(SAVE_DIR, f"frame_{int(time.time())}_{count:04d}.png")
            cv2.imwrite(filename, frame)
            count += 1
            print(f"Saved {filename} ({count} total)")
            _capture_flag = False
        time.sleep(0.05)

    listener.stop()
    print(f"Done. Collected {count} screenshots in {SAVE_DIR}/")


if __name__ == "__main__":
    main()
