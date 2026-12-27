import spectator as s

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
stats_at = s.latest_echo_at(text, ("stats",))
cut = text.rfind("\n", 0, stats_at)
chunk = text[cut + 1 :]
lines = chunk.splitlines()
listing, ready = s.container_listing(lines)
print("chunk ready", ready)
latest = {}
combined_at = None
for i in range(len(lines) - 1, -1, -1):
    if ">>" not in lines[i]:
        continue
    cmd = s.echo_command(lines[i])
    if not cmd and s.plain_text(lines[i]).strip() not in (">> ''", '>> ""'):
        plain = s.plain_text(lines[i]).strip()
        if plain.startswith(">> '") and plain.endswith("'"):
            cmd = plain[4:-1]
        elif plain.startswith('>> "') and plain.endswith('"'):
            cmd = plain[4:-1]
    if not cmd:
        continue
    if combined_at is None and s.command_matches(cmd, s.COMBINED_LOOKS):
        combined_at = i
        break
    for label, commands, signature in s.CONTAINERS:
        if label not in latest and s.command_matches(cmd, commands):
            latest[label] = i
print("combined", combined_at, "latest", latest)
for label, commands, signature in s.CONTAINERS:
    start_i = latest.get(label)
    if combined_at is not None and (start_i is None or combined_at > start_i):
        start_i = combined_at
    if start_i is None:
        print(label, "NO START")
        continue
    body, done = s.container_result(lines, start_i, signature)
    print(label, "done", done, "tail", repr((body or "")[-90:]))

panels = s.hover_panels(text)
html = (panels.get("packHtml") or {}).get("saddlebags", "")
print("PANEL", (panels.get("packParts") or {}).get("saddlebags", "")[:300])
print("HTML", html[:500])
print("FROM", 'data-from="saddlebags"' in html)
