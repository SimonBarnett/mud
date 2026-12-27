import urllib.request

page = urllib.request.urlopen("http://127.0.0.1:8765/", timeout=5).read().decode("utf-8", errors="replace")
print("saddlebags", 'data-container="saddlebags"' in page)
print("scabbards", 'data-container="scabbards"' in page)
start = page.find("pack-links")
print(page[start:start + 900])
