"""The look test's pictures and its sample position, in one place.

    python3 tools/board.py build/gen      writes tiles.inc and sample.inc
    python3 tools/board.py --show         prints every square's picture

Also the model the test compares the cartridge with: tile_for() says which
picture a square shows, and render() draws the whole board as a set of lit
dots.

A square is 12 dots across and 10 down. On a television a dot is taller
than it is wide, so 12 by 10 looks square. The board is 8 squares by 6:
96 dots by 60, in the kit's picture of 96 by 64.

A square's byte, as the game will keep it:
    bits 0-1  the land: plain, hill, wood, water
    bits 2-3  what is built: nothing, farm, mine, fort
    bits 4-5  the owner: nobody, you, the rival
    bit 6     you have seen it
    bit 7     the rival has seen it
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "model"))
import game as G        # noqa: E402
import rivals           # noqa: E402

W, H = 8, 6
SW, SH = 12, 10                 # a square, in dots
HOME1, HOME2 = 5 * 8 + 0, 7     # the home squares' numbers: A6 and H1

# The sample position: the model's sharp rival against its shrewd one.
SAMPLE_SEED = 92
SAMPLE_TURN = 16

# ---- the pictures inside a square: 8 dots by 6

ICONS = {
    "plain": """
........
..#.....
........
.....#..
........
.#......""",
    "hill": """
........
...#....
..#.#.#.
.#...#.#
#.......
........""",
    "wood": """
.#....#.
###..###
###..###
.#....#.
.#....#.
........""",
    "water": """
........
.#...#..
#.#.#.#.
........
..#...#.
.#.#.#.#""",
    "farm": """
##.##.##
........
#.##.##.
........
##.##.##
........""",
    "mine": """
...##...
..####..
.######.
###..###
###..###
###..###""",
    "fort": """
#.#..#.#
########
#......#
#......#
#......#
########""",
    "home": """
...#....
..###...
.#####..
#######.
.#.#.#..
.#####..""",
}
ICON_ORDER = ["plain", "hill", "wood", "water", "farm", "mine", "fort", "home"]
HIDDEN = 24                     # the tile for land not yet seen
NTILES = 25

# The border says who owns a square. Yours is solid, the rival's is broken.
SOLID_ROW, SOLID_SIDES = 0xFFF, [1] * SH
BROKEN_ROW, BROKEN_SIDES = 0xB6D, [1, 0, 1, 1, 0, 0, 1, 1, 0, 1]


def icon_rows(name):
    rows = ICONS[name].strip().split("\n")
    assert len(rows) == 6 and all(len(r) == 8 for r in rows), name
    return [sum(1 << (7 - i) for i, ch in enumerate(r) if ch == "#") for r in rows]


def tile_rows(tile):
    """A tile as ten numbers of 12 bits, top row first. Bit 11 is the left dot."""
    if tile == HIDDEN:              # a field of dots
        return [(0x888, 0, 0x222, 0)[r % 4] for r in range(SH)]
    owner, icon = tile // 8, tile % 8
    rows = [0] * SH
    for r, bits in enumerate(icon_rows(ICON_ORDER[icon])):
        rows[2 + r] = bits << 2
    if owner:
        top, sides = (SOLID_ROW, SOLID_SIDES) if owner == 1 else (BROKEN_ROW, BROKEN_SIDES)
        rows[0] |= top
        rows[SH - 1] |= top
        for r in range(1, SH - 1):
            if sides[r]:
                rows[r] |= 0x801
    return rows


def cursor_rows():
    """The cursor: a ring just inside the border, turned over the picture."""
    return [0, 0x7FE] + [0x402] * 6 + [0x7FE, 0]


def tile_for(byte, index, fog=True):
    """The tile a square shows. fog: land you have not seen is hidden."""
    if fog and not byte & 0x40:
        return HIDDEN
    owner = (byte >> 4) & 3
    if index in (HOME1, HOME2):
        icon = 7
    elif byte & 0x0C:
        icon = 3 + ((byte >> 2) & 3)
    else:
        icon = byte & 3
    return owner * 8 + icon


