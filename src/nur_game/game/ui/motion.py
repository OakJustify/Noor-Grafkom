"""Default decorative motion to the Windows animation preference."""

import sys


def ambient_motion_default():
    if sys.platform != "win32":
        return True
    from ctypes import WinDLL, byref, wintypes

    allowed = wintypes.BOOL()
    read_setting = WinDLL("user32").SystemParametersInfoW
    # SPI_GETCLIENTAREAANIMATION: read the system preference without changing it.
    return bool(read_setting(0x1042, 0, byref(allowed), 0) and allowed.value)
