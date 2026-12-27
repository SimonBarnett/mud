"""Save the Filigree north shop and its listed stock. No game commands."""
import disc_db
import route_graph

NAME = "large commercial property north of filigree street"
STREET = (
    "filigree street is so crowded here that it feels like it is physically "
    "forcing its way between the overhanging buildings on either side"
)
NOTES = (
    "Shop north of the crowded Filigree Street room. Only exit backward. "
    "list shows categories; list all is rejected. Stock listed 2026-12-19. "
    "Do not street loot. More weapons from Fawkes on Phoenix, Phoenix Ave."
)

STOCK = [
    ("scrolls", "km) JPCT (12) for A$37; ten left."),
    ("scrolls", "lv) JPCT (8) for A$25; ten left."),
    ("scrolls", "mw) Carrots (100) for A$60; three left."),
    ("scrolls", "nd) JPCT (4) for A$13; ten left."),
    ("scrolls", "ne) TPA (4) for A$10; eleven left."),
    ("scrolls", "nh) CCC (3) for A$9; one left."),
    ("rare", "ai) Swirling white bottle (Tshop item) for A$110; one left."),
    ("rare", "as) Quartermaster's Shovel (aids searching perception while sailing) for A$2500; one left."),
    ("rare", "be) Drab Towel for A$20; three left."),
    ("rare", "cp) Spider Yum Packet (shelox drop) for A$2000; one left."),
    ("rare", "ge) Leather Turtle Mask for A$300; one left."),
    ("rare", "jk) Iron Gauntlets for A$1150; one left."),
    ("rare", "jp) Two Hogswatch Colouring Books With Every Colour Crayon for A$130; one left."),
    ("rare", "mz) Bronze Helm for A$400; one left."),
    ("weapons", "ak) Ship's Wheel (ench lvl 4) for A$2500; one left."),
    ("weapons", "br) Battered klatchian steel knife for A$800; one left."),
    ("weapons", "ca) Very Long Sausage for A$40; one left."),
    ("weapons", "cb) Large Ham (ench lvl 4) for A$100; one left."),
    ("weapons", "dd) Elegant Fountain Pen (ench lvl 4) for A$150; one left."),
    ("weapons", "de) Hogfather-Onna-Stick (ench lvl 3) for A$20; one left."),
    ("weapons", "dg) Burnt Mini Hogswatch Pudding for A$50; one left."),
    ("weapons", "hj) Hogswatch Tree Bauble (Misc) for A$30; one left."),
    ("weapons", "ki) Axe That Marks The Spot (Ench 3) for A$2750; one left."),
    ("weapons", "ky) Pair of Poniards (Ench 3) in Knife Belt for A$110; one left."),
    ("weapons", "lo) Pair of Dark-Bladed Poniards (Ench 3) in Elegant Knife Belt for A$350; one left."),
    ("weapons", "my) Pair of Tiger Fangs (Ench 5) in Silver-Studded Sword Belt for A$550; one left."),
    ("useful", "dn) Wild Thyme Hand Towel for A$20; one left."),
    ("useful", "gh) Ivy Walking Stick(V.Light)(Octograves)(Beautiful Peppermint Polish) for A$65; one left."),
    ("useful", "jz) Widow Black Snake-Headed Walking Stick (Att Design&Stain&Polish)(Ench 3) for A$150; one left."),
    ("useful", "ks) WEEEEEEEEEEE's Healing Tea (bwb 319) for A$25; six left."),
    ("useful", "lq) Wave-Crested Walking Stick (exquisite design and polish)(Attractive Stain) for A$250; one left."),
    ("useful", "mu) Desert Sky-Blue Towel for A$20; one left."),
    ("useful", "mv) Grape Blue Towel for A$20; one left."),
    ("containers", "lb) Deep Red Silk Backpack (Ench 3) for A$20; two left."),
    ("containers", "mt) Black Silk Backpack (Ench 3) for A$25; three left."),
    ("clothing", "aj) Midnight Assortment for A$250; one left."),
    ("clothing", "ar) Hertmes Black Crocodile Handbag for A$400; one left."),
    ("clothing", "bv) Powder Blue Hoop Skirt for A$140; one left."),
    ("clothing", "by) Velvet-Cushioned Saddle for A$100; two left."),
    ("clothing", "ch) Winter Wonderland Saddlebags (Ench 3) for A$100; two left."),
    ("clothing", "dc) Cobweb Cardigan for A$100; one left."),
    ("clothing", "ii) Elegant Peacock Blue Silk Waistcoat for A$150; one left."),
    ("clothing", "ij) Elegant Raspberry Bodice (One Pocket) for A$150; one left."),
    ("clothing", "ik) Elegant Sea Green Silk Waistcoat (Watch pocket) for A$150; one left."),
    ("clothing", "il) Sheer Ivory Silk Scarf for A$20; one left."),
    ("clothing", "im) Fantastical Toymaker's Cloak for A$120; one left."),
    ("clothing", "in) Elegant Icy Blue Silk Waistcoat for A$150; one left."),
    ("clothing", "io) Elegant Grey Silk Waistcoat for A$150; one left."),
    ("clothing", "mn) Embroidered Velvet Saddlecloth for A$125; one left."),
    ("armour", "cz) Brass Coal Scuttle (Ench 3) for A$50; one left."),
    ("armour", "iw) Black Grflx Scale Helmet (Ench 3) for A$70; two left."),
    ("armour", "je) Grflx Scale (Ench 6) for A$500; one left."),
    ("armour", "kf) Soft Grflx Leather Shirts (Ench 3) for A$65; one left."),
    ("armour", "li) Grflx Hide Boots for A$70; one left."),
    ("armour", "lr) Crested Steel Helm (Ench 3) for A$50; two left."),
    ("armour", "mj) Laced Grflx Leather Jerkin (Ench 3) for A$75; one left."),
    ("armour", "mk) Pair of Grflx Leather Gloves (Ench 3) for A$65; one left."),
    ("armour", "ml) Jagged Grflx Leather Bevor (Ench 3) for A$70; one left."),
    ("armour", "mm) Pair of Grflx Leather Leggings (Ench 3) for A$75; one left."),
    ("blorps", "bt) 10 Complex Ivy Rose Rings (Blank) for A$950; two left."),
    ("blorps", "cc) Lancre Region Pack (Ivy Thirds) for A$500; one left."),
    ("blorps", "ck) 10 Complex Rowan Rose Rings (Blank) for A$950; two left."),
    ("blorps", "cw) 10 Single Rose Ivy Rings for A$650; one left."),
    ("blorps", "do) 15 Single Rose Effing Rings (Blank) for A$1450; three left."),
    ("blorps", "ef) OC Market (Chocolate Brown Rowan Single Rose) for A$75; three left."),
    ("blorps", "ex) Pishe Gardens (Effing Smoke Grey Single Rose) for A$100; two left."),
    ("blorps", "ff) Rathole (Rowan Single Rose)(Mordant red) for A$75; one left."),
    ("blorps", "hb) Shamir Stonecutter(Brass Brown)(Single Rose)(Effing) for A$100; four left."),
    ("blorps", "hc) Shrine of Small Gods (Fern Green)(Single Rose)(Effing) for A$100; two left."),
    ("blorps", "hn) Tuna Walk (Single Rose Rowan)(Teal) for A$75; one left."),
    ("blorps", "hw) Giants (Single Rose Rowan)(Ice Blue) for A$75; two left."),
    ("blorps", "lc) Smugglers (Pitch Black)(Single Rose Effing) for A$100; one left."),
    ("pets", "dq) Teacup Pig for A$30; three left."),
    ("pets", "ir) Miniature Sausage Dog for A$30; three left."),
    ("pets", "kq) Confused Squirrel for A$30; two left."),
    ("pets", "kr) Disgruntled Owl for A$30; two left."),
    ("faith", "dl) Demoralise (Sandelfon imprinted) for A$1000; one left."),
    ("fixture", "deluxe shop counter"),
    ("floor", "two small waxed paper packets"),
]

