"""
main.py — Main Application
===========================
Webcam capture, orchestration of hand tracking and volume control,
and OpenCV visual overlay rendering.
"""

import sys
import os
import time
from collections import deque  # ADD THIS — for gesture stability buffer

import cv2
import numpy as np

# Ensure we can import from the local src directory if run from another CWD
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from hand_tracking import HandTracker
from volume_control import VolumeController
from gesture_recognition import detect_static_gesture
from media_controller import MediaController


def main():
    """Main loop for the Hand Gesture Volume Slider application."""
    print("Initialising Webcam...")
    cap = cv2.VideoCapture(0)
    
    # Set webcam resolution (optional, balances performance and UI scaling)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 840)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1140)

    print("Initialising Hand Tracker and Volume Controller...")
    tracker = HandTracker(max_hands=1, detection_confidence=0.7, tracking_confidence=0.7)
    vol_ctrl = VolumeController()
    media_ctrl = MediaController(debounce_frames=10, cooldown_time=1.0)

    # Initialise variables for smooth volume bar
    # 20 to 160 pixels are roughly the min/max finger distances
    min_dist, max_dist = 20, 160

    # ADD THIS — Gesture stability buffer
    # A gesture must appear in ALL of the last BUFFER_SIZE frames to be "confirmed".
    # Increase BUFFER_SIZE for more stability (but slightly more lag); decrease for snappiness.
    BUFFER_SIZE = 5
    gesture_buffer = deque(maxlen=BUFFER_SIZE)
    current_vol_pct = vol_ctrl.get_volume_percent()
    vol_bar_y = np.interp(current_vol_pct, [0, 100], [400, 150]) # Volume bar range: 400 (bottom) to 150 (top)

    # For FPS calculation
    p_time = 0

    print("Starting Main Loop. Press 'q' to quit.")
    while True:
        success, frame = cap.read()
        if not success:
            print("Failed to capture frame from webcam.")
            break

        # Flip the frame horizontally for selfie-view display
        frame = cv2.flip(frame, 1)

        # 1. Find hands and draw MediaPipe skeleton
        frame = tracker.find_hands(frame, draw=True)
        
        # 2. Get landmark positions
        lm_list = tracker.get_landmark_positions(frame)

        if lm_list:
            # 1. Detect discrete Static Gestures & Mode Triggers
            raw_gesture = detect_static_gesture(lm_list)
            current_time = time.time()

            # ADD THIS — Gesture stability buffer: push raw detection each frame
            gesture_buffer.append(raw_gesture)

            # MODIFY THIS — Only accept gesture if it is stable across all buffered frames.
            # This prevents single-frame noise and rapid re-triggering when holding a pose.
            if len(gesture_buffer) == BUFFER_SIZE and len(set(gesture_buffer)) == 1:
                current_gesture = raw_gesture   # Confirmed stable gesture
            else:
                current_gesture = "NONE"        # Not yet stable — treat as no gesture

            # 2. Update the Global Mode (switches to CONTROL if TWO_FINGERS_UP shown)
            media_ctrl.update_mode(current_gesture, current_time)

            # MediaPipe Landmark 4: Thumb Tip
            # MediaPipe Landmark 8: Index Finger Tip
            thumb_x, thumb_y = lm_list[4][1], lm_list[4][2]
            index_x, index_y = lm_list[8][1], lm_list[8][2]

            # Calculate distance between thumb and index finger
            distance = vol_ctrl.calc_distance((thumb_x, thumb_y), (index_x, index_y))

            # =========================================================
            # MODE: VOLUME (Default)
            # =========================================================
            if media_ctrl.mode == "VOLUME":
                # Draw interactive elements on volume slider fingers
                cv2.circle(frame, (thumb_x, thumb_y), 10, (0, 255, 0), cv2.FILLED)
                cv2.circle(frame, (index_x, index_y), 10, (0, 255, 0), cv2.FILLED)
                cv2.line(frame, (thumb_x, thumb_y), (index_x, index_y), (0, 255, 0), 3)

                # Mid-point circle (changes color based on pinch)
                cx, cy = (thumb_x + index_x) // 2, (thumb_y + index_y) // 2
                if distance < min_dist + 10:
                    cv2.circle(frame, (cx, cy), 10, (0, 0, 255), cv2.FILLED) # Red when fully pinched
                else:
                    cv2.circle(frame, (cx, cy), 10, (255, 0, 0), cv2.FILLED) # Blue otherwise

                # ONLY set volume in VOLUME mode
                vol_ctrl.set_volume(distance, min_dist=min_dist, max_dist=max_dist)

            # =========================================================
            # MODE: CONTROL (Media playback)
            # =========================================================
            elif media_ctrl.mode == "CONTROL":
                # Handle Media Actions via MediaController
                media_ctrl.handle_control_mode(current_gesture, current_time)
                
                # Draw Gesture UI Text
                cv2.putText(frame, f'Detected: {current_gesture}', (10, 110), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
                
                if media_ctrl.current_action_text:
                    cv2.putText(frame, f'[{media_ctrl.current_action_text}]', (10, 140), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            
            # Retrieve the new system volume % and map it to the UI bar Y-coordinate
            current_vol_pct = vol_ctrl.get_volume_percent()
            vol_bar_y = np.interp(current_vol_pct, [0, 100], [400, 150])

        ## 6. Draw Persistent Overlays
        # --- Mode Indicator HUD ---
        mode_str = f"MODE: {media_ctrl.mode}"
        mode_color = (0, 255, 0) if media_ctrl.mode == "VOLUME" else (0, 0, 255) # Green for Vol, Red for Control
        cv2.putText(frame, mode_str, (170, 40), cv2.FONT_HERSHEY_DUPLEX, 1.2, mode_color, 3)

        # Dynamic colour based on volume percent: High vol = Red, Low vol = Green
        # BGR format: Green is (0, 255, 0), Red is (0, 0, 255)
        blue = 0
        green = int(np.interp(current_vol_pct, [0, 100], [255, 0]))
        red = int(np.interp(current_vol_pct, [0, 100], [0, 255]))
        bar_color = (blue, green, red)

        # Background bar (Grey)
        cv2.rectangle(frame, (50, 150), (85, 400), (40, 40, 40), 3)
        # Filled volume bar
        cv2.rectangle(frame, (50, int(vol_bar_y)), (85, 400), bar_color, cv2.FILLED)
        
        # Volume percentage text
        cv2.putText(frame, f'{current_vol_pct}%', (40, 140), cv2.FONT_HERSHEY_COMPLEX, 1, bar_color, 2)

        ## 7. Calculate and display FPS
        c_time = time.time()
        fps = 1 / (c_time - p_time) if p_time else 0
        p_time = c_time
        cv2.putText(frame, f'FPS: {int(fps)}', (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        ## 8. Display the final annotated frame
        cv2.imshow("Hand Gesture Volume Control", frame)

        # Listen for keyboard interrupt (exit on 'q')
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("Exiting application...")
            break

    # Cleanup resources
    tracker.close()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
