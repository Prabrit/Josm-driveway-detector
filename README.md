| <img width="140" alt="JOSM_Driveway_Detector_logo" src="assets/logo.jpg"> | <h2>JOSM Driveway Detector</h2><p align="center"><a href="#features">Features</a> • <a href="#preview">Preview</a> • <a href="#how-it-works">How It Works</a> • <a href="#tech-stack">Tech Stack</a> • <a href="#project-structure">Project Structure</a> • <a href="#getting-started">Getting Started</a> • <a href="#josm-setup--running-the-script">JOSM Setup</a> • <a href="#configuration">Configuration</a> • <a href="#notes--known-limitations">Notes</a> • <a href="#contributing">Contributing</a></p> |
|:---:|:---|

[![Model](https://img.shields.io/badge/model-U--Net%20%28ResNet34%29-2d72d9.svg)](#tech-stack)
[![Platform](https://img.shields.io/badge/platform-Kaggle%20%2F%20Colab%20%2F%20Local-blue.svg)](#tech-stack)
[![Made with](https://img.shields.io/badge/made_with-PyTorch%20%2F%20Flask%20%2F%20GeoPandas-orange.svg)](#tech-stack)
[![JOSM](https://img.shields.io/badge/integration-JOSM%20%2B%20Jython-green.svg)](#josm-setup--running-the-script)


---
`JOSM Driveway Detector` is an end-to-end satellite imagery segmentation pipeline — a lightweight **U-Net (`resnet34` encoder)** workflow built for OpenStreetMap and JOSM mappers. It turns your own labeled GeoJSON driveway polygons into `512×512` px training chips using Mapbox Satellite Zoom 19 tiles, trains a custom PyTorch segmentation model, and serves real-time `nbcu:surface_type=driveway` GeoJSON polygons straight into **JOSM** using a **Jython** script over a Flask + Cloudflare Tunnel endpoint.

---

## Preview

### 1. Training Dataset Alignment (`preview_montage.png`)
<p align="center">
  <img src="assets/preview_montage.png" alt="Training dataset alignment — red = driveway mask, darkened = ignored" width="720"><br>
  <em>512×512 px Zoom 19 chips — red overlays are ground-truth driveway masks, darkened areas are outside <code>training_area=yes</code> (ignored).</em>
</p>

### 2. Training Input vs. Ground Truth vs. Model Output
<p align="center">
  <img src="assets/val_comparison.png" alt="Validation comparison — Satellite Image, Ground Truth, Model Prediction" width="720"><br>
  <em>Left: Raw satellite input • Center: Ground-truth mask (red) • Right: U-Net prediction (green, best <code>val_iou = 0.4609</code>).</em>
</p>

### 3. Live Detection Output in JOSM
<p align="center">
  <img src="assets/josm_output.png" alt="Detected driveway polygons in JOSM" width="720"><br>
  <em>Simplified GeoJSON polygons returned by the Flask + Cloudflare Tunnel endpoint, auto-tagged with <code>nbcu:surface_type=driveway</code>.</em>
</p>

---

## Features

- **Automated Chip & Mask Builder** — downloads Mapbox Satellite (`satellite-v9`) Zoom 19 tiles, slices them into `512×512` px chips (`2×2` tiles), and rasterizes masks with `0` (background), `1` (driveway), and `255` (ignored outside `training_area=yes`).
- **Alignment Verification Montage** — automatically generates `preview_montage.png` so you can visually confirm red driveway masks line up with real satellite imagery before spending GPU time.
- **Lightweight U-Net Training** — trains a `segmentation-models-pytorch` U-Net (`resnet34` encoder, ImageNet pretrained) with masked BCE + Dice loss, random `256×256` crops, flips, and 90° rotations.
- **Smart Validation Splitting** — holds out an eastern strip of chips (`VAL_FRACTION = 0.2`) so training and validation houses never overlap.
- **Fast Real-Time JOSM Server** — serves a `/detect` Flask endpoint that mosaics tiles for any requested bounding box, runs GPU inference in under 2 seconds, simplifies polygons, and returns ready-to-merge GeoJSON.
- **Zero-Config Public Tunneling** — spins up a `trycloudflare.com` quick tunnel automatically so JOSM can connect directly to a Kaggle or Colab GPU notebook.
- **One-Click Jython Integration** — run a Jython script right inside JOSM's **Scripting** plugin to send your current map view to the server and load the detected driveway polygons on a new layer.
- **Dynamic Sensitivity Tuning** — adjust detection strictness on the fly with `?thr=0.35` (detects more) or `?thr=0.60` (fewer false positives) without restarting the server.

---

## How It Works

```mermaid
graph TD
    A["JOSM Mapper exports<br>driveways.geojson & training_area.geojson"] --> B["prepare_driveway_dataset.py"]
    B --> C["Fetch Mapbox Z19 tiles<br><i>512×512 px chips</i>"]
    C --> D["Rasterize masks<br><i>0=bg, 1=driveway, 255=ignore</i>"]
    D --> E["train_unet.py<br><i>U-Net (ResNet34) + augmentations</i>"]
    E --> F["driveway_unet.pt<br><i>best val_iou checkpoint</i>"]
    F --> G["serve_josm.py<br><i>Flask /detect + Cloudflare Tunnel</i>"]
    H["JOSM Scripting Plugin<br><i>Jython script sends bbox</i>"] --> G
    G --> I["Filtered & simplified GeoJSON<br><i>nbcu:surface_type=driveway</i>"]
    I --> J["Loaded into JOSM<br><i>as editable data layer</i>"]

    classDef data fill:#A91D22,stroke:#6e1216,stroke-width:2px,color:#fff;
    classDef process fill:#D4AF37,stroke:#a5841f,stroke-width:2px,color:#2A1400;
    classDef server fill:#2d72d9,stroke:#1a4a91,stroke-width:2px,color:#fff;

    class A,I,J data;
    class B,C,D,E,F process;
    class G,H server;
```

---

## Tech Stack

- **PyTorch + `segmentation-models-pytorch`** — U-Net with pretrained `resnet34` encoder
- **GeoPandas, Rasterio, Shapely** — GeoJSON parsing, Web Mercator (`EPSG:3857`) projection, mask rasterization, and polygon simplification
- **OpenCV (`opencv-python-headless`) & Pillow** — tile mosaicking, reflection padding, and morphological mask cleanup
- **Flask + Cloudflare Tunnel (`cloudflared`)** — lightweight inference API exposed to JOSM
- **Mapbox Satellite API (`satellite-v9`, Zoom 19)** — imagery source fetched via each user's own `MAPBOX_TOKEN`
- **JOSM + Scripting Plugin (Jython)** — runs Python-syntax scripts inside the JVM to fetch and import GeoJSON layers

---

## Project Structure

```text
josm-driveway-detector/
├── .gitignore                        # Excludes tiles, generated chips, weights & secrets
├── README.md                         # Project documentation
├── requirements.txt                  # Python dependencies
├── assets/
│   ├── logo.png                      # Repository logo
│   ├── preview_montage.png           # Dataset alignment preview
│   ├── val_comparison.png            # Input vs Ground Truth vs Prediction
│   └── josm_output.png               # Detected polygons inside JOSM
├── data/
│   ├── README.md                     # Tagging schema & mask encoding guide
│   ├── driveways.geojson             # Mapped driveways (nbcu:surface_type=driveway)
│   └── training_area.geojson         # Complete-block outlines (training_area=yes)
├── josm/
│   └── detect_driveways.py           # Jython script run inside JOSM Scripting plugin
└── scripts/
    ├── README.md                     # Script reference & tunable parameters
    ├── prepare_driveway_dataset.py   # Tile downloader, chipper & mask generator
    ├── train_unet.py                 # U-Net training & checkpointing script
    └── serve_josm.py                 # Flask /detect server + Cloudflare tunnel
```

---

## Getting Started

Everything runs from a single notebook: [`notebooks/driveway_detector_pipeline.ipynb`](notebooks/driveway_detector_pipeline.ipynb).

1. **Upload / Open the notebook**
   - **Kaggle (recommended for free T4 GPU):** Click **Create → New Notebook → File → Import Notebook** and upload `notebooks/driveway_detector_pipeline.ipynb`. Enable **GPU T4 x2** (or T4) and **Internet** under Settings.
   - **Google Colab:** Click **File → Upload notebook**, choose `notebooks/driveway_detector_pipeline.ipynb`, and switch runtime to **T4 GPU**.
2. **Add your Mapbox token**
   Create a free Mapbox account, copy your `pk.` public token, and save it as a Secret named **`MAPBOX_TOKEN`** (enable Notebook Access).
3. **Upload your `data/` GeoJSONs**
   Upload `data/driveways.geojson` and `data/training_area.geojson` (either as a Kaggle dataset or directly into the Colab session files).
4. **Run the cells in order**
   - **Cell 1 — Dataset Prep:** Downloads Mapbox Z19 tiles, builds `512×512` px chips & masks, and displays `preview_montage.png`.
   - **Cell 2 — Training:** Trains the U-Net (`resnet34`) model and saves the best checkpoint to `driveway_unet.pt`.
   - **Cell 3 — Validation Preview:** Plots the 3-panel comparison and saves `val_comparison.png`.
   - **Cell 4 — JOSM Server:** Starts the Flask `/detect` endpoint with a Cloudflare quick tunnel and prints your `https://*.trycloudflare.com` URL.
---

## JOSM Setup & Running the Script

Because JOSM runs on Java, Python scripts inside JOSM use **Jython** (Python 2.7 running on the JVM) via the **Scripting** plugin.

### 1. Required Tools & Plugins to Install in JOSM

Open JOSM, go to **Edit → Preferences** (or press `F12`), and open the **Plugins** tab (the plug icon):

1. Click **Download list**.
2. Search for and check the following plugins:
   - **`scripting`** *(Required)* — lets you run Jython/JavaScript scripts directly inside JOSM.
   - **`geojson`** *(Recommended)* — ensures smooth reading/writing and layer handling for `.geojson` files.
   - **`utilsplugin2`** *(Recommended)* — useful geometry/selection helpers when cleaning up detected driveway polygons.
3. Click **OK** to install, then **restart JOSM**.

### 2. Configure the Jython Engine in the Scripting Plugin

After restarting JOSM:
1. Open the top menu: **Scripting → Configure...**
2. Check that a **Jython** scripting engine (`jython-standalone-*.jar`) is listed under **Script engines**.
   - If Jython is not bundled yet, download `jython-standalone-2.7.x.jar` from [jython.org/download](https://www.jython.org/download), then add it under **Scripting → Configure → Jython → Add JAR**.

### 3. Add the Jython Client Script (`josm/detect_driveways.py`)

This script grabs your current JOSM viewport bounding box, calls your running Kaggle/Flask `/detect` endpoint, saves the returned GeoJSON to a temp file, and opens it directly in JOSM:

```python
import os
from java.io import BufferedReader, InputStreamReader
from java.net import URL
from java.nio.file import Files, Paths, StandardCopyOption
from javax.swing import JOptionPane
from org.openstreetmap.josm.gui import MainApplication

COLAB_URL = "Paste your Cloudflare URL here"  
SAVE_PATH = "C:/Temp/nbcu_driveways.geojson"

# Size of the area sent to Colab, in degrees (0.0019 is about 190 m).
# Keep this at or below TILE_DEG in the Colab script.
MAX_SPAN = 0.0019


def read_stream(stream):
    """Read a Java InputStream into a Python string (used for server error messages)."""
    if stream is None:
        return ""
    reader = BufferedReader(InputStreamReader(stream, "UTF-8"))
    lines = []
    line = reader.readLine()
    while line is not None:
        lines.append(line)
        line = reader.readLine()
    reader.close()
    return "\n".join(lines)


map_frame = MainApplication.getMap()
map_view = map_frame.mapView if map_frame is not None else None

if map_view is None:
    JOptionPane.showMessageDialog(None, "Open a map/imagery layer and zoom into the client area first.")
else:
    bounds = map_view.getLatLonBounds(map_view.getBounds())

   
    cx = (bounds.getMinLon() + bounds.getMaxLon()) / 2.0
    cy = (bounds.getMinLat() + bounds.getMaxLat()) / 2.0
    half = MAX_SPAN / 2.0
    min_lon = max(bounds.getMinLon(), cx - half)
    max_lon = min(bounds.getMaxLon(), cx + half)
    min_lat = max(bounds.getMinLat(), cy - half)
    max_lat = min(bounds.getMaxLat(), cy + half)

    url_str = (
        COLAB_URL
        + "/detect?min_lon=" + str(min_lon)
        + "&min_lat=" + str(min_lat)
        + "&max_lon=" + str(max_lon)
        + "&max_lat=" + str(max_lat)
        + "&prompt=driveway"
    )

    try:
        target_path = Paths.get(SAVE_PATH)
        if target_path.getParent() is not None:
            Files.createDirectories(target_path.getParent())

        conn = URL(url_str).openConnection()
        conn.setConnectTimeout(15000)
        conn.setReadTimeout(120000)

        code = conn.getResponseCode()
        if code == 200:
            Files.copy(conn.getInputStream(), target_path, StandardCopyOption.REPLACE_EXISTING)
            JOptionPane.showMessageDialog(
                None,
                "Done! Open " + SAVE_PATH + " in JOSM (File > Open...) to review.\n"
                "Area sent: " + str(round(min_lon, 5)) + "," + str(round(min_lat, 5))
                + " to " + str(round(max_lon, 5)) + "," + str(round(max_lat, 5))
            )
        else:
            message = read_stream(conn.getErrorStream())
            JOptionPane.showMessageDialog(
                None,
                "Colab returned HTTP " + str(code) + ".\n\n" + message[:500]
                + "\n\nAlso check your Colab cell output."
            )
    except Exception as e:
        JOptionPane.showMessageDialog(None, "Error connecting to Colab: " + str(e))

```

*(Windows users: change `tmp_path` to something like `"C:\\Temp\\nbcu_driveways.geojson"`.)*

### 4. Run It in JOSM

1. Zoom in to a neighborhood block in JOSM (keep the view small — roughly 1–2 city blocks works best and fastest).
2. Go to **Scripting → Run...** in the top menu.
3. Select **Jython** as the language, paste or browse to `josm/detect_driveways.py`, update `SERVER_URL` with your active `trycloudflare.com` URL, and click **Run**.
4. Within a couple of seconds, a new GeoJSON layer will appear in JOSM with simplified polygons tagged:
   - `nbcu:feature=surface_area`
   - `nbcu:surface_type=driveway`
   - `area=yes`
5. Review the polygons against satellite imagery, tweak any rough edges, and merge them into your working layer.

---

## Configuration

### Tagging Schema (`data/`)

- **`data/driveways.geojson`** — Closed ways tagged `nbcu:surface_type=driveway` (plus `nbcu:feature=surface_area` and `area=yes`). Closed `LineString` ways exported from JOSM are automatically converted into valid polygons; open lines, points, and untagged features are skipped.
- **`data/training_area.geojson`** — Closed outlines tagged `training_area=yes` marking blocks where **every** driveway has been mapped. Pixels outside these outlines are marked `255` (ignore) so unmapped neighboring blocks don't hurt training.

### API Parameters (`/detect`)

| Parameter | Description | Default |
|---|---|---|
| `min_lon`, `min_lat`, `max_lon`, `max_lat` | Requested bounding box coordinates (`EPSG:4326`). | Required |
| `thr` | Probability threshold for driveway pixels (`0.35` = more sensitive, `0.60` = stricter). | `0.50` |

### Key Tunable Constants

- **`scripts/prepare_driveway_dataset.py`**: `ZOOM = 19`, `CHIP_PX = 512`, `VAL_FRACTION = 0.2`, `MIN_COVERAGE = 0.25`
- **`scripts/train_unet.py`**: `EPOCHS = 60`, `BATCH_SIZE = 4`, `LR = 3e-4`, `SAMPLES_PER_EPOCH = 64` (bump to `128–192` as you add more blocks)
- **`scripts/serve_josm.py`**: `THRESHOLD = 0.50`, `MIN_AREA_M2 = 5.0`, `MAX_AREA_M2 = 250.0`, `SIMPLIFY_M = 0.6`

---

## Notes & Known Limitations

- **Current baseline:** Trained on **79 mapped driveways** across **7 chips** (6 train, 1 val), reaching a peak **`val_iou` of `0.4609`** at epoch 40. Mapping 2–3 additional blocks (especially under tree shade or with parked cars) is the fastest way to push IoU higher.
- **Imagery Terms of Service:** Raw Mapbox satellite tiles and cached chips are intentionally excluded via `.gitignore` — every user fetches imagery directly using their own `MAPBOX_TOKEN` under Mapbox's Terms of Service.
- **Quick tunnel lifetime:** Cloudflare `trycloudflare.com` URLs stay active only while the server cell/process is running and rotate each time it restarts.

---

## Contributing

New labeled blocks, bug fixes, and model improvements are welcome.

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/AmazingFeature`).
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to your fork (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

---

## Acknowledgments

- Segmentation architecture powered by [`segmentation-models-pytorch`](https://github.com/qubvel-org/segmentation_models.pytorch) and [PyTorch](https://pytorch.org/).
- Mapping, plugins, and Jython scripting workflow built for [JOSM](https://josm.openstreetmap.de/).
- Public tunneling via [Cloudflare Tunnel (`cloudflared`)](https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/).

---

<p align="center">
  Built for faster, cleaner OpenStreetMap driveway mapping 🗺️
</p>
