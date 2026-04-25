# air-canvas
# ✋ Air Canvas

Draw and type in the air using just your hand and a webcam — no mouse, no touchscreen, no stylus required.

Air Canvas uses **MediaPipe** hand tracking and **OpenCV** to detect your finger gestures in real time, letting you paint on a virtual canvas or type on a floating keyboard entirely through hand movements.

![Air Canvas Demo](air_canvas_20260421_141238.png)

---

## ✨ Features

- **Air Drawing** — Raise your index finger to draw; raise both index and middle fingers to hover/select without drawing
- **Color Palette** — Switch brush colors via the top UI bar using hover gestures
- **Undo & Clear** — Undo the last stroke or wipe the canvas clean
- **Save to PNG** — Export your drawing as a timestamped PNG file
- **Virtual Keyboard (Type Mode)** — Hover your fingertip over on-screen keys to type text in the air
- **Real-time HUD** — On-screen status bar shows current mode, color, and gesture state
- **Keyboard Shortcuts** — Full keyboard control for power users

---

## 🗂️ Project Structure

```
air-canvas/
├── main.py              # Entry point — main loop, camera setup, mode switching
├── hand_tracking.py     # MediaPipe hand detection & gesture recognition
├── canvas_logic.py      # Drawing layer, stroke management, undo, save
├── ui_overlay.py        # Top toolbar (color palette, mode buttons)
├── virtual_keyboard.py  # On-screen floating keyboard for type mode
└── requirements.txt     # Python dependencies
```

---

## 🖐️ Gesture Guide

| Gesture | Action |
|---|---|
| **Index finger only UP** | Draw (Draw Mode) / Hover keys (Type Mode) |
| **Index + Middle fingers UP** | Hover UI bar — no drawing |
| **Hover any button ~0.6s** | Trigger the button |

---

## ⌨️ Keyboard Shortcuts

| Key | Action |
|---|---|
| `Q` / `ESC` | Quit |
| `C` | Clear canvas / typed text |
| `Z` | Undo last stroke (Draw Mode) |
| `T` | Toggle between DRAW and TYPE mode |
| `S` | Save drawing as PNG |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- A working webcam

### Installation

1. Clone the repository:

```bash
git clone https://github.com/Radwa-jch/air-canvas.git
cd air-canvas
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

### Run

```bash
python main.py
```

The app will open a window titled **"Air Canvas"** at 1280×720. Your camera feed will appear with the drawing overlay and UI bar at the top.

---

## ⚙️ Configuration

You can tweak these constants at the top of `main.py`:

| Variable | Default | Description |
|---|---|---|
| `CAMERA_INDEX` | `0` | Webcam index (try `1` for external cameras) |
| `FRAME_WIDTH` | `1280` | Camera resolution width |
| `FRAME_HEIGHT` | `720` | Camera resolution height |
| `BRUSH_THICKNESS` | `10` | Drawing brush size in pixels |
| `BAR_HEIGHT` | `80` | Height of the top UI toolbar |
| `HOVER_FRAMES` | `18` | Frames to hover before a button triggers (~0.6s at 30fps) |
| `FLIP_FRAME` | `True` | Mirror the camera (recommended for natural drawing) |
| `SAVE_FOLDER` | `"."` | Directory where saved PNGs are stored |

---

## 🧠 How It Works

1. **Hand Tracking** (`hand_tracking.py`) — MediaPipe detects hand landmarks at 80% confidence. The module exposes the index and middle fingertip coordinates and determines the current gesture mode.

2. **Canvas Logic** (`canvas_logic.py`) — Maintains a transparent overlay image the same size as the camera frame. Strokes are drawn onto this layer and composited onto the live feed each frame. Supports undo via stroke history and PNG export with timestamps.

3. **UI Overlay** (`ui_overlay.py`) — Renders a toolbar at the top of the frame with color swatches and mode/action buttons. Hover detection uses a frame counter — hold a fingertip over a button for `HOVER_FRAMES` frames to trigger it.

4. **Virtual Keyboard** (`virtual_keyboard.py`) — In Type Mode, an on-screen keyboard is rendered on the lower portion of the frame. The same hover mechanism registers key presses from fingertip position.

5. **Main Loop** (`main.py`) — Orchestrates everything: reads frames, runs tracking, delegates to the correct mode (DRAW or TYPE), composites layers, and handles keyboard input.

---

## 📦 Dependencies

- [OpenCV](https://opencv.org/) — Camera capture and image rendering
- [MediaPipe](https://mediapipe.dev/) — Real-time hand landmark detection
- [NumPy](https://numpy.org/) — Image array operations

Install all with:

```bash
pip install opencv-python mediapipe numpy
```

---

## 📄 License

This project is open source. Feel free to fork, modify, and build on it.

---

## 🙌 Acknowledgements

Built with [MediaPipe Hands](https://mediapipe.dev/solutions/hands) by Google and [OpenCV](https://opencv.org/).
