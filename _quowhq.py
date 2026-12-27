import sqlite3
from PIL import Image, ImageDraw

db = sqlite3.connect(r"C:\mud\daftjunk\quow\mudlet\assets\_quowmap_database.db")
cur = db.cursor()
cur.execute(
    """
    SELECT map_id, xpos, ypos, room_short, room_type
    FROM rooms
    WHERE room_short LIKE '%headquarters%'
       OR room_short LIKE '%Hatchett%'
       OR room_short LIKE '%entrance to the%'
       OR room_short LIKE '%Palace Guard%'
    ORDER BY map_id, ypos, xpos
    """
)
for row in cur.fetchall():
    print(row)

cur.execute(
    """
    SELECT map_id, xpos, ypos, room_short
    FROM rooms
    WHERE map_id = 1 AND xpos BETWEEN 890 AND 960 AND ypos BETWEEN 840 AND 880
    ORDER BY ypos, xpos
    """
)
print("GATE AREA")
for row in cur.fetchall():
    print(" ", row)

cur.execute(
    """
    SELECT xpos, ypos, room_short
    FROM rooms
    WHERE map_id = 13
    ORDER BY ypos, xpos
    """
)
print("WARRIORS")
for row in cur.fetchall():
    print(" ", row)


def mark(src, points, dest):
    im = Image.open(src).convert("RGB")
    draw = ImageDraw.Draw(im)
    for x, y, label in points:
        draw.ellipse((x - 6, y - 6, x + 6, y + 6), outline=(255, 0, 0), width=2)
        draw.text((x + 8, y - 8), label, fill=(180, 0, 0))
    im.save(dest)
    print("wrote", dest, im.size)

mark(
    r"C:\mud\daftjunk\AM_Warriors.png",
    [(187, 109, "old"), (135, 105, "quow")],
    r"C:\mud\daftjunk\quow\warriors-check.png",
)
mark(
    r"C:\mud\daftjunk\Ankh-Morpork.png",
    [(942, 858, "old"), (914, 858, "quow")],
    r"C:\mud\daftjunk\quow\gate-check.png",
)
