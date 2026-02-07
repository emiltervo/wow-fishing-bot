"""Screen capture utilities using mss."""

import numpy as np
import mss

import config


def get_monitor_offset():
    """Get the top-left offset of the configured monitor."""
    with mss.mss() as sct:
        monitor_idx = config.MONITOR if config.MONITOR else 1
        monitor = sct.monitors[monitor_idx]
        return (monitor["left"], monitor["top"])


def grab_screen(region=None):
    """Capture a region of the screen and return it as a BGR numpy array.

    Args:
        region: Dict with keys 'left', 'top', 'width', 'height'.
                If None, captures the entire selected monitor.

    Returns:
        numpy.ndarray in BGR format (H, W, 3).
    """
    with mss.mss() as sct:
        if region is None:
            monitor_idx = config.MONITOR if config.MONITOR else 1
            monitor = sct.monitors[monitor_idx]
        else:
            monitor = region

        img = sct.grab(monitor)
        # mss returns BGRA; drop alpha channel to get BGR.
        frame = np.array(img, dtype=np.uint8)[:, :, :3]
        return frame


def grab_sub_region(x, y, w, h):
    """Capture a small sub-region of the screen.

    Args:
        x, y: Top-left corner coordinates (relative to configured monitor).
        w, h: Width and height of the region.

    Returns:
        numpy.ndarray in BGR format.
    """
    # Add monitor offset to get absolute screen coordinates
    mon_left, mon_top = get_monitor_offset()
    region = {"left": int(x + mon_left), "top": int(y + mon_top), "width": int(w), "height": int(h)}
    return grab_screen(region)
