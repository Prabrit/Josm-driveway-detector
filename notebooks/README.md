# Pipeline Notebook Guide

This folder contains the single end-to-end notebook that handles dataset preparation, U-Net training, validation visualization, and live JOSM inference.

| Cell / Section | Purpose | Key Outputs |
|---|---|---|
| **1. Dataset Preparation** | Fetches Mapbox Satellite Z19 tiles, slices `512×512` px chips, rasterizes masks (`0`=bg, `1`=driveway, `255`=ignore), splits `train`/`val`, and plots alignment preview. | `driveway_dataset/`, `preview_montage.png` |
| **2. Model Training** | Trains a PyTorch U-Net (`segmentation-models-pytorch`, `resnet34` encoder) using masked BCE + Dice loss, random `256×256` crops, flips, and 90° rotations. | `driveway_unet.pt` (best `val_iou`) |
| **3. Validation Comparison** | Overlays ground-truth (red) and model prediction (green) masks on a held-out validation chip. | `val_comparison.png` |
| **4. JOSM Inference Server** | Starts a Flask `/detect` endpoint and opens a `trycloudflare.com` quick tunnel for `josm/detect_driveways.py`. | Live GeoJSON API URL |

## Key Tunable Parameters

- **Dataset Prep:** `ZOOM = 19`, `CHIP_PX = 512`, `VAL_FRACTION = 0.2`, `MIN_COVERAGE = 0.25`
- **Training:** `EPOCHS = 60`, `BATCH_SIZE = 4`, `LR = 3e-4`, `SAMPLES_PER_EPOCH = 64` (raise to `128–192` as you add more blocks)
- **Inference Server:** `THRESHOLD = 0.50` (overridable via `?thr=0.35` or `?thr=0.60`), `MIN_AREA_M2 = 5.0`, `MAX_AREA_M2 = 250.0`, `SIMPLIFY_M = 0.6`
