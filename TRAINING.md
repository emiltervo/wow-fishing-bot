# Training Workflow

## Step 1: Collect Screenshots

Run the collector while you fish normally in WoW:

```
python collect_data.py
```

- Press **F9** each time your bobber is visible on screen (after casting, before the bite)
- Capture varied screenshots: different water, lighting, camera angles, times of day
- Aim for **50-100 images minimum** — more is better
- Press **F10** when done

Screenshots land in `dataset/images/`.

## Step 2: Label the Images

This is the manual part. You need to draw a bounding box around the bobber in each screenshot and save it in YOLO format.

Install LabelImg:
```
pip install labelImg
```

Create `dataset/classes.txt` with one line:
```
bobber
```

Then run:
```
labelImg dataset/images dataset/classes.txt
```

In LabelImg:
1. Set the output format to **YOLO** (button in the left sidebar)
2. Set the save directory to `dataset/labels/`
3. For each image, draw a rectangle around the bobber, select the "bobber" class, save, next image
4. Every image gets a matching `.txt` file in `dataset/labels/` with the bounding box coordinates

This is the most tedious step — expect to spend 20-30 minutes for 100 images.

## Step 3: Train

```
python train.py
```

This fine-tunes YOLOv8 nano on your labeled data for 50 epochs. It prints metrics after each epoch. When it finishes, it copies the best weights to `models/bobber_best.pt`.

## How to Know the Model is Good Enough

After training completes, look at the output for these metrics:

- **mAP50** (mean average precision at IoU 0.5) — this is the main one. You want **0.80+** for reliable use, **0.90+** is ideal.
- **Precision** and **Recall** — both should be above 0.75.

You can also test it visually:

```
python detect.py
```

This captures your current screen and tries to find the bobber. It saves `detection_test.png` with the bounding box drawn. Cast your line, alt-tab or run it while WoW is visible, and check if it correctly boxes the bobber.

## If Results Are Poor

- **Add more images** — especially of scenarios where it fails (different water colors, UI overlaps, night time)
- **Check your labels** — a misplaced box or missing label hurts small datasets disproportionately
- **Increase epochs** — edit `train.py` and bump from 50 to 100

## When to Hand It to the Bot

Once `python detect.py` consistently finds the bobber when you have a line cast (try it 5-10 times across different spots), the model is ready. Run `python bot.py` and it will use `models/bobber_best.pt` automatically.
