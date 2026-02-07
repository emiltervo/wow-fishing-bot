"""Collect splash screenshots for training.

This script rapidly captures screenshots when you press F9,
helping you catch the exact moment the bobber splashes.

Usage:
    1. Run this script
    2. Cast your fishing line in WoW
    3. When you see the bobber start to splash, press F9
    4. It will capture 10 rapid screenshots to catch the splash
    5. Press F10 when done collecting
"""

import os
import time
from pynput import keyboard
from capture import grab_screen

OUTPUT_DIR = "dataset/images"
os.makedirs(OUTPUT_DIR, exist_ok=True)

collecting = False
stop_flag = False
count = 0


def burst_capture():
    """Capture 10 rapid screenshots to catch the splash."""
    global count
    print("  Burst capturing...")
    for i in range(10):
        frame = grab_screen()
        timestamp = int(time.time() * 1000)
        filename = f"splash_{timestamp}_{count:04d}.png"
        filepath = os.path.join(OUTPUT_DIR, filename)

        import cv2
        cv2.imwrite(filepath, frame)
        count += 1
        time.sleep(0.05)  # 50ms between captures

    print(f"  Captured 10 frames ({count} total)")


def on_press(key):
    global stop_flag

    if key == keyboard.Key.f9:
        burst_capture()
    elif key == keyboard.Key.f10:
        stop_flag = True
        return False


def main():
    global stop_flag

    print("Splash screenshot collector ready.")
    print("  F9  = burst capture (10 rapid screenshots)")
    print("  F10 = stop")
    print("")
    print("TIP: Press F9 right when you see the bobber start to splash!")
    print("")

    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()

    print(f"Done. Collected {count} screenshots in {OUTPUT_DIR}/")
    print("")
    print("Next steps:")
    print("1. Open labelImg and label the splash images")
    print("2. For splashing bobbers, label them as 'splash' (class 1)")
    print("3. For normal bobbers, label them as 'bobber' (class 0)")
    print("4. Run: python train.py")


if __name__ == "__main__":
    main()
