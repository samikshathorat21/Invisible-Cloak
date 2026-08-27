# 🪄 Invisible Cloak — Real-Time OpenCV Magic

An advanced, production-quality computer vision project that lets you experience the magic of an invisibility cloak in real-time. Using a webcam, the application segments a specially colored cloak (Blue, Green, Red, or Custom) using HSV color space thresholding and seamlessly composites the background over it.

## 🎥 How It Works
```text
      Webcam Frame
           │
           ▼
  BGR to HSV Conversion
           │
           ▼
   Color Segmentation ───► Dual-range Red / Single-range Blue, Green, Custom
           │
           ▼
     Mask Cleanup ───────► Gaussian Blur, Morphological Open/Close, Dilation
           │
           ▼
   Contour Filtering ────► Ignores noise smaller than min_contour_area
           │
           ▼
    Alpha Compositing ───► Soft/feathered edges using floating-point blending
           │
           ▼
   Magic VFX Overlay ────► Faint outlines, glow, and shimmer effects
           │
           ▼
      Final Output
```

---

## ✨ Features
- **Real-Time Color Segmentation:** Instantly detects configured colors (Blue, Green, Red, Custom) under varying light.
- **Robust Background Calibration:** Discards sensor noise and warms up camera exposure before computing a high-fidelity median background.
- **Interactive Tuning:** Sliders allow you to adjust the H, S, V bounds in real-time.
- **Feathered/Soft Edges:** Uses floating-point alpha-blending for high-quality boundaries rather than jagged edges.
- **Camera Movement Alert:** Warns the user when camera shifting is detected.
- **Professional HUD:** Live status display showing FPS, detected cloak percentage, configuration details, and active settings.
- **Local Recorder & Capture:** Capture high-quality screenshots and record live videos.
- **Completely Offline:** Processing is done entirely on your local machine.

---

## 🛠️ Requirements
- Python 3.10+
- OpenCV (`opencv-python`)
- NumPy

---

## 🚀 Installation & Running

1. **Clone or Navigate to the Directory:**
   ```bash
   cd Invisible-Cloak
   ```

2. **Create and Activate a Virtual Environment:**
   - **Windows:**
     ```bash
     python -m venv .venv
     .venv\Scripts\activate
     ```
   - **macOS/Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch the Application:**
   ```bash
   python main.py
   ```

---

## 🎮 Keyboard Controls

| Key | Action |
|---|---|
| `SPACE` or `B` | Re-calibrate the background reference |
| `C` | Toggle interactive HSV trackbar calibration window |
| `D` | Toggle Debug Mode (shows raw frames, masks, and output in grid) |
| `M` | Toggle horizontal mirror view |
| `S` | Save a timestamped screenshot to `screenshots/` |
| `R` | Start/Stop local video recording to `recordings/` |
| `1` | Switch cloak detection to **Blue** |
| `2` | Switch cloak detection to **Green** |
| `3` | Switch cloak detection to **Red** |
| `Q` or `ESC` | Exit the application |

---

## ⚙️ Configuration (`config.json`)
The application is fully configurable without modifying source code. Edit `config.json` to customize values:
- `camera_index`: Index of your webcam (default: `0`).
- `mirror`: Enable/disable mirror view (`true`/`false`).
- `cloak_color`: The target color (`"blue"`, `"green"`, `"red"`, `"custom"`).
- `min_contour_area`: Filters out small colored background noise (default: `1000`).
- `soft_mask`: Feathers edges of the cloak (`true`/`false`).
- `shimmer_effect` & `glow_effect`: Optional wizard-like visual elements.

---

## 📝 Limitations & Troubleshooting
- **Static Camera Required:** The camera must remain stationary. Shifting the camera will mismatch the background. Press `SPACE` to recalibrate if this occurs.
- **Lighting Shifts:** Drastic changes in ambient lighting will affect HSV color range accuracy. Press `C` to open the calibration trackbars and tune the ranges instantly.
- **Color Overlap:** Avoid wearing clothes that match the cloak color, or having similarly colored items in the background.
- **Low FPS:** Ensure you are using a USB 3.0 port if using an external webcam, and close heavy background programs.

---

## 🔒 Security and Privacy
Your privacy is fully protected. Camera frames and processed video feeds are handled entirely in-memory and saved strictly to your local computer in the `screenshots/` and `recordings/` directories. No data is sent over the internet or uploaded to any external server.
