# WoW Fishing Bot

Automated World of Warcraft fishing bot using YOLOv8 for intelligent bobber and splash detection.

## Features

- **YOLOv8 Detection**: Uses computer vision to detect the fishing bobber and splashes, rather than simple color matching.
- **Splash Detection**: Can detect the "splash" animation when a fish bites (requires a model trained on splash class).
- **Pixel Detection Fallback**: Option to use traditional pixel-change detection if splash detection is disabled.
- **Auto Loot**: Automatically right-clicks to loot the fish after a bite.
- **Human-like Behavior**: Randomizes reaction times and cursor movements to reduce detection risk.
- **Configurable**: Easily adjust settings in `config.py` for your monitor, keybinds, and thresholds.

## Requirements

- Python 3.8+
- World of Warcraft (running in windowed or windowed-fullscreen mode recommended)

## Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/YOUR_USERNAME/wow-fishing-bot.git
    cd wow-fishing-bot
    ```

2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

3.  (Optional) Install PyTorch with CUDA support if you have an NVIDIA GPU for faster detection (see [pytorch.org](https://pytorch.org/get-started/locally/)).

## Configuration

Edit `config.py` to match your setup:

- `MONITOR`: Monitor to capture (1, 2, etc.)
- `FISHING_KEYBIND`: The key bound to your fishing skill in WoW.
- `TOGGLE_HOTKEY`: Key to start/stop the bot (default F10).
- `USE_SPLASH_DETECTION`: Set to `True` to use the trained model for bite detection, or `False` for pixel difference mode.

## Usage

1.  Launch World of Warcraft and equip your fishing pole.
2.  Run the bot:
    ```bash
    python bot.py
    ```
3.  Press the toggle hotkey (default `F10`) to start the bot.
4.  The bot will cast, detect the bobber, wait for a splash/bite, loot, and repeat.
5.  Press `Ctrl+C` in the terminal or the toggle hotkey to stop.

## Training

See `TRAINING.md` for instructions on how to train your own YOLOv8 model for bobber/splash detection.

## Disclaimer

Use this bot at your own risk. Automating gameplay may violate the Terms of Service of the game.