def render(board, fog=True, skip=()):
    """The board as a set of lit (column, row). skip: square numbers left out."""
    lit = set()
    for i, byte in enumerate(board):
        if i in skip:
            continue
        x0, y0 = (i % W) * SW, (i // W) * SH
        for r, bits in enumerate(tile_rows(tile_for(byte, i, fog))):
            for c in range(SW):
                if bits & (0x800 >> c):
                    lit.add((x0 + c, y0 + r))
    return lit


def cursor_dots(index):
    x0, y0 = (index % W) * SW, (index // W) * SH
    return {(x0 + c, y0 + r) for r, bits in enumerate(cursor_rows())
            for c in range(SW) if bits & (0x800 >> c)}


# ---- the sample position

def sample_game():
    import random
    g = G.Game(seed=SAMPLE_SEED)
    rng = random.Random(SAMPLE_SEED)
    while g.winner is None and not (g.turn == SAMPLE_TURN and g.player == 1):
        g.play(rivals.choose(g, "sharp" if g.player == 1 else "shrewd", rng))
    # The rivals seldom build forts, and a look test must show one. Each
    # realm gets a fort on its first bare square that touches the other.
    for p in (1, 2):
        for x, y in g.owned(p):
            if (g.building[y][x] == G.NONE and not g.is_home(x, y)
                    and g.touches(3 - p, x, y) and g.seen[1][y][x]):
                g.building[y][x] = G.FORT
                break
    return g


def board_bytes(g):
    out = []
    for y in range(H):
        for x in range(W):
            b = g.land[y][x] | (g.building[y][x] << 2) | (g.owner[y][x] << 4)
            if g.seen[1][y][x]:
                b |= 0x40
            if g.seen[2][y][x]:
                b |= 0x80
            out.append(b)
    return out


def sample():
    return board_bytes(sample_game())


def status_text():
    g = sample_game()
    text = "FOOD %02d GOLD %02d  TURN %02d" % (g.food[1], g.gold[1], g.turn)
    assert len(text) == 24
    return text


LAND8 = ["PLAIN   ", "HILL    ", "WOOD    ", "WATER   ", "NOT YET "]
THING5 = ["     ", "FARM ", "MINE ", "FORT ", "HOME "]
OWNER7 = ["       ", "YOURS  ", "RIVAL'S"]
SEEN12 = "SEEN        "


def square_text(byte, index, fog=True):
    """The 24 characters the line under the board shows for a square."""
    name = "ABCDEFGH"[index % W] + str(index // W + 1) + "  "
    if fog and not byte & 0x40:
        return name + LAND8[4] + SEEN12
    thing = 4 if index in (HOME1, HOME2) else (byte >> 2) & 3
    return name + LAND8[byte & 3] + THING5[thing] + OWNER7[(byte >> 4) & 3]


# ---- what the cartridge is built from

def dotbytes(values):
    return ", ".join("$%02X" % v for v in values)


def write(gen):
    os.makedirs(gen, exist_ok=True)
    with open(os.path.join(gen, "tiles.inc"), "w") as f:
        f.write("; Made by tools/board.py. Each tile is 20 bytes: ten rows of the\n"
                "; square's left 8 dots, then ten of its right 4 in the high half.\n")
        f.write("Tiles\n")
        for t in range(NTILES):
            rows = tile_rows(t)
            f.write("        .byte %s\n" % dotbytes([v >> 4 for v in rows]))
            f.write("        .byte %s\n" % dotbytes([(v & 15) << 4 for v in rows]))
        f.write("TileLo\n        .byte %s\n" % ", ".join("<(Tiles+%d)" % (t * 20) for t in range(NTILES)))
        f.write("TileHi\n        .byte %s\n" % ", ".join(">(Tiles+%d)" % (t * 20) for t in range(NTILES)))
        c = cursor_rows()
        f.write("; The cursor's ring, for a square in the left half of a pair and the right.\n")
        f.write("CurL0   .byte %s\n" % dotbytes([v >> 4 for v in c]))
        f.write("CurL1   .byte %s\n" % dotbytes([(v & 15) << 4 for v in c]))
        f.write("CurR1   .byte %s\n" % dotbytes([v >> 8 for v in c]))
        f.write("CurR2   .byte %s\n" % dotbytes([v & 255 for v in c]))
    with open(os.path.join(gen, "sample.inc"), "w") as f:
        f.write("; Made by tools/board.py: land %d of the model at turn %d.\n" % (SAMPLE_SEED, SAMPLE_TURN))
        f.write("Sample\n")
        b = sample()
        for y in range(H):
            f.write("        .byte %s\n" % dotbytes(b[y * W:(y + 1) * W]))
        f.write('Status  .byte "%s"\n' % status_text())
        for label, words in (("Land8", LAND8), ("Thing5", THING5), ("Owner7", OWNER7)):
            f.write("%s\n" % label)
            for w in words:
                f.write('        .byte "%s"\n' % w)
        f.write('Seen12  .byte "%s"\n' % SEEN12)


def show():
    for owner, who in enumerate(("nobody's", "yours", "the rival's")):
        for icon, name in enumerate(ICON_ORDER):
            print("%s, %s" % (name, who))
            for bits in tile_rows(owner * 8 + icon):
                print("   " + "".join("#" if bits & (0x800 >> c) else "." for c in range(SW)))
    print("not yet seen")
    for bits in tile_rows(HIDDEN):
        print("   " + "".join("#" if bits & (0x800 >> c) else "." for c in range(SW)))


def show_board(fog=True):
    lit = render(sample(), fog)
    for y in range(H * SH):
        print("".join("#" if (x, y) in lit else " " for x in range(W * SW)))


if __name__ == "__main__":
    if "--show" in sys.argv:
        show()
    elif "--board" in sys.argv:
        show_board("--all" not in sys.argv)
        print(status_text())
    else:
        write(sys.argv[1])
