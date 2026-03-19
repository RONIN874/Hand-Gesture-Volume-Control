# Hand Gesture Volume Slider

## 1. Project Overview
This project allows you to control the system volume and media playback of your Windows machine completely hands-free using hand gestures detected via a webcam. By bringing your thumb and index finger together, the volume decreases; spreading them apart increases the volume in real-time. You can also play, pause, and mute media using gestures. It leverages **OpenCV** for video capture, **MediaPipe** for advanced hand-landmark tracking, **Pycaw** to directly interface with Windows system audio, and **PyAutoGUI** for media controls.

## 2. How It Works
- **MediaPipe** detects 21 hand landmarks in 3D space from the video feed.
- The **Thumb tip** (landmark 4) and **Index tip** (landmark 8) coordinate positions are continuously extracted.
- The Euclidean distance between these two points is calculated.
- This distance is mapped proportionally to the system volume decibel range.
- **Fingers apart → Volume up; Fingers close → Volume down**.

## 3. Installation Instructions

First, clone the repository and navigate into the project directory:
```bash
git clone <repo-url>
cd hand-gesture-volume-control
```

Install the required Python libraries using:
```bash
pip install -r requirements.txt
```

> [!NOTE]
> On the first run, the project will automatically download the official `hand_landmarker.task` AI model file from Google into your source folder.

## 4. Required Libraries

| Library | Purpose |
|---------|---------|
| `opencv-python` | Capturing webcam frames, image processing, and drawing the visual UI |
| `mediapipe` | Providing the AI hand landmark detection (Tasks API) |
| `numpy` | Linear interpolation (`np.interp`) to map finger distance to system volume level |
| `pycaw` | Python wrapper to interface with the Windows Core Audio API |
| `comtypes` | COM interface layer required by Pycaw on Windows |
| `pyautogui` | Simulating keyboard media keys (Play/Pause, Mute) |

## 5. How to Run

Execute the main script from your terminal:
```bash
python src/main.py
```

- When the OpenCV window opens, hold your hand in front of the webcam.

### Volume Adjustments
* **Pinch Fingers Together**: Decrease Volume.
* **Spread Fingers Apart**: Increase Volume.

### Media Playback
* **Open Palm (All fingers extended)**: Play / Resume media.
* **Closed Fist (All fingers folded)**: Pause media.
* **Pinch & Hold (Thumb & Index close)**: Toggle System Mute / Unmute.

*(Media gestures have a slight built-in delay (debouncing) and a 1-second cooldown to prevent accidental rapid triggering).*

* Press **q** on your keyboard (with the video window active) to quit the application.

> [!WARNING]
> This application relies on **Pycaw**, which depends on the Windows Core Audio API. Therefore, the volume control functionality is **Windows only** and will not alter audio levels on macOS or Linux.
