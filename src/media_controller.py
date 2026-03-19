"""
media_controller.py — State & Execution Module
===============================================
Handles gesture debouncing, execution cooldowns, state tracking, 
and simulates media keys via pyautogui.
"""

import pyautogui

class MediaController:
    """Manages system modes, media playback, and mute states with debouncing."""

    def __init__(self, debounce_frames=10, cooldown_time=1.0):
        """
        Initialise MediaController.
        
        Args:
            debounce_frames (int): Number of consecutive frames a gesture must be held.
            cooldown_time (float): Seconds to wait before another action can trigger.
        """
        self.debounce_frames = debounce_frames
        self.cooldown_time = cooldown_time
        
        # Mode tracking
        self.mode = "VOLUME"
        self.mode_enter_time = 0.0
        self.last_mode_switch_time = 0.0
        
        # State tracking
        self.is_muted = False
        self.last_gesture = "NONE"
        self.gesture_frame_count = 0
        self.last_action_time = 0.0
        
        # Visual feedback state
        self.current_action_text = ""
        
        # Configure pyautogui (fail-safe and pause)
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0.0

    def update_mode(self, current_gesture, current_time):
        """
        Switches between VOLUME and CONTROL modes based on the trigger gesture.
        Auto-reverts to VOLUME mode after 2 seconds in CONTROL mode.
        """
        # 1. Check for manual transition into CONTROL mode
        if current_gesture == "TWO_FINGERS_UP" and self.mode == "VOLUME":
            # 1-second cooldown on mode switching to avoid rapid fluttering
            if (current_time - self.last_mode_switch_time) > 1.0:
                self.mode = "CONTROL"
                self.mode_enter_time = current_time
                self.last_mode_switch_time = current_time
                self.current_action_text = "ENTERED CONTROL MODE"
                
                # Reset gesture trackers when entering new mode
                self.gesture_frame_count = 0
                self.last_gesture = "NONE"

        # 2. Check for automatic revert back to VOLUME mode
        if self.mode == "CONTROL":
            if (current_time - self.mode_enter_time) > 2.0:
                self.mode = "VOLUME"
                self.last_mode_switch_time = current_time
                self.current_action_text = "" # Clear overlays when reverting

    def handle_control_mode(self, current_gesture, current_time):
        """
        Process gestures specifically for media actions ONLY if in CONTROL mode.
        Applies debouncing and cooldown logic before triggering pyautogui.
        """
        # Only process static gestures if we are currently in CONTROL mode
        if self.mode != "CONTROL":
            return False

        # 1. Action Cooldown Check
        if current_time - self.last_action_time < self.cooldown_time:
            self.gesture_frame_count = 0 # Reset counter during cooldown
            return False

        # 2. Debouncing Logic
        # Ignore TWO_FINGERS_UP here since it's only a mode trigger
        if current_gesture in ["NONE", "TWO_FINGERS_UP"]:
            self.gesture_frame_count = 0
            self.last_gesture = current_gesture
            return False

        if current_gesture == self.last_gesture:
            self.gesture_frame_count += 1
        else:
            self.last_gesture = current_gesture
            self.gesture_frame_count = 1

        # 3. Trigger Action if threshold met
        if self.gesture_frame_count >= self.debounce_frames:
            self._trigger_action(current_gesture)
            self.last_action_time = current_time
            self.gesture_frame_count = 0 # Reset after triggering
            # Optionally extend the control mode duration when an action is successfully triggered
            self.mode_enter_time = current_time
            return True
            
        return False

    def _trigger_action(self, gesture):
        """Execute the appropriate pyautogui action based on the gesture."""
        if gesture == "OPEN_PALM":
            print("[MediaController] Action: PLAY/RESUME")
            pyautogui.press('playpause')
            self.current_action_text = "PLAY / PAUSE"
            
        elif gesture == "CLOSED_FIST":
            print("[MediaController] Action: PAUSE")
            pyautogui.press('playpause')
            self.current_action_text = "PLAY / PAUSE"
            
        elif gesture == "PINCH":
            # Toggle mute state
            self.is_muted = not self.is_muted
            state_str = "MUTED" if self.is_muted else "UNMUTED"
            print(f"[MediaController] Action: {state_str}")
            pyautogui.press('volumemute')
            self.current_action_text = state_str
