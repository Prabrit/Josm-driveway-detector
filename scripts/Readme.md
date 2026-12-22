# Scripts Reference & Tunable Parameters

This directory contains the three core Python scripts that power the **JOSM Driveway Detector** pipeline — from fetching Mapbox Zoom 19 tiles and building ground-truth masks, to training the U-Net (`resnet34`) model and serving live GeoJSON detections to JOSM.

## Script Overview

| Script | Purpose | Key Inputs | Key Outputs |
|---|---|---|---|
| `prepare_driveway_dataset.py` | Downloads Mapbox Satellite Z19 tiles, slices them into `512×512` px chips, rasterizes masks, splits `train`/`val`, and builds an alignment preview. | `data/driveways.geojson`, `data/training_area.geojson`, `MAPBOX_TOKEN` | `driveway_dataset/` (`images/`, `masks/`, `chips.csv`, `preview_montage.png`), `tile_cache/` |
| `train_unet.py` | Trains a PyTorch U-Net (`segmentation-models-pytorch` with `resnet34` encoder) using masked BCE + Dice loss (ignoring `255`), random `256×256` crops, flips, and 90° rotations. | `driveway_dataset/images/`, `driveway_dataset/masks/` | `driveway_unet.pt` (best `val_iou` checkpoint) |
| `serve_josm.py` | Runs a Flask `/detect` endpoint that mosaics Mapbox Z19 tiles for any requested bbox, runs U-Net inference, filters/simplifies polygons, and opens a Cloudflare quick tunnel for JOSM. | `driveway_unet.pt`, `MAPBOX_TOKEN` | Live `https://*.trycloudflare.com/detect` endpoint returning GeoJSON |

---

## Execution Order

```bash
# 1. Build chips, masks, and alignment preview
export MAPBOX_TOKEN="pk.your_token_here"
python scripts/prepare_driveway_dataset.py

# 2. Train the U-Net model
python scripts/train_unet.py

# 3. Launch the Flask + Cloudflare Tunnel server for JOSM
python scripts/serve_josm.py
```

---

## Tunable Parameters

### 1. `prepare_driveway_dataset.py`

| Constant | Default | Description |
|---|---|---|
| `ZOOM` | `19` | Web Mercator (`EPSG:3857`) zoom level for Mapbox Satellite tiles. **Must match** the zoom level used in `serve_josm.py`. |
| `CHIP_PX` | `512` | Output chip size in pixels (`2×2` tiles of `256×256`). Must be a multiple of `256`. |
| `VAL_FRACTION` | `0.2` | Fraction of chips held out on the eastern side of the area so train and validation houses never overlap. |
| `MIN_COVERAGE` | `0.25` | Minimum fraction of a chip that must fall inside `training_area=yes` to be kept (skips mostly empty border chips). |

### 2. `train_unet.py`

| Constant | Default | Description |
|---|---|---|
| `EPOCHS` | `60` | Total training epochs (best checkpoint is saved automatically by `val_iou`). |
| `BATCH_SIZE` | `4` | Number of `256×256` random crops per training step. |
| `LR` | `3e-4` | AdamW learning rate. Drop to `1e-4` when fine-tuning an existing `driveway_unet.pt` on newly added blocks. |
| `SAMPLES_PER_EPOCH` | `64` | Random crops sampled per epoch. Bump to `128–192` as you add more neighborhood blocks. |

### 3. `serve_josm.py`

| Constant | Default | Description |
|---|---|---|
| `THRESHOLD` | `0.50` | Probability cutoff for driveway pixels. Overridable per request via `?thr=0.35` (more sensitive) or `?thr=0.60` (stricter). |
| `MIN_AREA_M2` | `5.0` | Drops tiny noisy detections smaller than this area (in square meters). |
| `MAX_AREA_M2` | `250.0` | Drops oversized merged blobs larger than this area (in square meters). |
| `SIMPLIFY_M` | `0.6` | Douglas-Peucker simplification tolerance in meters to produce clean, lightweight JOSM polygons. |
