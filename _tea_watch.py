"""Sip the yellow bottle once when hit points fall below half. No movement."""
import time
import hunt_loop as h

def main() -> None:
    h.status("tea watch")
    while True:
        h.maybe_sip(h.console())
        time.sleep(1)


if __name__ == "__main__":
    main()
