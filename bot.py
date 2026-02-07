"""Main fishing bot loop."""

import time
import random
import math
import threading
from pynput import keyboard

import config
from capture import grab_screen, get_monitor_offset
from detect import BobberDetector
from bite import wait_for_bite
from input_control import cast_fishing, right_click


class FishingBot:
    def __init__(self):
        self.running = False
        self.detector = BobberDetector()
        self.cast_count = 0
        # Check if model supports fishing1 detection
        self.use_fishing1_detection = config.USE_SPLASH_DETECTION

        # Get the monitor's absolute offset for coordinate conversion.
        mon_off = get_monitor_offset()

        # Resolve capture region for mss and for coordinate offsets.
        if config.CAPTURE_REGION:
            self.region = {
                "left": config.CAPTURE_REGION[0] + mon_off[0],
                "top": config.CAPTURE_REGION[1] + mon_off[1],
                "width": config.CAPTURE_REGION[2],
                "height": config.CAPTURE_REGION[3],
            }
            self.region_offset = (config.CAPTURE_REGION[0], config.CAPTURE_REGION[1])
        else:
            self.region = None
            self.region_offset = (0, 0)

        # Store monitor offset for absolute coordinate conversion.
        self.monitor_offset = mon_off

    def log(self, msg):
        print(f"[{time.strftime('%H:%M:%S')}] {msg}")

    def _cast(self):
        self.log("Casting fishing line...")
        cast_fishing(config.FISHING_KEYBIND)
        time.sleep(config.CAST_DELAY)

    def _find_fishing0(self, max_attempts=5):
        """Try to detect the fishing0 in the current screen."""
        for attempt in range(max_attempts):
            frame = grab_screen(self.region)
            result = self.detector.detect(frame, target_class="fishing0")
            if result:
                cx, cy, bbox, conf, cls_name = result
                self.log(f"Bobber found at ({cx:.0f}, {cy:.0f}) conf={conf:.2f}")
                return result
            time.sleep(0.3)
        return None

    def _wait_for_fishing1(self, fishing0_cx, fishing0_cy):
        """Watch for fishing1 detection using YOLO model."""
        deadline = time.monotonic() + config.BITE_TIMEOUT
        poll_interval = 0.1  # Check 10 times per second

        while time.monotonic() < deadline:
            if not self.running:
                return None

            frame = grab_screen(self.region)
            result = self.detector.detect(frame, target_class="fishing1")

            if result:
                cx, cy, bbox, conf, cls_name = result
                self.log(f"Splash detected at ({cx:.0f}, {cy:.0f}) conf={conf:.2f}")
                return result

            time.sleep(poll_interval)

        return None

    def _move_cursor_away(self, cx, cy):
        """Move cursor away from fishing0 to avoid interfering with detection."""
        from input_control import _mouse

        # Random direction and distance (150-300 pixels away)
        angle = random.uniform(0, 2 * math.pi)  # Random angle
        distance = random.uniform(150, 300)

        # Calculate offset using angle
        offset_x = math.cos(angle) * distance
        offset_y = math.sin(angle) * distance

        abs_x = cx + self.region_offset[0] + self.monitor_offset[0] + offset_x
        abs_y = cy + self.region_offset[1] + self.monitor_offset[1] + offset_y

        # Add small random jitter for more human-like movement
        abs_x += random.uniform(-20, 20)
        abs_y += random.uniform(-20, 20)

        _mouse.position = (int(abs_x), int(abs_y))

    def _loot(self, cx, cy):
        """Right-click on the fishing0 to loot."""
        # Convert capture-relative coords to absolute screen coords.
        abs_x = cx + self.region_offset[0] + self.monitor_offset[0]
        abs_y = cy + self.region_offset[1] + self.monitor_offset[1]
        self.log(f"Looting at ({abs_x:.0f}, {abs_y:.0f})")
        right_click(abs_x, abs_y)
        time.sleep(config.LOOT_DELAY)

    def run(self):
        self.running = True
        self.cast_count = 0
        mode = "fishing1 detection" if self.use_fishing1_detection else "pixel detection"
        self.log(f"Bot started ({mode}). Press {config.TOGGLE_HOTKEY.upper()} to stop.")

        while self.running:
            # Check cast limit.
            if config.MAX_CASTS > 0 and self.cast_count >= config.MAX_CASTS:
                self.log(f"Reached max casts ({config.MAX_CASTS}). Stopping.")
                break

            self._cast()
            self.cast_count += 1

            detection = self._find_fishing0()
            if detection is None:
                self.log("Could not find fishing0. Recasting...")
                continue

            cx, cy, bbox, conf, cls_name = detection

            self.log("Watching for bite...")
            # Move cursor away from fishing0 during monitoring
            self._move_cursor_away(cx, cy)

            if self.use_fishing1_detection:
                # Use YOLO fishing1 detection
                fishing1 = self._wait_for_fishing1(cx, cy)
                if fishing1:
                    fishing1_cx, fishing1_cy, fishing1_bbox, fishing1_conf, _ = fishing1
                    self.log("Bite detected via fishing1!")
                    time.sleep(random.uniform(0.2, 0.4))  # Human-like delay before looting
                    self._loot(fishing1_cx, fishing1_cy)
                else:
                    self.log("No fishing1 detected (timeout). Recasting...")
            else:
                # Use pixel-change detection (fallback)
                bite = wait_for_bite(bbox, self.region_offset)
                if bite:
                    self.log("Bite detected!")
                    time.sleep(random.uniform(0.2, 0.4))  # Human-like delay before looting
                    self._loot(cx, cy)
                else:
                    self.log("No bite detected (timeout). Recasting...")

        self.log(f"Bot stopped. Total casts: {self.cast_count}")

    def stop(self):
        self.running = False


def main():
    bot = FishingBot()

    # Listen for the toggle hotkey in a background thread.
    toggle_key = getattr(keyboard.Key, config.TOGGLE_HOTKEY, None)

    def on_press(key):
        if key == toggle_key:
            if bot.running:
                bot.stop()
            else:
                # Restart in a new thread.
                t = threading.Thread(target=bot.run, daemon=True)
                t.start()

    listener = keyboard.Listener(on_press=on_press)
    listener.start()

    print(f"Press {config.TOGGLE_HOTKEY.upper()} to start/stop the bot.")
    print("Press Ctrl+C to exit.")

    # Start the bot immediately.
    try:
        bot.run()
    except KeyboardInterrupt:
        bot.stop()
        print("\nExited.")


if __name__ == "__main__":
    main()
