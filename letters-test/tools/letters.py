"""The letters look test's colours, letters and sample position, in one place.

The fourth look test: the shapes test's display with a letter in each square
(H hill, T trees, F farm, M mine, X fort; plain is bare, a home is a block)
and the whole square in its owner's colour.

    python3 tools/letters.py build/gen      writes tables.inc and sample.inc
    python3 tools/letters.py --show         prints every picture

Also the model the test compares the cartridge with.

A square is 24 TV lines. Its colour is in bands and its picture is in the
lines between them, white on black:

    3 lines   the owner's colour, or the land's if nobody owns it
    2 lines   the picture's first row          )
    2 lines   the land's colour                ) five rows of picture,
    ...                                        ) four bands of land
    2 lines   the picture's fifth row          )
    3 lines   the owner's colour again

A picture is 4 blocks across and 5 down. A block is 4 colour clocks wide.

A square's byte is the number of its tile:
    owner * 20 + land * 5 + built, or 60 for land not yet seen
    owner: 0 nobody, 1 you, 2 the rival
    land:  0 plain, 1 hill, 2 wood, 3 water
    built: 0 nothing, 1 farm, 2 mine, 3 fort, 4 the home
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "look-test", "tools"))
import board as B       # noqa: E402  the one-colour look test: the same sample position

W, H = 8, 6
HIDDEN = 60
NTILES = 61
HOME1, HOME2 = B.HOME1, B.HOME2

# NTSC colours. The first digit is the hue, the second how bright.
YOURS = 0x86            # blue
RIVALS = 0x44           # red
OWNER = [None, YOURS, RIVALS]
LAND = [0xC6, 0xF4, 0xD2, 0xA8]         # plain green, hill brown, wood dark green, water light blue
HOME_BODY = 0x0E                         # a home is white inside
FOG = 0x02                               # land not yet seen: nearly black
INK = 0x0E                               # the pictures: white

PICTURES = {
    "plain": """
....
....
....
....
....""",
    "hill": """
#..#
#..#
####
#..#
#..#""",
    "wood": """
####
.##.
.##.
.##.
.##.""",
    "water": """
#.#.
.#.#
....
#.#.
.#.#""",
    "farm": """
####
#...
###.
#...
#...""",
    "mine": """
#..#
####
####
#..#
#..#""",
    "fort": """
#..#
#..#
.##.
#..#
#..#""",
    "home": """
####
####
####
####
####""",
    "blank": """
....
....
....
....
....""",
}
PICTURE_ORDER = ["plain", "hill", "wood", "water", "farm", "mine", "fort", "home", "blank"]
NPICS = len(PICTURE_ORDER)
ROWS = 5


def picture_rows(name):
    rows = PICTURES[name].strip().split("\n")
    assert len(rows) == ROWS and all(len(r) == 4 for r in rows), name
    return [[ch == "#" for ch in r] for r in rows]


def parts(tile):
    """(owner, land, built) of a tile, or None if it is not yet seen."""
    if tile == HIDDEN:
        return None
    return tile // 20, (tile % 20) // 5, tile % 5


def picture_of(tile):
    """The number of the picture a tile shows."""
    p = parts(tile)
    if p is None:
        return 8
    owner, land, built = p
    return land if built == 0 else 3 + built


def top_colour(tile):
    p = parts(tile)
    if p is None:
        return FOG
    owner, land, built = p
    return OWNER[owner] if owner else LAND[land]


def body_colour(tile):
    """The whole square is its owner's colour. Land nobody owns is the land's."""
    return top_colour(tile)


def tile_from_byte(byte, index):
    """The tile for a square of the one-colour test's sample position."""
    if not byte & 0x40:
        return HIDDEN
    built = 4 if index in (HOME1, HOME2) else (byte >> 2) & 3
    return ((byte >> 4) & 3) * 20 + (byte & 3) * 5 + built


def sample():
    return [tile_from_byte(b, i) for i, b in enumerate(B.sample())]


def next_owner(tile):
    return tile if tile == HIDDEN else (tile + 20) % 60


