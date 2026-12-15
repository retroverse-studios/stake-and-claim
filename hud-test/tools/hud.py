"""The HUD look test's letters, numbers, colours and sample position, in one
place.

    python3 tools/hud.py build/gen     writes glyphs.inc and sample.inc
    python3 tools/hud.py --board       prints the sample screen

Also the model the test compares the cartridge with.

The sixth look test. The board is the fifth's (lines-test): letters made of
playfield blocks on black, red for player 1 and blue for player 2 on TV
lines that take turns, and under each letter a bar in the land's colour.
What is new is everything round the board. The two lines of small text are
gone, and in their place are bars made of the same blocks, the way County
Seat's colour test draws its bars: the playfield in score mode, where the
left half of a line has one colour and the right half another.

    2    the turns left: 40 blocks, one fewer each turn, in the colour of
         the player whose turn it is
    1    dark
    126  the board, 21 lines a row of squares
    1    dark
    10   food, green, on the left; gold, yellow, on the right, lit on every
         other line as the board is
    3    dark
    2    the price of the chosen action for the square under the cursor: a
         dot is 1 and a dash is 5, under the number it is paid from
    3    dark
    10   the actions that can be done on the cursor's square: claim, farm,
         mine, fort, attack, explore, end turn, in the colour of the
         player whose turn it is, lit on every other line as the board is
    1    a white bar under the chosen action
    1    dark

A square's byte is the game's: bits 0-1 the land, 2-3 what is built,
4-5 the owner, bit 6 seen.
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
           "3": 0xAC,   # water: light blue
           "f": 0xCC,   # food: bright green
           "g": 0x1C}   # gold: yellow
COLOUR_ORDER = "WEN0123"
# With the TV type switch at black and white: player 1 bright, player 2
# dim, and the lands told apart by where their bars sit. The bars' colours
# keep their brightness and lose their colour.
BW = {"W": 0x0E, "E": 0x06, "N": 0x0E, "0": 0x08, "1": 0x06, "2": 0x04, "3": 0x0C}


def colour(c, bw=False):
    if c == " ":
        return 0
    if not bw:
        return COLOURS[c]
    return BW[c] if c in BW else COLOURS[c] & 0x0F

# What stands on a square you own: bare, farm, mine, fort, and the home.
# Pictures, not letters. The house, the works and the tower are County
# Seat's colour test's.
LETTERS = [
    "... ##. ##. #.. #..",      # bare: a small flag on a pole, the claim
    "### #.# #.# #.# ###",      # a farm: a fenced field
    "#.. #.. #.# ### ###",      # a mine: works with a chimney
    "#.# ### ### ### ###",      # a fort: a tower with battlements
    ".#. ### ### #.# #.#",      # the home: a house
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


# ---- the bars ----

# What the button can do, in the menu's order.
CLAIM, FARM, MINE, FORT, ATTACK, EXPLORE, END = range(7)
MENU = LETTERS[:4] + [
    ".#. .#. .#. ### .#.",      # attack: a sword
    "##. ..# .#. ... .#.",      # ?, explore
    "#.. .#. ..# .#. #..",      # >, end the turn
]
MENU_GLYPHS = [[nib(r) for r in g.split()] for g in MENU]
DIGITS = [
    "### #.# #.# #.# ###", ".#. ##. .#. .#. ###", "### ..# ### #.. ###", "### ..# ### ..# ###",
    "#.# #.# ### ..# ..#", "### #.. ### ..# ###", "### #.. ### #.# ###", "### ..# ..# ..# ..#",
    "### #.# ### #.# ###", "### #.# ### ..# ###",
]
DIGIT_GLYPHS = [[nib(r) for r in g.split()] for g in DIGITS]
ACT_COST = [2, 3, 3, 4, 4, 0, 0]
ACT_GOLD = [0, 1, 1, 1, 1, 0, 0]       # paid in food (0) or gold (1)
TURNS = 40
INCOME = 2                              # food and gold at the start of a turn
STORE_MAX = 99
FLASH = 48                              # frames a changed square flashes

HUD_N = 28
HB_MARK2, HB_MENU, HB_PRICE, HB_DIGIT, HB_LOW, HB_TOP = 1, 2, 13, 15, 25, 27
# The menu and the numbers are ten bands of a line each: a row of their
# blocks is a lit line and then a line that is dark, as the board's are, or
# lit too when the picture is filled.
BAND_LINES = [0, 1] + [1] * 10 + [3, 2, 3] + [1] * 10 + [1, 0, 2]
BAND_COL = ["  ", "NN"] + ["  "] * 10 + ["  ", "fg", "  "] + ["fg"] * 10 + ["  ", "  ", "  "]
assert len(BAND_LINES) == len(BAND_COL) == HUD_N
assert sum(BAND_LINES[1:HB_LOW + 1]) == 30


class State:
    def __init__(self):
        self.board = sample()
        self.cursor = HOME1
        self.act = CLAIM
        self.who = 0                    # 0: player 1's turn
        self.left = TURNS
        self.food = [12, 9]
        self.gold = [16, 14]
        self.bw = False
        self.filled = False


def price(st):
    """(gold?, how much) the chosen action costs on the cursor's square."""
    byte = st.board[st.cursor]
    n = ACT_COST[st.act]
    if st.act == ATTACK:
        if byte & 3 == 2:
            n += 2
        if byte & 0x0C == 0x0C:
            n += 6
    return ACT_GOLD[st.act], n


