"""Create the forex nickname for money that is not Ankh-Morpork coin."""
import hunt_loop as h

names = [
    "agatean empire ten-rhinu",
    "agatean empire rhinus",
    "agatean empire rhinu",
    "agatean empire half-rhinus",
    "agatean empire half-rhinu",
    "agatean empire quarter-rhinus",
    "agatean empire quarter-rhinu",
    "agatean empire saveloy-rhinus",
    "agatean empire saveloy-rhinu",
    "ephebian derechmi",
    "ephebian derechmus",
    "ephebian hemioboli",
    "ephebian hemiobolus",
    "ephebian oboli",
    "ephebian obolus",
    "djelian talents",
    "djelian talent",
    "djelian tooni",
    "djelian toon",
]
reply = h.plain(h.send("nickname " + "&".join(names) + " as forex", timeout=20))
print(" ".join(reply.split())[-240:])
shown = h.nickname_text("forex")
print("FOREX", shown)
if "saveloy-rhinu" not in shown.lower() or "derech" not in shown.lower():
    raise SystemExit("forex nickname incomplete")
