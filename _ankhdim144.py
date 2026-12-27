import urllib.parse
import urllib.request

def search(text, colour):
    data = urllib.parse.urlencode(
        {"text": text, "colour": colour, "map": "Ankh-Morpork", "up": "on"}
    ).encode()
    req = urllib.request.Request("https://dw.daftjunk.com/search.php", data=data)
    with urllib.request.urlopen(req, timeout=40) as res:
        body = res.read().decode("latin1", "replace")
    print("QUERY", text, colour, "len", len(body))
    for line in body.splitlines():
        low = line.lower()
        if "found" in low or "pixel" in low or "x:" in low or text.lower() in low or "match" in low:
            print(line.strip()[:200])

search("Maudlin", "black")
search("Phedre", "grey")
search("Chrono", "grey")
