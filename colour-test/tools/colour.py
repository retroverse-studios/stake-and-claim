"""The colour look test's colours and its sample position, in one place.

    python3 tools/colour.py build/gen      writes bands.inc and sample.inc

Also the model the test compares the cartridge with.

A square is drawn as six bands of colour, one above the other. The top and
bottom bands say who owns it. The four between say what it is. There is no
detail across a square: the 2600 can change the colour eight times on a
line, once a square, and that is all the time a line has.

A square's byte in this test is the number of its tile:
    owner * 8 + thing, or 24 for land not yet seen
    owner: 0 nobody, 1 you, 2 the rival
    thing: 0 plain, 1 hill, 2 wood, 3 water, 4 farm, 5 mine, 6 fort, 7 home
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "look-test", "tools"))
import board as B       # noqa: E402  the one-colour look test: the same sample position

W, H = 8, 6
HIDDEN = 24
NTILES = 25
HOME1, HOME2 = B.HOME1, B.HOME2
THINGS = ["PLAIN", "HILL", "WOOD", "WATER", "FARM", "MINE", "FORT", "HOME"]

# NTSC colours. The first digit is the hue, the second how bright.
YOURS = 0x86            # blue
RIVALS = 0x44           # red
OWNER = [None, YOURS, RIVALS]

# The four middle bands of each thing, top to bottom.
MIDDLE = {
    "PLAIN": (0xC8, 0xC8, 0xC8, 0xC6),      # green
    "HILL":  (0xFA, 0xF6, 0xF4, 0xF2),      # brown, light at the top
    "WOOD":  (0xD4, 0xC2, 0xD4, 0xC2),      # dark green, in rows
    "WATER": (0xA6, 0xAC, 0xA6, 0xAC),      # turquoise, with waves
    "FARM":  (0x1C, 0xC6, 0x1C, 0xC6),      # yellow furrows on green
    "MINE":  (0x04, 0x1A, 0x1A, 0x04),      # a seam of gold in dark rock
    "FORT":  (0x0C, 0x08, 0x08, 0x0C),      # grey stone
    "HOME":  (None, 0x0E, 0x0E, None),      # white, in the owner's colour
}
FOG = (0x02, 0x00, 0x02, 0x00, 0x02, 0x00)  # land not yet seen


def bands(tile):
    """The six colours of a tile, top band first."""
    if tile == HIDDEN:
        return FOG
    owner, thing = OWNER[tile // 8], THINGS[tile % 8]
    mid = MIDDLE[thing]
    if thing == "HOME":
        edge = owner if owner is not None else 0x0A
        return (edge, edge, mid[1], mid[2], edge, edge)
    if owner is None:
        return (mid[0],) + mid + (mid[3],)
    return (owner,) + mid + (owner,)


def sample():
    """The one-colour test's sample position, as tiles."""
    return [B.tile_for(b, i, fog=True) for i, b in enumerate(B.sample())]


def next_owner(tile):
    if tile == HIDDEN:
        return tile
    return (tile + 8) % 24


def next_thing(tile):
    """Plain, hill, wood, water, farm, mine, fort, not yet seen, and round."""
    if tile == HIDDEN:
        return 0
    if tile % 8 == 6:
        return HIDDEN
    return tile + 1


def write(gen):
    os.makedirs(gen, exist_ok=True)
    with open(os.path.join(gen, "bands.inc"), "w") as f:
        f.write("; Made by tools/colour.py: each band's colour for each of the 25 tiles.\n")
        for b in range(6):
            f.write("Band%d   .byte %s\n" % (b, ", ".join("$%02X" % bands(t)[b] for t in range(NTILES))))
    with open(os.path.join(gen, "sample.inc"), "w") as f:
        f.write("; Made by tools/colour.py: the one-colour look test's sample position, as tiles.\n")
        f.write("Sample\n")
        s = sample()
        for y in range(H):
            f.write("        .byte %s\n" % ", ".join("%2d" % v for v in s[y * W:(y + 1) * W]))


if __name__ == "__main__":
    write(sys.argv[1])
