"""Click the disc containers button and screenshot the open panel. Sends no MUD command."""
import ctypes
import time
from ctypes import wintypes
from pathlib import Path

from PIL import Image, ImageGrab

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

hwnd_found = []


@ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
def callback(hwnd, _lparam):
    if not user32.IsWindowVisible(hwnd):
        return True
    length = user32.GetWindowTextLengthW(hwnd)
    if length <= 0:
        return True
    buf = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buf, length + 1)
    if buf.value == "disc":
        hwnd_found.append(hwnd)
    return True


user32.EnumWindows(callback, 0)
if not hwnd_found:
    raise SystemExit("disc window missing")
hwnd = hwnd_found[0]
rect = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))
print("RECT", rect.left, rect.top, rect.right, rect.bottom)

img = Image.open(r"C:\mud\_disc_frozen.png")
# Find the suitcase by scanning the right side of the spectator pane for the
# second hover button under the shirt icon.
pixels = img.load()
hits = []
for y in range(20, 220):
    for x in range(1080, 1220):
        r, g, b = pixels[x, y][:3]
        if r > 180 and 140 < g < 210 and b < 120:
            hits.append((x, y))
print("GOLD", len(hits), hits[:8], hits[-4:] if hits else None)

# Icon column is the cluster of gold-bordered buttons.
if not hits:
    raise SystemExit("no icon gold")
xs = [p[0] for p in hits]
ys = [p[1] for p in hits]
print("GOLD_BOX", min(xs), min(ys), max(xs), max(ys))

# Shirt is the top hover button; suitcase is the next one down.
shirt_ys = [y for x, y in hits if y < 80]
print("SHIRT_Y", min(shirt_ys) if shirt_ys else None, max(shirt_ys) if shirt_ys else None)

foreground = user32.GetForegroundWindow()
current = kernel32.GetCurrentThreadId()
other = user32.GetWindowThreadProcessId(hwnd, None)
user32.AttachThreadInput(current, other, True)
user32.ShowWindow(hwnd, 9)
user32.SetForegroundWindow(hwnd)
user32.AttachThreadInput(current, other, False)
time.sleep(0.3)

# Click the suitcase: same x as the icon column, one button below the shirt.
icon_x = rect.left + (min(xs) + max(xs)) // 2
# Buttons are about 36px apart in the 1920 screenshot.
shirt_bottom = max(shirt_ys) if shirt_ys else 70
suit_y = rect.top + shirt_bottom + 28
print("CLICK", icon_x, suit_y)
user32.SetCursorPos(icon_x, suit_y)
user32.mouse_event(0x0002, 0, 0, 0, 0)
user32.mouse_event(0x0004, 0, 0, 0, 0)
time.sleep(1.2)

shot = ImageGrab.grab(bbox=(rect.left, rect.top, rect.right, rect.bottom))
shot.save(r"C:\mud\_disc-pack.png")
print("WROTE", shot.size)
