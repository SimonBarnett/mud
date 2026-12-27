import os
from PIL import Image, ImageDraw
import daftjunk_rooms as dr

dr.ensure_files()
os.makedirs(os.path.join(dr.MAP_DIR, "check"), exist_ok=True)
for name in dr.MAPS:
    rooms = dr.rooms_for(name)
    kinds = {}
    named = 0
    for r in rooms:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
        if r["name"]:
            named += 1
    shops = dr.parse_shops(name)
    print(f"{name}: rooms {len(rooms)} {kinds} named {named} shop_links {len(shops)}")
    im = Image.open(dr.map_path(name)).convert("RGB")
    draw = ImageDraw.Draw(im)
    for r in rooms:
        col = (255, 0, 255) if r["kind"] == "circle" else (0, 0, 255)
        if r["kind"] == "shop":
            col = (255, 128, 0)
        draw.point((r["x"], r["y"]), fill=col)
    # crops
    w, h = im.size
    im.crop((0, 0, min(w, 420), min(h, 320))).save(os.path.join(dr.MAP_DIR, "check", name + "-tl.png"))
    im.crop((max(0, w // 2 - 160), max(0, h // 2 - 120), min(w, w // 2 + 160), min(h, h // 2 + 120))).save(
        os.path.join(dr.MAP_DIR, "check", name + "-mid.png")
    )
