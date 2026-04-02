"""
Volume Controller for Windows using modern pycaw API.
pycaw >= 20221227 exposes EndpointVolume directly on AudioDevice.
"""
import numpy as np
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL


class VolumeController:
    def __init__(self):
        device = AudioUtilities.GetSpeakers()

        # Modern pycaw: AudioDevice has .EndpointVolume property
        if hasattr(device, 'EndpointVolume') and device.EndpointVolume is not None:
            self.vol = device.EndpointVolume
        else:
            # Older pycaw fallback: device._dev.Activate(...)
            interface = device._dev.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            self.vol = cast(interface, POINTER(IAudioEndpointVolume))

        vol_range = self.vol.GetVolumeRange()
        self.min_db = float(vol_range[0])
        self.max_db = float(vol_range[1])

    def set_volume(self, percent: int):
        """Set volume 0–100."""
        percent = max(0, min(100, int(percent)))
        db = float(np.interp(percent, [0, 100], [self.min_db, self.max_db]))
        self.vol.SetMasterVolumeLevel(db, None)

    def get_volume(self) -> int:
        """Return current volume 0–100."""
        return int(self.vol.GetMasterVolumeLevelScalar() * 100)

    def toggle_mute(self) -> bool:
        """Toggle mute. Returns new mute state (True = muted)."""
        muted = self.vol.GetMute()
        self.vol.SetMute(not muted, None)
        return not muted
