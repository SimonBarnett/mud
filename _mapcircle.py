from PIL import Image
from collections import Counter

im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
w, h = im.size
pix = im.load()

def is_white(p):
    return p[0] > 250 and p[1] > 250 and p[2] > 250

def is_black(p):
    return p[0] < 20 and p[1] < 20 and p[2] < 20

# Search for hollow rings: a white interior pixel whose 8-neighborhood is mixed,
# then measure the bounding box of the surrounding black component limited to 16px.
# Simpler: for each white pixel, expand until black ring.

# Find candidate centers: white pixels with black pixels both left and right within 6px,
# and black above and below within 6px, and the span is small.

cands = []
for y in range(8, h - 8):
    for x in range(8, w - 8):
        if not is_white(pix[x, y]):
            continue
        # left black
        left = None
        for d in range(1, 7):
            if is_black(pix[x - d, y]):
                left = d
                break
            if not is_white(pix[x - d, y]):
                break
        right = None
        for d in range(1, 7):
            if is_black(pix[x + d, y]):
                right = d
                break
            if not is_white(pix[x + d, y]):
                break
        up = None
        for d in range(1, 7):
            if is_black(pix[x, y - d]):
                up = d
                break
            if not is_white(pix[x, y - d]):
                break
        down = None
        for d in range(1, 7):
            if is_black(pix[x, y + d]):
                down = d
                break
            if not is_white(pix[x, y + d]):
                break
        if None in (left, right, up, down):
            continue
        if left + right < 4 or left + right > 9:
            continue
        if up + down < 4 or up + down > 9:
            continue
        if abs((left + right) - (up + down)) > 2:
            continue
        cx = x - left + (left + right) // 2
        cy = y - up + (up + down) // 2
        cands.append((cx, cy, left + right, up + down))

# unique centers
uniq = {}
for cx, cy, ww, hh in cands:
    uniq[(cx, cy)] = (ww, hh)
print("candidates", len(cands), "unique", len(uniq))
sizes = Counter(uniq.values())
print("sizes", sizes.most_common(10))

# dump one
if uniq:
    (cx, cy), (ww, hh) = next(iter(uniq.items()))
    print("example", cx, cy, ww, hh)
    for y in range(cy - 6, cy + 7):
        row = []
        for x in range(cx - 6, cx + 7):
            p = pix[x, y]
            row.append("." if is_white(p) else ("#" if is_black(p) else "C"))
        print(f"{y:4d} {''.join(row)}")

# save overlay of first  - mark centers
out = im.copy()
op = out.load()
for cx, cy in list(uniq)[:]:
    if 0 <= cx < w and 0 <= cy < h:
        op[cx, cy] = (255, 0, 255)
out.crop((600, 760, 760, 900)).resize((480, 420), Image.NEAREST).save(r"C:\mud\daftjunk\detect-filigree.png")
print("saved overlay crop")
