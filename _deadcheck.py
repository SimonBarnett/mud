import importlib.util
spec = importlib.util.spec_from_file_location("mon", r"C:\mud\_morporkmon.py")
# Importing runs nothing until main, but argv is required.
import sys
sys.argv = ["_morporkmon.py", "0"]
mon = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mon)
print("dead", mon.dead())
print("session_down", mon.session_down())
