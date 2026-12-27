"""Pick a room on the open full map and screenshot the Go button."""
import ctypes
import time
from PIL import ImageGrab

user32 = ctypes.windll.user32

def click(x, y):
    user32.SetCursorPos(x, y)
    time.sleep(0.05)
    user32.mouse_event(0x0002, 0, 0, 0, 0)
    user32.mouse_event(0x0004, 0, 0, 0, 0)

click(500, 525)
time.sleep(1.6)
image = ImageGrab.grab(bbox=(0, 0, 1920, 1080))
image.save(r"C:\mud\_stepcancel.png")
crop = image.crop((0, 990, 780, 1075))
crop = crop.resize((crop.width * 2, crop.height * 2))
crop.save(r"C:\mud\_go-crop.png")
print("saved")
