"""Default decorative motion preference (ported from nur_game ui/motion)."""

import sys


def ambient_motion_default():
    if sys.platform != "win32":
        return True
    from ctypes import WinDLL, byref, wintypes

    allowed = wintypes.BOOL()
    read_setting = WinDLL("user32").SystemParametersInfoW
    return bool(read_setting(0x1042, 0, byref(allowed), 0) and allowed.value)