def result(st, act):
    """The cursor's square after the action, or None if the action is not
    allowed there or the player cannot pay. Ending the turn is always allowed."""
    i, byte = st.cursor, st.board[st.cursor]
    if act == END:
        return byte
    keep = st.act
    st.act = act
    gold, n = price(st)
    st.act = keep
    if (st.gold if gold else st.food)[st.who] < n:
        return None
    mine = (st.who + 1) << 4
    owner = byte & 0x30
    home = i in (HOME1, HOME2)
    if act == CLAIM:
        return None if not byte & 0x40 or owner else byte | mine
    if act == ATTACK:
        return None if not owner or owner == mine or home else (byte & 0xC3) | mine
    if act == EXPLORE:
        return None if byte & 0x40 else byte | 0x40
    if owner != mine or home or (byte >> 2) & 3 == act:
        return None
    return (byte & 0xF3) | (act << 2)


def select(st, step=1):
    """Fire held and the stick pushed right: the next action that can be
    done here. Left: the one before."""
    while True:
        st.act = (st.act + step) % 7
        if result(st, st.act) is not None:
            return


def fire(st):
    """The button. True if something was done."""
    if st.act == END:
        st.who ^= 1
        if st.who == 0:
            st.left = st.left - 1 or TURNS
        st.food[st.who] = min(STORE_MAX, st.food[st.who] + INCOME)
        st.gold[st.who] = min(STORE_MAX, st.gold[st.who] + INCOME)
        return True
    byte = result(st, st.act)
    if byte is None:
        return False
    gold, n = price(st)
    (st.gold if gold else st.food)[st.who] -= n
    st.board[st.cursor] = byte
    return True


