text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
at = text.rfind("sell torn trousers")
print(text[max(0, at - 900):at + 600])
