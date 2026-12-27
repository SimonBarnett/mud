import daftjunk_minimap as m

shop = "This shop sells a diverse selection of cuddly, stuffed animals. There are two obvious exits: southwest and northeast."
print("kind", m.prefer_kind(shop))
print("sw", m.snap("Ankh-Morpork", 724, 465, "southwest", "circle"))
print("ne from 704", m.snap("Ankh-Morpork", 704, 466, "northeast", m.prefer_kind(shop)))