def price_blocks(n):
    """Dashes of three blocks for fives, then dots: 16 blocks at most."""
    out = "###." * (n // 5) + "#." * (n % 5)
    return (out + "." * 16)[:16]


def band_blocks(st, band, all=False):
    """A band's 40 blocks, as a string of # and ."""
    row = ["."] * 40

    def put(at, text):
        for k, ch in enumerate(text):
            row[at + k] = ch

    if band == HB_TOP:
        put(0, "#" * st.left)
    elif HB_DIGIT <= band < HB_DIGIT + 10:
        r = (HB_DIGIT + 9 - band) // 2
        for at, n in ((4, st.food[st.who]), (24, st.gold[st.who])):
            if n >= 10:
                put(at, DIGITS[n // 10].split()[r])
            put(at + 4, DIGITS[n % 10].split()[r])
    elif band == HB_PRICE:
        gold, n = price(st)
        put(24 if gold else 4, price_blocks(n))
    elif band == HB_MARK2:
        put(4 + 4 * st.act, "####")
    elif HB_MENU <= band < HB_MENU + 10:
        r = (HB_MENU + 9 - band) // 2
        for a, g in enumerate(MENU):
            if all or result(st, a) is not None:
                put(4 + 4 * a, g.split()[r])
    return "".join(row)


def band_colours(st, band):
    if band == HB_TOP:
        return "WE"[st.who] * 2
    if gap(band) and not st.filled:
        return "  "
    if HB_MENU <= band < HB_MENU + 10:      # the menu, in the colour of whose turn it is
        return "WE"[st.who] * 2
    return BAND_COL[band]


def gap(band):
    """A band that is dark unless the picture is filled: the line under a
    row of the menu's blocks or the numbers'."""
    return ((HB_MENU <= band < HB_MENU + 10 and (band - HB_MENU) % 2 == 0)
            or (HB_DIGIT <= band < HB_DIGIT + 10 and (band - HB_DIGIT) % 2 == 0))


def rom_colour(band, side):
    """A band's byte in the cartridge's table of colours: the colour, or 2
    for the colour of whose turn it is, and 1 more for a gap."""
    who = band == HB_TOP or HB_MENU <= band < HB_MENU + 10
    return (2 if who else colour(BAND_COL[band][side])) + gap(band)


def six(blocks):
    """40 blocks as the six playfield bytes: PF0 shows bits 4 to 7, PF1 bits
    7 down to 0, PF2 bits 0 to 7, and the same again for the right half."""
    out = []
    for h in (0, 20):
        b = [ch == "#" for ch in blocks[h:h + 20]]
        out.append(sum(1 << (4 + k) for k in range(4) if b[k]))
        out.append(sum(1 << (7 - k) for k in range(8) if b[4 + k]))
        out.append(sum(1 << k for k in range(8) if b[12 + k]))
    return out


def hud_ram(st):
    """The 252 bytes the bars are drawn from: nine tables of HUD_N."""
    ram = [0] * (9 * HUD_N)
    for band in range(HUD_N):
        for k, v in enumerate(six(band_blocks(st, band))):
            ram[k * HUD_N + band] = v
        ram[6 * HUD_N + band] = BAND_LINES[band]
        left, right = band_colours(st, band)
        ram[7 * HUD_N + band] = colour(left, st.bw)
        ram[8 * HUD_N + band] = colour(right, st.bw)
    return ram


def full_screen(st, cursor=True):
    """159 lines of 40 blocks: ' ' or the colour's letter."""
    def band_lines(band):
        blocks, (left, right) = band_blocks(st, band), band_colours(st, band)
        line = "".join((left if k < 20 else right) if ch == "#" else " " for k, ch in enumerate(blocks))
        return [line] * BAND_LINES[band]
    out = band_lines(HB_TOP) + [" " * 40]
    out += ["    " + line + "    " for line in screen(st.board, st.cursor if cursor else None)]
    for band in range(HB_LOW, 0, -1):
        out += band_lines(band)
    return out


def dotbytes(values):
    return ", ".join("$%02X" % v for v in values)


def write(gen):
    os.makedirs(gen, exist_ok=True)
    with open(os.path.join(gen, "glyphs.inc"), "w") as f:
        f.write("; Made by tools/hud.py. Five bytes a letter, a row each. Bit 0 is the left block.\nGlyph\n")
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
        f.write("        .byte %s\n" % dotbytes([BW[c] for c in COLOUR_ORDER]))
        f.write("WhoBW   .byte %s\n" % dotbytes([BW["W"], BW["E"]]))
        f.write("; The numbers: five bytes each, a row each, the left block in bit 3.\nDigit\n")
        for g in DIGIT_GLYPHS:
            f.write("        .byte %s\n" % dotbytes([REV4[n] for n in g]))
        st = State()
        f.write("; The bars. Where a byte goes is its place in the bars' page of cartridge RAM.\n")
        f.write("HudLines .byte %s\n" % ", ".join(str(v) for v in BAND_LINES))
        f.write("HudCL   .byte %s\n" % dotbytes([rom_colour(b, 0) for b in range(HUD_N)]))
        f.write("HudCR   .byte %s\n" % dotbytes([rom_colour(b, 1) for b in range(HUD_N)]))
        what = []
        for k in (1, 2, 3, 4):
            for band in range(HB_MENU, HB_MENU + 10, 2):
                what.append(six(band_blocks(st, band, all=True))[k])
                assert what[-1] == six(band_blocks(st, band + 1, all=True))[k]
        for band in range(HB_MENU, HB_MENU + 10):
            assert six(band_blocks(st, band, all=True))[0] == six(band_blocks(st, band, all=True))[5] == 0
        f.write("MENU_N  = %d\n" % len(what))
        f.write("; The menu's blocks: a table's five rows, the bottom one first, then the next table's.\n")
        f.write("MenuV   .byte %s\n" % dotbytes(what))
        f.write("MarkClr .byte %s\n" % ", ".join(str(k * HUD_N + band)
                                                 for band in (HB_MARK2,) for k in (1, 2, 3, 4)))
        mx, mv, ma = [], [], []
        for a in range(7):
            st.act = a
            (k, v), = [(k, v) for k, v in enumerate(six(band_blocks(st, HB_MARK2))) if v]
            mx.append(k * HUD_N + HB_MARK2)
            mv.append(v)
            ma.append(k - 1)
        f.write("MarkX   .byte %s\n" % ", ".join(str(v) for v in mx))
        f.write("MarkA   .byte %s\n" % ", ".join(str(v) for v in ma))
        f.write("MarkV   .byte %s\n" % dotbytes(mv))
        f.write("ActCost .byte %s\n" % ", ".join(str(v) for v in ACT_COST))
        f.write("ActCur  .byte %s\n" % ", ".join(str(v) for v in ACT_GOLD))
        f.write("TurnX   .byte %s\n" % ", ".join(str(k * HUD_N + HB_TOP) for k in range(6)))
        f.write("TurnCap .byte 4, 8, 8, 4, 8, 8\n")
        f.write("TurnKind .byte 0, 1, 2, 0, 1, 2\n")
        f.write("BarLo   .byte %s\n" % dotbytes([(1 << k) - 1 for k in range(9)]))
        f.write("BarHi   .byte %s\n" % dotbytes([(0xFF << (8 - k)) & 0xFF for k in range(9)]))
        f.write("WhoCol  .byte %s\n" % dotbytes([COLOURS["W"], COLOURS["E"]]))
        f.write("WhoOwn  .byte $10, $20\n")
        st = State()
        f.write("Start   .byte %s\n" % ", ".join(str(v) for v in st.food + st.gold))
        f.write("TURNS   = %d\nINCOME  = %d\nSTORE_MAX = %d\nFLASH   = %d\n" % (TURNS, INCOME, STORE_MAX, FLASH))
    s = sample()
    with open(os.path.join(gen, "sample.inc"), "w") as f:
        f.write("; Made by tools/hud.py.\nSample\n")
        for y in range(H):
            f.write("        .byte %s\n" % dotbytes(s[y * W:(y + 1) * W]))


if __name__ == "__main__":
    if "--board" in sys.argv:
        for line in full_screen(State()):
            print(line.rstrip())
    else:
        write(sys.argv[1])
