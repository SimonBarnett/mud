"""Open the disc purse panel and screenshot it. Sends no MUD command."""
import ctypes
import time
from ctypes import wintypes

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


def click(x: int, y: int) -> None:
    user32.SetCursorPos(x, y)
    time.sleep(0.15)
    user32.mouse_event(0x0002, 0, 0, 0, 0)
    time.sleep(0.05)
    user32.mouse_event(0x0004, 0, 0, 0, 0)


user32.EnumWindows(callback, 0)
hwnd = hwnd_found[0]
rect = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))
current = kernel32.GetCurrentThreadId()
other = user32.GetWindowThreadProcessId(hwnd, None)
user32.AttachThreadInput(current, other, True)
user32.ShowWindow(hwnd, 9)
user32.SetForegroundWindow(hwnd)
user32.AttachThreadInput(current, other, False)
time.sleep(0.3)

click(1140, 70)
time.sleep(1.2)
shot = ImageGrab.grab(bbox=(rect.left, rect.top, rect.right, rect.bottom))
shot.save(r"C:\mud\_disc-purse-open.png")

# Purse is the first containers link. Find gold/green text near the top of the open panel.
pix = shot.load()
hits = []
for y in range(40, 140):
    for x in range(400, 700):
        r, g, b = pix[x, y][:3]
        if r > 160 and 120 < g < 210 and b < 120:
            hits.append((x, y))
if hits:
    xs = [p[0] for p in hits]
    ys = [p[1] for p in hits]
    # Leftmost gold cluster is Purse.
    left = [p for p in hits if p[0] < min(xs) + 70]
    px = (min(p[0] for p in left) + max(p[0] for p in left)) // 2
    py = (min(p[1] for p in left) + max(p[1] for p in left)) // 2
    print("PURSE", px, py, "GOLD", min(xs), min(ys), max(xs), max(ys))
    click(px, py)
    time.sleep(1.0)
else:
    print("NO GOLD")

shot = ImageGrab.grab(bbox=(rect.left, rect.top, rect.right, rect.bottom))
shot.save(r"C:\mud\_disc-purse.png")
print("WROTE")
