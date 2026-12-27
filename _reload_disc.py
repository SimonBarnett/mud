"""Reload the disc spectator view so the new page loads. Sends no MUD command."""
import ctypes
import time
from ctypes import wintypes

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
print("hwnd", int(hwnd))

foreground = user32.GetForegroundWindow()
current = kernel32.GetCurrentThreadId()
other = user32.GetWindowThreadProcessId(hwnd, None)
user32.AttachThreadInput(current, other, True)
user32.ShowWindow(hwnd, 9)
user32.SetForegroundWindow(hwnd)
user32.AttachThreadInput(current, other, False)
time.sleep(0.3)

# Click the spectator pane, left of the agent panel, so F5 reloads that view.
rect = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))
x = rect.left + 400
y = rect.top + 200
user32.SetCursorPos(x, y)
user32.mouse_event(0x0002, 0, 0, 0, 0)
user32.mouse_event(0x0004, 0, 0, 0, 0)
time.sleep(0.2)

VK_F5 = 0x74
user32.keybd_event(VK_F5, 0, 0, 0)
user32.keybd_event(VK_F5, 0, 2, 0)
time.sleep(1.5)
print("reloaded", foreground)
