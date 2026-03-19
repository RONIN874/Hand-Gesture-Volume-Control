#  Hand Gesture Volume Control

Control your system volume using hand gestures in real-time using your webcam.
This project uses **Computer Vision** to detect hand movements and adjust volume without touching your device.

---

##  Features

*  Real-time hand tracking
*  Control system volume using gestures
*  Works with webcam
*  Smooth and responsive interaction

---

##  Tech Stack

* Python
* OpenCV
* MediaPipe
* Pycaw (for volume control)

---

##  Project Structure

```
Hand-Gesture-Volume-Control/
│── src/
│   ├── gesture_recognition.py
│   ├── hand_tracking.py
│   ├── media_controller.py
│   ├── volume_control.py
│── main.py
│── requirements.txt
│── README.md
```

---

##  Installation

1. Clone the repository:

```
git clone https://github.com/RONIN874/Hand-Gesture-Volume-Control.git
```

2. Navigate to the project folder:

```
cd Hand-Gesture-Volume-Control
```

3. Install dependencies:

```
pip install -r requirements.txt
```

---

##  Usage

Run the main file:

```
python main.py
```

---

##  How It Works

* The webcam captures your hand
* MediaPipe detects hand landmarks
* Distance between fingers is calculated
* Volume is adjusted based on gesture

---

##  Future Improvements

* Add GUI
* Improve gesture accuracy
* Add more gesture controls

---

##  Author

**Divyanshu**
GitHub: https://github.com/RONIN874
