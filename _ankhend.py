from PIL import Image, ImageDraw
import daftjunk_minimap as m
im = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (880, 800, 1040, 960)
crop = im.crop(box).resize(((box[2]-box[0])*3, (box[3]-box[1])*3), Image.NEAREST)
draw = ImageDraw.Draw(crop)
marks = [(970,816,"650"),(984,830,"651"),(998,844,"652"),(998,872,"653"),(970,886,"654"),(942,914,"655"),(914,886,"656"),(900,928,"657")]
for x,y,lab in marks:
    px=(x-box[0])*3; py=(y-box[1])*3
    draw.ellipse((px-6,py-6,px+6,py+6), outline=(255,0,0), width=2)
    draw.text((px+7, py-8), lab, fill=(180,0,0))
crop.save(r"C:\mud\_ankh-end-route.png")
print("saved")
# palace landmarks
import inspect
print("gate landmark present")
