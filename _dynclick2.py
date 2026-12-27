"""Click the disc suitcase button and screenshot the containers panel. Sends no MUD command."""
import ctypes
import time
from ctypes import wintypes

from PIL import ImageGrab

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
hwnd = hwnd_found[0]
rect = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))

current = kernel32.GetCurrentThreadId()
other = user32.GetWindowThreadProcessId(hwnd, None)
user32.AttachThreadInput(current, other, True)
user32.ShowWindow(hwnd, 9)
user32.SetForegroundWindow(hwnd)
user32.AttachThreadInput(current, other, False)
time.sleep(0.4)

x, y = 1140, 70
print("CLICK", x, y)
user32.SetCursorPos(x, y)
time.sleep(0.2)
user32.mouse_event(0x0002, 0, 0, 0, 0)
time.sleep(0.05)
user32.mouse_event(0x0004, 0, 0, 0, 0)
time.sleep(1.8)

shot = ImageGrab.grab(bbox=(rect.left, rect.top, rect.right, rect.bottom))
shot.save(r"C:\mud\_disc-pack.png")
print("WROTE", shot.size)
