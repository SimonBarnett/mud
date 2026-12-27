"""Hunt lone easy targets. Never move while a fight is open.
Guild specials only after a fresh Gp: line is high enough."""
import pathlib, re, time
import cmd1

LOG = pathlib.Path(r"D:\mud\play-console.txt")
ANSI = re.compile(r"\x1b\[[0-9;]*m")
DIRS = ("north","south","east","west","northeast","northwest","southeast","southwest")
SKIP = ("wizard","witch","watch","guard","priest","troll","mercenar","weapon master",
        "shopkeep","zombie","brat","child","bodyguard","duck","assassin","thief")
OK = ("easy", "fair fight", "weaker", "easier")
BAD = ("tougher", "stronger", "deadly", "impossible", "equal")
GP_NEED = 64  # one slash is about 32; leave a reserve

def text():
    return ANSI.sub("", LOG.read_text(encoding="utf-8", errors="replace"))

def exits(chunk):
    ms = list(re.finditer(r"obvious exits?: ([^\.]+)", chunk, re.I))
    if not ms:
        return []
    raw = ms[-1].group(1).replace(" and ", ", ")
    out = []
    for p in raw.split(","):
        d = p.strip().lower()
        if d in DIRS:
            out.append(d)
    return out

def people(chunk):
    # last room only
    i = chunk.rfind("obvious exits")
    room = chunk[i:] if i >= 0 else chunk[-800:]
    found = []
    for m in re.finditer(r"^(A|An) (.+?) is (standing|fighting) here\.?$", room, re.M):
        name = m.group(2).strip()
        low = name.lower()
        if any(s in low for s in SKIP):
            continue
        if "," in name or " and " in low:
            continue
        found.append(name)
    return found

def tid(name):
    return name.split()[-1].lower()

def gp_of(chunk):
    ms = list(re.finditer(r"Gp:\s*(\d+)", chunk))
    return int(ms[-1].group(1)) if ms else None

def fight_open(chunk):
    tail = chunk[-1200:]
    kill_at = tail.rfind("You kill")
    hp_at = tail.rfind("Hp:")
    prep_at = max(tail.rfind("You prepare to"), tail.rfind("prepare to attack"))
    if kill_at >= 0 and kill_at > hp_at and kill_at > prep_at:
        return False
    if "Cannot find any living" in tail[-300:] and hp_at < 0:
        return False
    return hp_at >= 0 or prep_at >= 0 or "is fighting here" in tail

def consider_ok(chunk):
    low = chunk.lower()
    if any(b in low for b in BAD):
        return False
    return any(o in low for o in OK)

def finish(who):
    """Stay in the room until the fight ends. Specials only on a fresh high GP."""
    eng = cmd1.one(f"kill {who}", 16, 2.0)
    if "cannot find any living" in eng.lower() and "hp:" not in eng.lower() and "you kill" not in eng.lower():
        print("NOENGAGE", who)
        return False
    deadline = time.time() + 100
    last_gp_pos = 0
    specs = 0
    while time.time() < deadline:
        t = text()
        # only the part after the kill command
        mark = t.rfind(f"kill {who}")
        chunk = t[mark:] if mark >= 0 else t[-2000:]
        if "You kill" in chunk:
            print("KILL", who)
            return True
        if "Cannot find any living" in chunk[-350:] and "Hp:" not in chunk[-350:]:
            print("GONE", who)
            return False
        # fresh GP only: a Gp: that appears after the last special we sent
        gps = list(re.finditer(r"Gp:\s*(\d+)", chunk))
        if gps and specs < 6:
            gpos = gps[-1].start()
            g = int(gps[-1].group(1))
            if gpos > last_gp_pos and g >= GP_NEED and "can't muster" not in chunk[-400:].lower():
                cmd = "slash {0} with short sword".format(who) if specs % 2 == 0 else "bash {0} with mace".format(who)
                specs += 1
                last_gp_pos = 10**9  # block until the reply grows the log
                got = cmd1.one(cmd, 14, 2.2)
                t2 = text()
                mark2 = t2.rfind(cmd)
                after = t2[mark2:] if mark2 >= 0 else got
                last_gp_pos = len(chunk)  # relative; reset using absolute below
                # absolute position of this command in the file text
                last_gp_pos = t2.rfind(cmd)
                if "You kill" in after:
                    print("KILL", who, "via", cmd)
                    return True
                if "not fighting" in after.lower() or "Cannot find" in after:
                    print("STOPSPEC", who)
                    if "You kill" in text()[-800:]:
                        return True
                    return False
                if "can't muster" in after.lower():
                    specs = 99
                continue
        time.sleep(2.0)
    print("STUCKFIGHT", who)
    return False

def _run():
  prefer = ["north", "northeast", "east", "west", "south", "southwest", "southeast", "northwest"]
  kills = 0
  for room in range(36):
    ch = cmd1.one("look", 18, 2.0)
    if fight_open(ch):
        print("ALREADY")
        time.sleep(3)
        continue
    xp = gp_of(text()[-4000:].replace("Gp:", "Xx:"))  # don't use gp as xp
    xs = list(re.finditer(r"Xp:\s*(\d+)", text()[-4000:]))
    xv = int(xs[-1].group(1)) if xs else 0
    print("ROOM", room, "XP", xv, "EX", exits(ch), "PPL", people(ch))
    if xv > 50000:
        print("XPGOAL", xv)
        break
    fought = False
    for name in people(ch):
        who = tid(name)
        c = cmd1.one(f"consider {who}", 12, 1.8)
        if not consider_ok(c):
            print("SKIP", who)
            continue
        print("TAKE", who)
        if finish(who):
            kills += 1
            loot = cmd1.one("get all from corpse", 12, 2.0)
            cmd1.one("bury corpse", 12, 2.0)
            # pack obvious clothes/weapons one by one if get all listed them
            for item in re.findall(r"(?:^|, )([a-z][^,\.]+)", loot):
                item = item.strip()
                if not item or item.startswith("you ") or "cannot" in item:
                    continue
                if any(k in item for k in ("dollar", "pence", "coin", "obol", "derech")):
                    continue
                cmd1.one(f"put {item} in backpack", 10, 1.5)
        fought = True
        break
    if fought:
        continue
    ex = exits(ch)
    step = next((d for d in prefer if d in ex), None)
    if not step:
        print("STUCK", ex)
        break
    if fight_open(text()):
        print("NOMOVE")
        continue
    cmd1.one(step, 18, 2.2)
print("HUNTDONE", kills)
