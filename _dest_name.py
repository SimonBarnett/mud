import quow_map
quow_map.load()
rid = "fe2136425a4420fcd73696417af6224a61b01d9b"
print(quow_map._rooms.get(rid))
print("EXITS", quow_map._exits.get(rid))
print("CRATER", quow_map._rooms.get("4c74df6f615791a23b9d9bd0d0492005543e857b"))
