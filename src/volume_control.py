"""
volume_control.py — Volume Control Module
==========================================
Handles distance calculation between fingers and system volume
control on Windows using Pycaw.
"""

import math
from ctypes import cast, POINTER

import numpy as np
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume


class VolumeController:
    """Controls the Windows system master volume based on finger distance."""

    def __init__(self):
        """Initialise Pycaw interface and read the volume range."""
        # Ensure COM library is initialized for this thread
        import comtypes
        comtypes.CoInitialize()
        
        # Get default audio endpoints
        enumerator = AudioUtilities.GetDeviceEnumerator()
        # eRender = 0, eConsole = 1 (default playback device)
        device = enumerator.GetDefaultAudioEndpoint(0, 1)
        interface = device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        self.volume = cast(interface, POINTER(IAudioEndpointVolume))

        # Get the allowable volume range in dB (min_vol, max_vol, step)
        vol_range = self.volume.GetVolumeRange()
        self.min_vol = vol_range[0]
        self.max_vol = vol_range[1]

    @staticmethod
    def calc_distance(p1, p2):
        """
        Calculate Euclidean distance between two (x, y) points.

        Args:
            p1 (tuple[int, int]): First point (e.g., thumb tip).
            p2 (tuple[int, int]): Second point (e.g., index tip).

        Returns:
            float: The distance in pixels.
        """
        return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

    def set_volume(self, distance, min_dist=20, max_dist=160):
        """
        Map distance to system volume level and apply it.

        Args:
            distance (float): Calculated Euclidean distance in pixels.
            min_dist (float): Distance threshold where volume should be minimum (0%).
            max_dist (float): Distance threshold where volume should be maximum (100%).
        """
        # Map pixel distance to the dB volume range
        # For example, 30 px -> -65 dB (min), 170 px -> 0 dB (max)
        mapped_vol = np.interp(distance, [min_dist, max_dist], [self.min_vol, self.max_vol])

        # Apply the mapped volume level
        self.volume.SetMasterVolumeLevel(mapped_vol, None)

    def get_volume_percent(self):
        """
        Get the current system volume as an integer percentage.

        Returns:
            int: Current volume from 0 to 100.
        """
        # GetMasterVolumeLevelScalar returns 0.0 to 1.0
        scalar_vol = self.volume.GetMasterVolumeLevelScalar()
        return int(scalar_vol * 100)
