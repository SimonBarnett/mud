from PIL import Image, ImageDraw

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((180, 450, 280, 540)).resize((500, 450), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for x, y, label in (
    (214, 480, "214,480"),
    (228, 480, "228,480"),
    (242, 480, "242,480"),
    (201, 495, "201,495"),
    (229, 495, "229,495"),
    (201, 509, "201,509"),
    (215, 509, "215,509"),
    (229, 509, "229,509"),
    (215, 523, "215,523"),
    (256, 479, "256,479"),
    (256, 507, "256,507"),
):
    px = (x - 180) * 5
    py = (y - 450) * 5
    draw.ellipse((px - 6, py - 6, px + 6, py + 6), outline=(255, 0, 0))
    draw.text((px + 6, py - 8), label, fill=(180, 0, 0))
crop.save(r"C:\mud\_am-soake-annot.png")
print("wrote")
