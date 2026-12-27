from PIL import Image, ImageDraw

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((180, 430, 270, 530)).resize((450, 500), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for x, y in (
    (200, 452), (214, 452), (228, 452), (242, 452),
    (228, 466), (214, 480), (228, 480), (242, 480),
    (201, 495), (229, 495), (201, 509), (215, 509), (229, 509),
):
    px = (x - 180) * 5
    py = (y - 430) * 5
    draw.ellipse((px - 5, py - 5, px + 5, py + 5), outline=(255, 0, 0))
    draw.text((px + 5, py - 10), f"{x},{y}", fill=(160, 0, 0))
crop.save(r"C:\mud\_am-soake-annot2.png")
print("wrote")
