import urllib.request
from pathlib import Path

ROOT = Path(r"C:\mud\daftjunk")
BASE = "https://dw.daftjunk.com/"
NAMES = [
    "AM_Assassins.png", "AM_Buildings.png", "AM_Cruets.png", "AM_Docks.png",
    "AM_Fools.png", "AM_Isle_of_Gods.png", "AM_Non-Player_Guilds.png", "AM_TOSG.png",
    "AM_Temples.png", "AM_Thieves.png", "AM_Unseen_University.png", "AM_Warriors.png",
    "AM_Watch_House.png", "Ankh-Morpork.png", "BP_Buildings.png", "BP_Estates.png",
    "BP_Ninja.png", "Bes_Pelargic.png", "Bois.png", "Brown_Islands.png", "CTF.png",
    "CWC.png", "Circle_Sea_Region.png", "DJB_Wizards.png", "Discworld.png",
    "Djelibeybi.png", "Ephebe.png", "Ephebe_Under.png", "Genua.png",
    "Hashishim_Caves.png", "Klatch.png", "Klatchian_Farmsteads.png", "Lancre_Castle.png",
    "Mano_Rossa.png", "Monks_of_Cool.png", "Netherworld.png", "Newbie_Area_Museum.png",
    "Oasis.png", "PK_Arena.png", "Pumpkin_Town.png", "Ramtops.png", "Ramtops_Uberwald.png",
    "SL_Cabbages.png", "SL_Sewers.png", "SL_Wizards.png", "Slippery_Hollow.png",
    "Sprite_Caverns.png", "Sto_Lat.png", "Sto_Plains.png", "Uberwald.png",
    "Uberwald_Towns.png", "map_key.png",
]
for name in NAMES:
    path = ROOT / name
    if path.exists() and path.stat().st_size > 500:
        print("HAVE", name, path.stat().st_size)
        continue
    url = BASE + name
    try:
        urllib.request.urlretrieve(url, path)
        print("GOT", name, path.stat().st_size)
    except Exception as exc:
        print("FAIL", name, exc)
