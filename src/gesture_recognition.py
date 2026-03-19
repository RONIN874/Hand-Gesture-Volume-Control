"""
gesture_recognition.py — Gesture Math Module
=============================================
Pure functional module to classify the current hand pose based on landmark coordinates.
"""

import math

def get_distance(p1, p2):
    """
    Calculate Euclidean distance between two (x, y) points.
    
    Args:
        p1 (tuple[int, int]): First point.
        p2 (tuple[int, int]): Second point.
        
    Returns:
        float: Distance in pixels.
    """
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

def is_two_fingers_up(fingers_open):
    """
    Check if exactly the index and middle fingers are extended.
    
    Args:
        fingers_open (list[bool]): List of 4 booleans [index, middle, ring, pinky]
                                   True if extended, False if folded.
    Returns:
        bool: True if exactly index and middle are up, others folded.
    """
    if len(fingers_open) != 4:
        return False
    return fingers_open[0] and fingers_open[1] and not fingers_open[2] and not fingers_open[3]

def detect_static_gesture(lm_list):
    """
    Classify the hand into discrete static gestures for control mode logic.
    Also acts as the trigger detector for TWO_FINGERS_UP.
    
    Args:
        lm_list (list): List of tuples (id, x, y) representing hand landmarks.
        
    Returns:
        str: Detected gesture ("OPEN_PALM", "CLOSED_FIST", "PINCH", "TWO_FINGERS_UP", or "NONE").
    """
    if not lm_list or len(lm_list) < 21:
        return "NONE"

    # Define landmark indices
    # A finger is "open" if its tip y-coordinate is *less* than its pip (lower joint) y-coordinate
    fingers = {
        "index": {"tip": 8, "pip": 6},
        "middle": {"tip": 12, "pip": 10},
        "ring": {"tip": 16, "pip": 14},
        "pinky": {"tip": 20, "pip": 18}
    }

    # Check state of the 4 fingers (excluding thumb for fold logic)
    fingers_open = []
    for finger, joints in fingers.items():
        tip_y = lm_list[joints["tip"]][2]
        pip_y = lm_list[joints["pip"]][2]
        # In OpenCV, y decreases as you go UP the screen
        fingers_open.append(tip_y < pip_y)

    # Check for Mode Trigger: Two Fingers Up (Peace/V sign)
    if is_two_fingers_up(fingers_open):
        return "TWO_FINGERS_UP"

    # Calculate pinch distance (Thumb tip 4 vs Index tip 8)
    thumb_tip = (lm_list[4][1], lm_list[4][2])
    index_tip = (lm_list[8][1], lm_list[8][2])
    pinch_distance = get_distance(thumb_tip, index_tip)

    # 1. CLOSED_FIST check: All 4 fingers are folded
    if not any(fingers_open):
        return "CLOSED_FIST"

    # 2. OPEN_PALM check: All 4 fingers are extended
    if all(fingers_open):
        return "OPEN_PALM"

    # 3. PINCH check: Mute PINCH defined as a very tight hold (<25px)
    if pinch_distance < 25:
        return "PINCH"

    return "NONE"
