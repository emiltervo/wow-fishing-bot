"""Keyboard and mouse input automation using pynput."""

import time
import random
from pynput.keyboard import Controller as KbController, Key
from pynput.mouse import Controller as MouseController, Button

_keyboard = KbController()
_mouse = MouseController()


def _random_delay(base, variance=0.15):
    """Sleep for base seconds plus a small random offset."""
    time.sleep(base + random.uniform(0, variance))


def cast_fishing(keybind="1"):
    """Press the fishing keybind to cast the line.

    Args:
        keybind: The key to press (single character or pynput Key name).
    """
    _keyboard.press(keybind)
    _random_delay(0.05)
    _keyboard.release(keybind)


def right_click(x, y):
    """Move the mouse to (x, y) and perform a right-click to loot.

    Args:
        x, y: Screen coordinates to click.
    """
    _mouse.position = (int(x), int(y))
    _random_delay(0.08)
    _mouse.click(Button.right, 1)
