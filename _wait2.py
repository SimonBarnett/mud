import time
import cmd1
end = time.time() + 35
while time.time() < end:
    t = cmd1.tail()
    if "You kill" in t[-2500:]:
        print(t[-700:])
        raise SystemExit(0)
    time.sleep(3)
print(cmd1.tail()[-450:])
