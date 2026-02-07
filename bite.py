"""Bite detection via pixel-change monitoring in the bobber region."""

import time
import cv2
import numpy as np
from capture import grab_sub_region
import config


def wait_for_bite(bbox, capture_region_offset=(0, 0)):
    """Monitor the bobber region for a bite (splash / dip).

    Args:
        bbox: (x1, y1, x2, y2) bounding box of the detected bobber
              in screen-capture-relative coordinates.
        capture_region_offset: (left, top) offset of the capture region
              on the actual screen. Needed so we grab the correct
              absolute screen coordinates.

    Returns:
        True if a bite was detected, False if timed out.
    """
    x1, y1, x2, y2 = bbox
    pad = config.BITE_REGION_PADDING
    off_x, off_y = capture_region_offset

    # Compute the absolute screen region to monitor.
    rx = int(x1 - pad + off_x)
    ry = int(y1 - pad + off_y)
    rw = int((x2 - x1) + 2 * pad)
    rh = int((y2 - y1) + 2 * pad)

    # Clamp to non-negative.
    rx = max(rx, 0)
    ry = max(ry, 0)

    print(f"  [bite] Monitoring region: x={rx}, y={ry}, w={rw}, h={rh}")

    # Wait for bobber to settle after cast
    time.sleep(1.0)
    print("  [bite] Bobber settled, now watching for bite...")

    prev_frame = cv2.cvtColor(grab_sub_region(rx, ry, rw, rh), cv2.COLOR_BGR2GRAY)

    # Debug: save the region being monitored
    cv2.imwrite("bite_region_debug.png", prev_frame)
    print(f"  [bite] Saved bite_region_debug.png (shape: {prev_frame.shape})")
    confirm_count = 0
    deadline = time.monotonic() + config.BITE_TIMEOUT

    while time.monotonic() < deadline:
        time.sleep(config.BITE_POLL_INTERVAL)
        curr_frame = cv2.cvtColor(grab_sub_region(rx, ry, rw, rh), cv2.COLOR_BGR2GRAY)

        diff = cv2.absdiff(prev_frame, curr_frame)
        mean_diff = float(np.mean(diff))

        # Debug: print all changes periodically
        if mean_diff > 2.0:
            print(f"  [bite] diff={mean_diff:.1f} (threshold={config.BITE_THRESHOLD})")

        if mean_diff > config.BITE_THRESHOLD:
            confirm_count += 1
            if confirm_count >= config.BITE_CONFIRM_FRAMES:
                return True
        else:
            confirm_count = 0

        prev_frame = curr_frame

    return False