# SELECT: plain, hill, wood, water, a farm on plain, a mine on hill, a fort
# on plain, not yet seen, and round. By land * 5 + built.
NEXT = {0: 5, 5: 10, 10: 15, 15: 1, 1: 7, 7: 3, 3: None}


def next_thing(tile):
    if tile == HIDDEN:
        return 0
    owner, rest = tile // 20, tile % 20
    n = NEXT.get(rest, 0)
    return HIDDEN if n is None else owner * 20 + n


# ---- the playfield. A line has 40 playfield blocks, 5 a square: 4 of
# picture and 1 of grid. Each half of the line is three registers, and
# their bits run in different directions:
#     PF0  blocks 0-3    bit 4 is block 0
#     PF1  blocks 4-11   bit 7 is block 4
#     PF2  blocks 12-19  bit 0 is block 12
# Squares 0 to 3 (and 4 to 7, in the right half) fall like this:
#     square 0   PF0, all four blocks
#     square 1   PF1 bits 6 to 3
#     square 2   PF1 bits 1 and 0, then PF2 bits 0 and 1
#     square 3   PF2 bits 3 to 6

def pf_bits(row):
    """A picture row's four blocks as the bits each register gets."""
    t0 = sum(1 << (4 + j) for j in range(4) if row[j])
    t1a = sum(1 << (6 - j) for j in range(4) if row[j])
    t1b = sum(1 << (1 - j) for j in range(2) if row[j])
    t2a = sum(1 << (j - 2) for j in range(2, 4) if row[j])
    t2b = sum(1 << (3 + j) for j in range(4) if row[j])
    return t0, t0 >> 4, t1a, t1b, t2a, t2b


def pf_line(tiles8, g):
    """The five bytes the cartridge keeps for picture row g of a row of squares:
    P0 (left in the high half, right in the low), PF1 and PF2 left, PF1 and PF2 right."""
    rows = [picture_rows(PICTURE_ORDER[picture_of(t)])[g] for t in tiles8]
    b = [pf_bits(r) for r in rows]
    return (b[0][0] | b[4][1],
            b[1][2] | b[2][3], b[2][4] | b[3][5],
            b[5][2] | b[6][3], b[6][4] | b[7][5])


def write(gen):
    os.makedirs(gen, exist_ok=True)
    with open(os.path.join(gen, "tables.inc"), "w") as f:
        f.write("; Made by tools/letters.py.\n")
        f.write("; By tile: the top and bottom colour, the colour between, and the picture.\n")
        for label, fn, fmt in (("ColTop", top_colour, "$%02X"), ("ColBody", body_colour, "$%02X"),
                               ("PicOf", picture_of, "%d")):
            f.write("%-7s .byte %s\n" % (label, ", ".join(fmt % fn(t) for t in range(NTILES))))
        f.write("; By picture row times %d plus picture: the playfield bits of that row.\n" % NPICS)
        names = ["T0L", "T0R", "T1A", "T1B", "T2A", "T2B"]
        cols = [[] for _ in names]
        for g in range(ROWS):
            for name in PICTURE_ORDER:
                for i, v in enumerate(pf_bits(picture_rows(name)[g])):
                    cols[i].append(v)
        for name, col in zip(names, cols):
            f.write("%-7s .byte %s\n" % (name, ", ".join("$%02X" % v for v in col)))
        f.write("; SELECT: what comes next, by land times 5 plus what is built. $FF: not yet seen.\n")
        f.write("NextOf  .byte %s\n" % ", ".join(
            "$FF" if NEXT.get(r, 0) is None else "%d" % NEXT.get(r, 0) for r in range(20)))
    with open(os.path.join(gen, "sample.inc"), "w") as f:
        f.write("; Made by tools/letters.py: the one-colour look test's sample position, as tiles.\n")
        f.write("Sample\n")
        s = sample()
        for y in range(H):
            f.write("        .byte %s\n" % ", ".join("%2d" % v for v in s[y * W:(y + 1) * W]))


def show():
    for name in PICTURE_ORDER[:-1]:
        print(name)
        for row in picture_rows(name):
            print("   " + "".join("##" if b else ".." for b in row))


if __name__ == "__main__":
    if "--show" in sys.argv:
        show()
    else:
        write(sys.argv[1])
