from PIL import Image

def crop(src, x, y, dest, half=70):
    im = Image.open(src).convert("RGB")
    left = max(0, x - half)
    top = max(0, y - half)
    im.crop((left, top, min(im.size[0], x + half), min(im.size[1], y + half))).save(dest)
    print(dest)

crop(r"C:\mud\daftjunk\AM_Warriors.png", 135, 105, r"C:\mud\daftjunk\quow\hq-quow.png")
crop(r"C:\mud\daftjunk\AM_Warriors.png", 187, 109, r"C:\mud\daftjunk\quow\hq-old.png")
crop(r"C:\mud\daftjunk\Ankh-Morpork.png", 914, 858, r"C:\mud\daftjunk\quow\gate-quow.png")
crop(r"C:\mud\daftjunk\Ankh-Morpork.png", 942, 858, r"C:\mud\daftjunk\quow\gate-old.png")
crop(r"C:\mud\daftjunk\Ankh-Morpork.png", 953, 878, r"C:\mud\daftjunk\quow\bank-quow.png")
