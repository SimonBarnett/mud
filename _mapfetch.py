import re
import urllib.request

urls = [
    "https://dw.daftjunk.com/",
    "https://quow.co.uk/minimap.php",
    "https://packages.mudlet.org/packages/discworldquowmaps",
]
for url in urls:
    print("URL", url)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=40) as resp:
            data = resp.read()
            print(" status", resp.status, "bytes", len(data), "final", resp.geturl())
    except Exception as exc:
        print(" FAIL", type(exc).__name__, exc)
        continue
    text = data.decode("utf-8", "replace")
    links = sorted(set(re.findall(r"""(?:href|src)=["']([^"']+)["']""", text, re.I)))
    for link in links:
        low = link.lower()
        if any(token in low for token in (".png", ".zip", ".db", "download", "mpkg", "github")):
            print(" ", link)
