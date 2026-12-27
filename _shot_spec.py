"""Capture the disc or spectator window for the step-bar cancel button."""
import ctypes
from ctypes import wintypes
from pathlib import Path

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

EnumWindows = user32.EnumWindows
GetWindowText = user32.GetWindowTextW
GetWindowTextLength = user32.GetWindowTextLengthW
IsWindowVisible = user32.IsWindowVisible
GetWindowRect = user32.GetWindowRect

found = []

@ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
def callback(hwnd, _lparam):
    if not IsWindowVisible(hwnd):
        return True
    length = GetWindowTextLength(hwnd)
    if length <= 0:
        return True
    buf = ctypes.create_unicode_buffer(length + 1)
    GetWindowText(hwnd, buf, length + 1)
    title = buf.value
    low = title.lower()
    if "barleyfold" in low or "spectator" in low or "disc" in low:
        rect = wintypes.RECT()
        GetWindowRect(hwnd, ctypes.byref(rect))
        found.append((title, rect.left, rect.top, rect.right, rect.bottom))
    return True

EnumWindows(callback, 0)
print("windows", found)
if not found:
    raise SystemExit("no window")

# Prefer the largest matching window.
title, left, top, right, bottom = max(found, key=lambda row: (row[3] - row[1]) * (row[4] - row[2]))
print("using", title, left, top, right, bottom)
width = right - left
height = bottom - top
if width < 50 or height < 50:
    raise SystemExit("window too small")

try:
    from PIL import ImageGrab
except ImportError:
    raise SystemExit("PIL missing")

image = ImageGrab.grab(bbox=(left, top, right, bottom))
out = Path(r"C:\mud\_stepcancel.png")
image.save(out)
print("saved", out, image.size)
