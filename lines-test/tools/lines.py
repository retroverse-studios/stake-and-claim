"""The lines look test's letters, colours and sample position, in one place.

    python3 tools/lines.py build/gen     writes glyphs.inc and sample.inc
    python3 tools/lines.py --board       prints the sample board

Also the model the test compares the cartridge with.

The fifth look test. Its way of drawing is County Seat's colour test's:
letters made of playfield blocks on black, and TV lines that take turns.
The playfield has one colour on a TV line, so one line shows player 1's
letters in red and the next shows player 2's in blue. Under the letter a
bar says what land the square is, in the land's own colour, on a line of
its own for each kind of land.

The land is 8 squares by 6. A square is 4 playfield blocks wide (16 colour
clocks): 3 for the letter and 1 left dark. Eight squares are 32 blocks, in
the middle of the screen. A square is 21 TV lines:

    1    the cursor's bar, white
    10   the letter: 5 rows of blocks, each a red line and a blue line
    2    green, if the square is plain
    2    brown, if it is hill
    2    dark green, if it is wood
    2    light blue, if it is water
    1    the cursor's bar again
    1    dark

A square's byte is the game's: bits 0-1 the land, 2-3 what is built,
4-5 the owner, bit 6 seen by player 1.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "look-test", "tools"))
import board as B       # noqa: E402  the one-colour look test: the same sample position and text

W, H = 8, 6
N = W * H
HOME1, HOME2 = B.HOME1, B.HOME2

# NTSC colours.
COLOURS = {"W": 0x46,   # player 1: red
           "E": 0x88,   # player 2: blue
           "N": 0x0E,   # the cursor: white
           "0": 0xC8,   # plain: green
           "1": 0xF6,   # hill: brown
           "2": 0xD4,   # wood: dark green
           "3": 0xAC}   # water: light blue
COLOUR_ORDER = "WEN0123"

# What stands on a square you own: bare, farm, mine, fort, and the home.
LETTERS = [
    "### #.# #.# #.# ###",      # bare: a frame
    "### #.. ##. #.. #..",      # F
    "#.# ### ### #.# #.#",      # M
    "#.# #.# .#. #.# #.#",      # X, a fort
    "### ### ### ### ###",      # the home: a block
]
BAR = 0b0111            # the land's bar: 3 blocks
CAP = 0b1111            # the cursor's bar: all 4
# Where each land's bar is kept: which player's lines, and which row of the eight.
LAND_SLOT = [(0, 5), (0, 6), (1, 5), (1, 6)]


def nib(row):
    """A row of blocks as a number: bit 0 is the left block."""
    return sum(1 << i for i, ch in enumerate(row) if ch == "#")


GLYPHS = [[nib(r) for r in g.split()] for g in LETTERS]


def glyph_of(byte, index):
    if index in (HOME1, HOME2):
        return 4
    return (byte >> 2) & 3


def square_rows(byte, index, cursor=False):
    """(player 1's lines, player 2's lines): 8 numbers each, in the order the
    cartridge keeps them: letter rows 0-4, two land bars, the cursor's bar."""
    rows = [[0] * 8, [0] * 8]
    if byte & 0x40:
        s, k = LAND_SLOT[byte & 3]
        rows[s][k] = BAR
        owner = (byte >> 4) & 3
        if owner:
            rows[owner - 1][:5] = GLYPHS[glyph_of(byte, index)]
    if cursor:
        rows[0][7] = CAP
    return rows


# Where a square's 4 blocks are in the four playfield bytes of a line. The
# playfield is mirrored: PF1 and PF2 for the left half, then PF2 and PF1
# again for the right, and PF0 is left empty.
#   0 PF1 left    shows bits 7 down to 0
#   1 PF2 left    shows bits 0 up to 7
#   2 PF2 right   shows bits 7 down to 0
#   3 PF1 right   shows bits 0 up to 7
COL_REG = [0, 0, 1, 1, 2, 2, 3, 3]
COL_REV = [1, 1, 0, 0, 1, 1, 0, 0]
COL_HIGH = [1, 0, 0, 1, 1, 0, 0, 1]
REV4 = [int("{:04b}".format(n)[::-1], 2) for n in range(16)]


def place(n, col):
    if COL_REV[col]:
        n = REV4[n]
    return n << 4 if COL_HIGH[col] else n


def display_list(board, cursor=None):
    """The 512 bytes the display routine reads: 2 players, 4 playfield bytes,
    64 rows (8 a row of squares, 48 used)."""
    dl = [0] * 512
    for i, byte in enumerate(board):
        col, row = i % W, i // W
        for s, rows in enumerate(square_rows(byte, i, cursor == i)):
            for k, n in enumerate(rows):
                dl[(s * 4 + COL_REG[col]) * 64 + row * 8 + k] |= place(n, col)
    return dl


