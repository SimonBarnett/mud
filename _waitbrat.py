import time
import cmd1
end = time.time() + 40
last = ""
while time.time() < end:
    t = cmd1.tail()
    tail = t[-700:]
    if tail != last:
        last = tail
    if "You kill" in t[-1500:] or "leaves" in t[-400:].lower() and "brat" in t[-400:].lower():
        print(t[-600:])
        raise SystemExit(0)
    time.sleep(2)
print(cmd1.tail()[-500:])