route_graph.save_room(NAME, {"backward": STREET}, NOTES)
route_graph.save_room(STREET, {"north": NAME})

disc_db.ensure()
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("SELECT location_id FROM dbo.location WHERE name = ?", NAME)
    here = cur.fetchone()[0]
    cur.execute(
        "UPDATE dbo.location SET notes = ?, updated_at = sysdatetime() WHERE location_id = ?",
        NOTES[:400],
        here,
    )
    cur.execute(
        "DELETE FROM dbo.location_item WHERE location_id = ? AND kind <> 'fixture'",
        here,
    )
    for kind, item_name in STOCK:
        cur.execute(
            """
            IF NOT EXISTS (
                SELECT 1 FROM dbo.location_item
                WHERE location_id = ? AND item_name = ? AND kind = ?
            )
            INSERT INTO dbo.location_item (location_id, item_name, kind) VALUES (?, ?, ?)
            """,
            here,
            item_name[:200],
            kind,
            here,
            item_name[:200],
            kind,
        )
    con.commit()
    cur.execute(
        "SELECT kind, COUNT(*) FROM dbo.location_item WHERE location_id = ? GROUP BY kind ORDER BY kind",
        here,
    )
    print("SAVED", here, NAME)
    for row in cur.fetchall():
        print(row[0], row[1])
    cur.execute(
        "SELECT direction, to_name FROM dbo.location_exit WHERE from_location_id = ?",
        here,
    )
    for row in cur.fetchall():
        print("EXIT", row)
    cur.execute(
        """
        SELECT e.direction, e.to_name
        FROM dbo.location_exit e
        JOIN dbo.location l ON l.location_id = e.from_location_id
        WHERE l.name = ? AND e.direction = 'north'
        """,
        STREET,
    )
    print("STREET_NORTH", cur.fetchone())
