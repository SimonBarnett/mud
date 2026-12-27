import daftjunk_minimap as m
print("STEP", m.STEP.get("southeast"))
step = m.STEP["southeast"]
length = (step[0]**2 + step[1]**2)**0.5
ux, uy = step[0]/length, step[1]/length
x,y = 942, 802
for room in m.rooms("Ankh-Morpork"):
    dx = room["x"]-x
    dy = room["y"]-y
    if dx==0 and dy==0: continue
    if step[0] and dx*step[0] <= 0: continue
    if step[1] and dy*step[1] <= 0: continue
    ahead = dx*ux + dy*uy
    if ahead <= 0: continue
    dist = (dx*dx+dy*dy)**0.5
    if dist>90: continue
    align = ahead/dist
    if align < 0.62: 
        if dist < 40:
            print("reject align", room["x"], room["y"], room["kind"], round(align,3), round(dist,1))
        continue
    print("ok", room["x"], room["y"], room["kind"], round(align,3), round(dist,1))
print("snap", m.snap("Ankh-Morpork", 942, 802, "southeast", "circle"))
