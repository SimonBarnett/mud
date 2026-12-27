import hunt_loop as h

definition = (
    "alias Maintain southwest;southwest;northwest;smithy;"
    "southeast;northeast;northeast;northeast;southeast;northeast;northeast;"
    "north;northwest;north;northeast;northeast;north;northeast;west;leather;"
    "east;southwest;south;southwest;southwest;south;southeast;south;"
    "southwest;southwest;northwest;southwest;sew;sharpen"
)
print(h.send(definition, timeout=15)[-300:])
print(h.send("alias Maintain", timeout=15)[-700:])
