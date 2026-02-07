"""Configuration settings for the fishing bot."""

# Which monitor to capture (1 = primary, 2 = secondary, etc.)
# Use None to auto-select primary monitor.
MONITOR = 2  # Your 1080p monitor

# Screen capture region: (left, top, width, height)
# Set to None to capture the entire selected monitor.
CAPTURE_REGION = None

# Fishing ability keybind (the key you press to cast).
FISHING_KEYBIND = "1"

# Path to the trained YOLO model weights.
MODEL_PATH = "models/bobber_best.pt"

# Use splash detection (requires model trained with splash class).
# Set to False to use pixel-change detection instead.
USE_SPLASH_DETECTION = True  # Using splash model

# Minimum confidence score to accept a bobber detection.
DETECTION_CONFIDENCE = 0.15

# Bite detection: mean pixel difference threshold.
# Increase if getting false positives, decrease if missing bites.
BITE_THRESHOLD = 5.0

# How many consecutive frames must exceed the threshold to confirm a bite.
BITE_CONFIRM_FRAMES = 2

# Padding (pixels) around the detected bobber bbox for the bite-monitoring crop.
BITE_REGION_PADDING = 40

# Delay after pressing the fishing keybind before looking for the bobber (seconds).
CAST_DELAY = 2.5

# Maximum time to wait for a bite after detecting the bobber (seconds).
BITE_TIMEOUT = 30.0

# Delay after right-clicking to loot before starting the next cast (seconds).
LOOT_DELAY = 1.0

# Stop the bot after this many casts. Set to 0 for unlimited.
MAX_CASTS = 0

# Hotkey to toggle the bot on/off.
TOGGLE_HOTKEY = "f10"

# Interval between bite-detection frame captures (seconds).
BITE_POLL_INTERVAL = 0.05
