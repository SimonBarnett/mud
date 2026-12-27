import re
import urllib.parse
import urllib.request

def search(text, colour="black"):
    data = urllib.parse.urlencode({"text": text, "colour": colour, "map": "Ankh-Morpork"}).encode()
    req = urllib.request.Request("https://dw.daftjunk.com/search.php", data=data, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode("latin-1", "replace")
    print("====", text, colour, "====")
    # strip tags lightly
    plain = re.sub(r"<[^>]+>", " ", body)
    plain = re.sub(r"\s+", " ", plain)
    print(plain[:1500])

for q in ("WILLOWS", "PLEADERS", "HOLOFERNES", "MAUDLIN"):
    search(q, "black")
    search(q, "grey")