# The lines of a row of squares: (player's lines, row of the eight, colour).
LINES = ([(0, 7, "N")] + [(s, k, "WE"[s]) for k in range(5) for s in (0, 1)]
         + [(0, 5, "0")] * 2 + [(0, 6, "1")] * 2 + [(1, 5, "2")] * 2 + [(1, 6, "3")] * 2
         + [(0, 7, "N"), (None, 0, " ")])
assert len(LINES) == 21


def screen(board, cursor=None):
    """126 lines of 32 blocks: ' ' or the colour's letter."""
    out = []
    for row in range(H):
        for s, k, colour in LINES:
            line = ""
            for col in range(W):
                i = row * W + col
                n = 0 if s is None else square_rows(board[i], i, cursor == i)[s][k]
                line += "".join(colour if n & (1 << b) else " " for b in range(4))
            out.append(line)
    return out


def sample():
    """The one-colour look test's sample position. Land nobody owns that is
    not beside a realm (corners count) is put back to not yet seen, so the
    picture shows that too."""
    board = list(B.sample())
    out = []
    for i, byte in enumerate(board):
        x, y = i % W, i // W
        near = any(board[ny * W + nx] & 0x30
                   for ny in range(max(0, y - 1), min(H, y + 2))
                   for nx in range(max(0, x - 1), min(W, x + 2)))
        out.append(byte | 0x40 if near else byte & 0x8F & ~0x40 & ~0x0C)
    return out


def status_text():
    return "RED P1  BLUE P2  LOOK 5 "


def square_text(byte, index):
    return B.square_text(byte, index)


def next_owner(byte, index):
    """Fire: nobody, player 1, player 2. Back to nobody, what stood there goes."""
    if index in (HOME1, HOME2) or not byte & 0x40:
        return byte
    owner = ((byte >> 4) & 3) + 1
    if owner == 3:
        return byte & 0xC3
    return (byte & 0xCF) | (owner << 4)


def next_thing(byte, index):
    """SELECT. Yours or the rival's: bare, farm, mine, fort. Nobody's: the
    next land, then not yet seen."""
    if index in (HOME1, HOME2):
        return byte
    if not byte & 0x40:
        return (byte & 0x80) | 0x40
    if byte & 0x30:
        return (byte & 0xF3) | ((byte + 4) & 0x0C)
    if byte & 3 == 3:
        return byte & 0x80
    return byte + 1


def dotbytes(values):
    return ", ".join("$%02X" % v for v in values)


def write(gen):
    os.makedirs(gen, exist_ok=True)
    with open(os.path.join(gen, "glyphs.inc"), "w") as f:
        f.write("; Made by tools/lines.py. Five bytes a letter, a row each. Bit 0 is the left block.\nGlyph\n")
        for g in GLYPHS:
            f.write("        .byte %s\n" % dotbytes(g))
        f.write("Rev4    .byte %s\n" % dotbytes(REV4))
        f.write("ColReg  .byte %s\n" % ", ".join(str(v) for v in COL_REG))
        f.write("ColRev  .byte %s\n" % dotbytes([0x80 * v for v in COL_REV]))
        f.write("ColHigh .byte %s\n" % dotbytes([0x80 * v for v in COL_HIGH]))
        f.write("ColKeep .byte %s\n" % dotbytes([0x0F if v else 0xF0 for v in COL_HIGH]))
        f.write("; Where in pbuf each land's bar goes: plain, hill, wood, water.\n")
        f.write("TerSlot .byte %s\n" % ", ".join(str(s * 8 + k) for s, k in LAND_SLOT))
        f.write("; This frame's colours, in the order of the variables.\n")
        f.write("Cols    .byte %s\n" % dotbytes([COLOURS[c] for c in COLOUR_ORDER]))
    s = sample()
    with open(os.path.join(gen, "sample.inc"), "w") as f:
        f.write("; Made by tools/lines.py.\nSample\n")
        for y in range(H):
            f.write("        .byte %s\n" % dotbytes(s[y * W:(y + 1) * W]))
        f.write('Status  .byte "%s"\n' % status_text())
        for label, words in (("Land8", B.LAND8), ("Thing5", B.THING5), ("Owner7", B.OWNER7)):
            f.write("%s\n" % label)
            for w in words:
                f.write('        .byte "%s"\n' % w)
        f.write('Seen12  .byte "%s"\n' % B.SEEN12)


if __name__ == "__main__":
    if "--board" in sys.argv:
        for line in screen(sample(), cursor=HOME1):
            print(line.rstrip())
    else:
        write(sys.argv[1])
