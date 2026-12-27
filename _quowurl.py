import re
import urllib.request

req = urllib.request.Request("https://quow.co.uk/minimap.php", headers={"User-Agent": "Mozilla/5.0"})
html = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
print("bytes", len(html))
for link in sorted(set(re.findall(r"""href=["']([^"']+)["']""", html, re.I))):
    low = link.lower()
    if any(token in low for token in (".zip", "download", "maps", "cow", "plugin")):
        print(link)
