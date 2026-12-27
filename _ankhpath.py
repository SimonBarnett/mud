import re
from pathlib import Path
from PIL import Image, ImageDraw

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", text).replace("39;49m", "")
# extract room blurbs for the recent walk
cmds = ["southeast", "east", "southeast", "south", "south", "south", "southeast", "south", "southeast", "south", "north", "west", "west", "south"]
# just print each recent movement room title line
lines = plain.splitlines()
count = 0
for i, line in enumerate(lines):
    if line.startswith(">> '") and any(line.startswith(f">> '{d}'") for d in ("south", "southeast", "east", "north", "west", "southwest")):
        # find obvious exit within next 25 lines
        chunk = lines[i:i+22]
        if any("obvious exit" in c.lower() for c in chunk):
            body = " ".join(c.strip() for c in chunk if c.strip() and not c.strip().startswith(">>") and "puffy" not in c.lower() and "secundus" not in c.lower() and not c.strip().startswith("It is"))
            if "Willows" in body or "Holofernes" in body or "Alchemist" in body or "Memorial" in body or "Pleaders" in body or "tables" in body.lower() or "Peaders" in body:
                print(line)
                print(body[:280])
                print("---")
                count += 1
print("rooms", count)

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
# crop Pleaders curve through Alchemists start
box = (800, 500, 980, 760)
crop = im.crop(box).resize(((box[2]-box[0])*3, (box[3]-box[1])*3), Image.NEAREST)
draw = ImageDraw.Draw(crop)
centers = [
(816,508),(830,522),(844,522),(858,536),(858,550),(858,564),(858,578),
(872,592),(872,606),(858,620),(858,634),(858,648),(858,662),(858,676),
(858,690),(858,704),(844,620),(872,620),(886,620),(900,620),(914,620),
]
for x,y in centers:
    px=(x-box[0])*3; py=(y-box[1])*3
    draw.ellipse((px-5,py-5,px+5,py+5), outline=(255,0,0), width=2)
    draw.text((px+6, py-8), f"{x},{y}", fill=(200,0,0))
crop.save(r"C:\mud\_ankh-path-check.png")
print("saved crop")
