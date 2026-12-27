from PIL import Image
import urllib.request
import urllib.parse

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
px = im.load()

def dark(x, y):
    r, g, b = px[x, y]
    return r < 40 and g < 40 and b < 40

# Find circle-like rings in the Willows corridor
hits = []
for y in range(500, 640):
    for x in range(800, 900):
        # 10x10 circle outline: top row has dark pixels around center
        if not dark(x, y):
            continue
        # candidate center roughly 5 below a top-edge dark pixel is noisy; instead
        # look for the known ring: center is white-ish and 4px left/right are dark
        pass

# Print a coarse occupancy of dark ring centers by testing the known glyph.
# Circle center: pixel at (cx,cy) is light, and (cx-4,cy), (cx+4,cy), (cx,cy-4), (cx,cy+4) are dark.
found = []
for cy in range(500, 640):
    for cx in range(800, 910):
        if dark(cx, cy):
            continue
        if dark(cx - 4, cy) and dark(cx + 4, cy) and dark(cx, cy - 4) and dark(cx, cy + 4):
            # require the four diagonals also dark-ish for a ring
            if dark(cx - 3, cy - 3) and dark(cx + 3, cy - 3) and dark(cx - 3, cy + 3) and dark(cx + 3, cy + 3):
                found.append((cx, cy))

# cluster
clusters = []
for cx, cy in found:
    if any(abs(cx - a) <= 2 and abs(cy - b) <= 2 for a, b in clusters):
        continue
    clusters.append((cx, cy))
print("glyph centers", len(clusters))
for c in clusters:
    print(c)

# Daftjunk search
def search(text):
    data = urllib.parse.urlencode({"text": text, "colour": "black", "map": "Ankh-Morpork"}).encode()
    req = urllib.request.Request("https://dw.daftjunk.com/search.php", data=data, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode("utf-8", "replace")
    print("SEARCH", text, "len", len(body))
    # print lines with coordinates
    for line in body.splitlines():
        if any(ch.isdigit() for ch in line) and ("(" in line or "x" in line.lower() or "pixel" in line.lower() or "," in line):
            if len(line) < 200:
                print(line)

for q in ("Willows", "Pleaders", "Holofernes", "Maudlin"):
    try:
        search(q)
    except Exception as exc:
        print("SEARCH FAIL", q, exc)
