"""The colour game's picture, in one place: its pictures, numbers and
colours, the tables the cartridge is built from, and the model of the
screen the tests compare the cartridge with.

    python3 tools/screen.py build/gen     writes consts.inc, boardtab.inc and hudtab.inc
    python3 tools/screen.py --screen      prints a new game's screen

The screen is the HUD look test's (../hud-test), with the game's rules
under it. 160 TV lines:

    2    who is ahead: a bar from the middle, a block for each square more,
         leftwards in player 1's colour or rightwards in player 2's
    1    the turns left: 40 blocks, one fewer each turn, in the colour of
         the player whose turn it is
    1    dark
    126  the board, 21 lines a row of squares
    1    dark
    10   food, green, on the left; gold, yellow, on the right
    1    dark
    2    the price of the chosen action: a dash for each 5,
    1    dark
    2    and under them a dot for each 1 more
    1    dark
    10   the actions that can be done on the cursor's square, in the colour
         of the player whose turn it is
    1    a white bar under the chosen action
    1    dark

A row of squares is 21 lines: the cursor's bar, ten of the picture (a line
player 1's colour, a line player 2's), two for each kind of land, the
cursor's bar again and a dark line.

A square's byte is the game's: bits 0-1 the land, 2-3 what is built, 4-5
the owner, bit 6 seen by player 1.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOP = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(TOP, "game", "tools"))
import gen              # noqa: E402  the one-colour game's: lands, the opening, board_bytes
import game as M        # noqa: E402  the model, through gen

W, H = 8, 6
N = W * H
HOME1, HOME2 = 40, 7
TURNS = gen.new_game(2).turn_limit

# NTSC colours.
COLOURS = {"W": 0x46,   # player 1: red
           "E": 0x88,   # player 2: blue
           "N": 0x0E,   # the cursor and the marker: white
           "0": 0xC8,   # plain: green
           "1": 0xF6,   # hill: brown
           "2": 0xD4,   # wood: dark green
           "3": 0xAC,   # water: light blue
           "f": 0xCC,   # food: bright green
           "g": 0x1C}   # gold: yellow
# With the TV type switch at black and white: player 1 bright, player 2
# dim, and the lands told apart by where their bars sit.
BW = {"W": 0x0E, "E": 0x06, "N": 0x0E, "0": 0x08, "1": 0x06, "2": 0x04, "3": 0x0C, "f": 0x0C, "g": 0x0C}
COLOUR_ORDER = "WEN0123"


def colour(c, bw=False):
    if c == " ":
        return 0
    return BW[c] if bw else COLOURS[c]


# ---- the board ----

# What stands on a square: bare, farm, mine, fort, the home, and a square of
# the other player's that has not been seen. The house, the works and the
# tower are County Seat's colour test's.
PICTURES = [
    "... ##. ##. #.. #..",      # bare: a small flag on a pole, the claim
    "### #.# #.# #.# ###",      # a farm: a fenced field
    "#.. #.. #.# ### ###",      # a mine: works with a chimney
    "#.# ### ### ### ###",      # a fort: a tower with battlements
    ".#. ### ### #.# #.#",      # the home: a house
    "### ### ### ### ###",      # held, and not seen: a block
]
P_HOME, P_BLOCK = 4, 5
BAR = 0b0111            # the land's bar: 3 blocks
CAP = 0b1111            # the cursor's bar: all 4
ROW_LINES = 21
BLINES = H * ROW_LINES
# Which colour each line of a row of squares has.
LINE_PAT = "N" + "WE" * 5 + "00112233" + "N" + " "
assert len(LINE_PAT) == ROW_LINES
LAND_LINE = [11, 13, 15, 17]


def nib(row):
    """A row of blocks as a number: bit 0 is the left block."""
    return sum(1 << i for i, ch in enumerate(row) if ch == "#")


GLYPHS = [[nib(r) for r in g.split()] for g in PICTURES]


def square_lines(byte, index, over=False, cursor=False):
    """A square's 21 lines, each 4 blocks as a number."""
    out = [0] * ROW_LINES
    owner = (byte >> 4) & 3
    if byte & 0x40 or over:
        land = LAND_LINE[byte & 3]
        out[land] = out[land + 1] = BAR
        if owner:
            g = P_HOME if index in (HOME1, HOME2) else (byte >> 2) & 3
            for r in range(5):
                out[owner + 2 * r] = GLYPHS[g][r]
    elif owner == 2:                    # the rival's, where player 1 has not looked
        for r in range(5):
            out[2 + 2 * r] = GLYPHS[P_BLOCK][r]
    if cursor:
        out[0] = out[19] = CAP
    return out


# Where a square's 4 blocks are in the four playfield bytes of a line. The
# playfield is mirrored: PF1 and PF2 for the left half, then PF2 and PF1
# again for the right, and PF0 is left empty.
COL_REG = [0, 0, 1, 1, 2, 2, 3, 3]
COL_REV = [1, 1, 0, 0, 1, 1, 0, 0]
COL_HIGH = [1, 0, 0, 1, 1, 0, 0, 1]
REV4 = [int("{:04b}".format(n)[::-1], 2) for n in range(16)]


def place(n, col):
    if COL_REV[col]:
        n = REV4[n]
    return n << 4 if COL_HIGH[col] else n


def display_list(board, cursor=None, over=False, hide=None):
    """The 512 bytes the board is drawn from: four tables of 128, a byte a
    line. hide: a square that is flashing, and dark."""
    dl = [0] * 512
    for i, byte in enumerate(board):
        col, row = i % W, i // W
        lines = square_lines(byte, i, over, cursor == i)
        if hide == i:
            lines = [CAP if cursor == i and k in (0, 19) else 0 for k in range(ROW_LINES)]
        for k, n in enumerate(lines):
            dl[COL_REG[col] * 128 + row * ROW_LINES + k] |= place(n, col)
    return dl


def line_colours(bw=False):
    return [colour(c, bw) for c in LINE_PAT] * H


def board_screen(board, cursor=None, over=False):
    """126 lines of 32 blocks: ' ' or the colour's letter."""
    out = []
    for row in range(H):
        for k, c in enumerate(LINE_PAT):
            line = ""
            for col in range(W):
                i = row * W + col
                n = square_lines(board[i], i, over, cursor == i)[k]
                line += "".join(c if n & (1 << b) else " " for b in range(4))
            out.append(line)
    return out


# ---- the bars ----

# The actions, by the model's numbers: explore, claim, farm, mine, fort,
# attack, end the turn. Claim, farm, mine and fort are the board's pictures.
MENU = [
    "##. ..# .#. ... .#.",      # ?, explore
    PICTURES[0], PICTURES[1], PICTURES[2], PICTURES[3],
    ".#. .#. .#. ### .#.",      # attack: a sword
    "#.. .#. ..# .#. #..",      # >, end the turn
]
DIGITS = [
    "### #.# #.# #.# ###", ".#. ##. .#. .#. ###", "### ..# ### #.. ###", "### ..# ### ..# ###",
    "#.# #.# ### ..# ..#", "### #.. ### ..# ###", "### #.. ### #.# ###", "### ..# ..# ..# ..#",
    "### #.# ### #.# ###", "### #.# ### ..# ###",
]
DIGIT_GLYPHS = [[nib(r) for r in g.split()] for g in DIGITS]
FLASH = 48              # frames a square the player changed flashes
FLASH_RIVAL = 120       # and one the computer changed

HUD_N = 31
HB_MARK, HB_MENU, HB_DOTS, HB_FIVES, HB_DIGIT, HB_LOW, HB_TURN, HB_TOP = 1, 2, 13, 15, 17, 27, 29, 30
assert HB_LOW % 2 == 1      # the display routine tells a lower frame by this
# The menu and the numbers are ten bands of a line each: a row of their
# blocks is a lit line and then a line that is dark, as the board's are, or
# lit too when the picture is filled.
BAND_LINES = [0, 1] + [1] * 10 + [1, 2, 1, 2, 1] + [1] * 10 + [1, 0, 1, 2]
assert len(BAND_LINES) == HUD_N and sum(BAND_LINES[1:HB_LOW + 1]) == 29
# A band's colours as the cartridge keeps them, left half and right. 0 dark,
# $0E white, 2 whose turn it is, 4 player 1, 6 player 2, 8 food (player 1
# when the game is over), 10 gold (player 2 then). 1 more: a gap.
C_WHO, C_P1, C_P2, C_FOOD, C_GOLD, C_WHITE = 2, 4, 6, 8, 10, 0x0E


def gap(band):
    """A band that is dark unless the picture is filled: the line under a
    row of the menu's blocks or the numbers'."""
    return ((HB_MENU <= band < HB_MENU + 10 and (band - HB_MENU) % 2 == 0)
            or (HB_DIGIT <= band < HB_DIGIT + 10 and (band - HB_DIGIT) % 2 == 0))


def rom_code(band, side):
    if band == HB_MARK:
        c = C_WHITE
    elif HB_MENU <= band < HB_MENU + 10 or band == HB_TURN:
        c = C_WHO
    elif band in (HB_DOTS, HB_FIVES) or HB_DIGIT <= band < HB_DIGIT + 10:
        c = (C_FOOD, C_GOLD)[side]
    elif band == HB_TOP:
        c = (C_P1, C_P2)[side]
    else:
        c = 0
    return c + gap(band)


class View:
    """What the screen shows that the model's game does not hold."""

    def __init__(self, level=2):
        self.level = level              # 0: two people. 1 to 3: the computer is player 2
        self.cursor = HOME1
        self.act = 0                    # the chosen action
        self.filled = False
        self.bw = False
        self.thinking = False           # the computer's turn: no menu


def viewer(g, v):
    return g.player if v.level == 0 else 1


def offered(g, v):
    """The actions the menu shows: a set of the model's numbers."""
    if g.winner is not None or v.thinking:
        return set()
    x, y = v.cursor % W, v.cursor // W
    return {a for a, _, _ in g.moves_at(g.player, x, y)} | {M.PASS}


def price(g, v):
    """(gold?, how much) the chosen action costs, if the menu shows it."""
    if v.act not in offered(g, v) or v.act in (M.EXPLORE, M.PASS):
        return 0, 0
    food, gold = g.cost(g.player, (v.act, v.cursor % W, v.cursor // W))
    return (1, gold) if gold else (0, food)


def code_colour(code, g, v):
    """The colour a band's code is now: the cartridge's ColOf."""
    if code & 1 and not v.filled:
        return " "
    code &= 0xFE
    over = g.winner is not None
    c = {0: " ", C_WHITE: "N", C_WHO: "WE"[g.player - 1], C_P1: "W", C_P2: "E",
         C_FOOD: "W" if over else "f", C_GOLD: "E" if over else "g"}[code]
    if code == C_WHO and over:
        c = " WE"[g.winner] if g.winner else "N"
    return c


def band_blocks(g, v, band, all=False):
    """A band's 40 blocks, as a string of # and ."""
    row = ["."] * 40
    over = g.winner is not None

    def put(at, text):
        for k, ch in enumerate(text):
            row[at + k] = ch

    if band == HB_TOP:
        d = max(-20, min(20, g.count(1) - g.count(2)))
        if d > 0:
            put(20 - d, "#" * d)
        else:
            put(20, "#" * -d)
    elif band == HB_TURN:
        put(0, "#" * (40 if over else TURNS + 1 - g.turn))
    elif HB_DIGIT <= band < HB_DIGIT + 10:
        r = (HB_DIGIT + 9 - band) // 2
        p = viewer(g, v)
        pair = (g.count(1), g.count(2)) if over else (g.food[p], g.gold[p])
        for at, n in zip((4, 24), pair):
            if n >= 10:
                put(at, DIGITS[n // 10].split()[r])
            put(at + 4, DIGITS[n % 10].split()[r])
    elif band in (HB_FIVES, HB_DOTS):
        gold, n = price(g, v)
        text = "###." * min(4, n // 5) if band == HB_FIVES else "#." * (n % 5)
        put(24 if gold else 4, text)
    elif band == HB_MARK:
        if v.act in offered(g, v):
            put(4 + 4 * v.act, "####")
    elif HB_MENU <= band < HB_MENU + 10:
        r = (HB_MENU + 9 - band) // 2
        show = set(range(7)) if all else offered(g, v)
        for a in show:
            put(4 + 4 * a, MENU[a].split()[r])
    return "".join(row)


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


def hud_ram(g, v):
    """The 248 bytes the bars are drawn from: the two tables of colours,
    then the six of playfield bytes."""
    ram = [0] * (8 * HUD_N)
    for band in range(HUD_N):
        for side in (0, 1):
            ram[side * HUD_N + band] = colour(code_colour(rom_code(band, side), g, v), v.bw)
        for k, b in enumerate(six(band_blocks(g, v, band))):
            ram[(2 + k) * HUD_N + band] = b
    return ram


def full_screen(g, v, cursor=True):
    """159 lines of 40 blocks: ' ' or the colour's letter."""
    over = g.winner is not None

    def band_lines(band):
        blocks = band_blocks(g, v, band)
        left, right = (code_colour(rom_code(band, s), g, v) for s in (0, 1))
        line = "".join((left if k < 20 else right) if ch == "#" else " " for k, ch in enumerate(blocks))
        return [line] * BAND_LINES[band]
    out = band_lines(HB_TOP) + band_lines(HB_TURN) + [" " * 40]
    board = gen.board_bytes(g)
    out += ["    " + line + "    " for line in board_screen(board, v.cursor if cursor else None, over)]
    for band in range(HB_LOW, 0, -1):
        out += band_lines(band)
    return out


# ---- the title screen ----
#
# The same 160 lines as the game's. Where the board is: the name in big
# blocks, then one of the game's pictures with its word beside it, a new
# one every two seconds, then the first of the three choices. The other two
# are in the bars, where the game keeps its numbers and its menu.
#
#   1 PLAYER or 2 PLAYERS
#   PLAIN, SHREWD or SHARP: the rival, with one player. Nothing with two
#   the land's name
#
# The chosen line is white and the others dim.

BIG = {
    "S": "##### #.... ##### ....# #####", "T": "##### ..#.. ..#.. ..#.. ..#..",
    "A": ".###. #...# ##### #...# #...#", "K": "#...# #..#. ###.. #..#. #...#",
    "E": "##### #.... ####. #.... #####", "C": "##### #.... #.... #.... #####",
    "L": "#.... #.... #.... #.... #####", "I": "### .#. .#. .#. ###",
    "M": "#...# ##.## #.#.# #...# #...#", "&": ".##.. #..#. .##.# #..#. .##.#",
}
# The words: (text, first block, first line, lines a row, lit lines a row, colour).
TITLE_WORDS = [("STAKE", 0, 4, 6, 5, "W"), ("&", 14, 36, 3, 3, "N"), ("CLAIM", 5, 52, 6, 5, "E")]

# The small letters: five rows, three blocks wide but for M, N and W.
FONT = {
    "A": ".#. #.# ### #.# #.#", "B": "##. #.# ##. #.# ##.", "C": "### #.. #.. #.. ###",
    "D": "##. #.# #.# #.# ##.", "E": "### #.. ##. #.. ###", "F": "### #.. ##. #.. #..",
    "G": "### #.. #.# #.# ###", "H": "#.# #.# ### #.# #.#", "I": "### .#. .#. .#. ###",
    "K": "#.# #.# ##. #.# #.#", "L": "#.. #.. #.. #.. ###",
    "M": "#...# ##.## #.#.# #...# #...#", "N": "#..# ##.# #.## #..# #..#",
    "O": "### #.# #.# #.# ###", "P": "### #.# ### #.. #..", "R": "### #.# ##. #.# #.#",
    "S": "### #.. ### ..# ###", "T": "### .#. .#. .#. .#.", "U": "#.# #.# #.# #.# ###",
    "V": "#.# #.# #.# #.# .#.", "W": "#...# #...# #.#.# ##.## #...#",
    "X": "#.# #.# .#. #.# #.#", "Y": "#.# #.# .#. .#. .#.",
    "1": DIGITS[1], "2": DIGITS[2],
}


def text_rows(text):
    """A word in the small letters: five strings of # and ."""
    rows = [""] * 5
    for i, ch in enumerate(text):
        g = ["", "", "", "", ""] if ch == " " else FONT[ch].split()     # a space is one block more between letters
        for r in range(5):
            rows[r] += ("." if i else "") + g[r]
    return rows


# The pictures and their words, shown in turn.
ANIM = [(PICTURES[P_HOME], "HOME"), (MENU[0], "EXPLORE"), (MENU[1], "CLAIM"), (MENU[2], "FARM"),
        (MENU[3], "MINE"), (MENU[4], "FORT"), (MENU[5], "ATTACK"), (MENU[6], "END")]
ANIM_AT, PLAYERS_AT = 4 * ROW_LINES + 6, 5 * ROW_LINES + 5      # their first lines
PLAYERS = ["1 PLAYER", "2 PLAYERS"]
# Player 2, by SET's low two bits: 0 shrewd, 1 sharp, 2 a person, 3 plain.
RIVALS = {3: "PLAIN", 0: "SHREWD", 1: "SHARP", 2: ""}
# The lands' names, after what they are made of. LAND_NAMES[n] is land n + 1.
LAND_NAMES = ["HIGHLANDS", "GROVES", "COMMON", "RIDGES", "MEADOWS", "FENS", "DEEPWOOD", "PRAIRIE",
              "DOWNS", "FOOTHILLS", "WILDWOOD", "IRONHILLS", "DRYWOOD", "FOREST", "THICKET", "LAKELAND",
              "FARMLAND", "PINES", "TIMBER", "STEPPE", "RIVERS", "HEARTLAND", "MARSHES", "CRAGS",
              "BAYOU", "FRONTIER", "WILDS", "MIRE", "PASTURES", "FIELDS", "DELTA", "LOWLANDS"]
NLANDS = len(gen.LANDS)
assert len(LAND_NAMES) == NLANDS == len(set(LAND_NAMES))
TITLE_ORDER = "WEN" + "g" + "D"         # the title's colours, in the order of its table; 7 is dark
COLOURS["D"], BW["D"] = 0x86, 0x06      # a line that is not the chosen one
T_ANIM = 128                            # frames a picture and its word stay


class Title:
    """What the title screen shows."""

    def __init__(self, set_byte=0, opt=0, item=0):
        self.set, self.opt, self.item = set_byte, opt, item
        self.bw = self.filled = False

    @property
    def who(self):
        return self.set & 3

    @property
    def land(self):
        return (self.set >> 2) & 31


def anim_rows(item):
    pic, word = ANIM[item]
    return [p + ".." + w for p, w in zip(pic.split(), text_rows(word))]


def title_picture(t):
    """126 lines of 32 blocks, ' ' or the colour's letter."""
    rows = [[" "] * 32 for _ in range(BLINES)]
    for text, x, y, step, lit, c in TITLE_WORDS:
        for ch in text:
            glyph = BIG[ch].split()
            for r, bits in enumerate(glyph):
                for k in range(lit):
                    for i, b in enumerate(bits):
                        if b == "#":
                            rows[y + r * step + k][x + i] = c
            x += len(glyph[0]) + 1
    for at, text, c in ((ANIM_AT, anim_rows(t.item), "g"),
                        (PLAYERS_AT, text_rows(PLAYERS[t.who == 2]), "N" if t.opt == 0 else "D")):
        for r, bits in enumerate(text):
            assert len(bits) <= 32, bits
            for i, b in enumerate(bits):
                if b == "#":
                    rows[at + 2 * r][i] = c
    return ["".join(r) for r in rows]


def title_dl(t):
    """The 512 bytes the title's picture is drawn from, as display_list's."""
    dl = [0] * 512
    for y, line in enumerate(title_picture(t)):
        for col in range(W):
            n = sum(1 << b for b in range(4) if line[col * 4 + b] != " ")
            dl[COL_REG[col] * 128 + y] |= place(n, col)
    return dl


def title_static_codes():
    """The colour of each line of the first five rows, as a place in TITLE_ORDER (7: dark)."""
    out = []
    for y, line in enumerate(title_picture(Title())[:5 * ROW_LINES]):
        cs = set(line) - {" "}
        assert len(cs) <= 1, "a line of the title has two colours"
        out.append(TITLE_ORDER.index(cs.pop()) if cs else 7)
    for y in range(4 * ROW_LINES, 5 * ROW_LINES):   # the row of the picture and its word: all one colour
        out[y] = TITLE_ORDER.index("g")
    return out


def title_colours(t):
    codes = title_static_codes() + [TITLE_ORDER.index("N" if t.opt == 0 else "D")] * ROW_LINES
    return [0 if c == 7 else colour(TITLE_ORDER[c], t.bw) for c in codes]


def title_opt(band):
    """Which choice a band of the bars is part of: 1, 2 or None."""
    if HB_DIGIT <= band < HB_DIGIT + 10:
        return 1
    if HB_MENU <= band < HB_MENU + 10:
        return 2
    return None


def title_band(t, band):
    row = ["."] * 40
    o = title_opt(band)
    if o:
        text = text_rows(RIVALS[t.who] if o == 1 else LAND_NAMES[t.land])
        r = ((HB_DIGIT if o == 1 else HB_MENU) + 9 - band) // 2
        assert len(text[r]) <= 36, text[r]
        for k, ch in enumerate(text[r]):
            row[4 + k] = ch
    return "".join(row)


def title_hud(t):
    """The 248 bytes the title's bars are drawn from."""
    ram = [0] * (8 * HUD_N)
    for band in range(HUD_N):
        o = title_opt(band)
        c = 0
        if o and (t.filled or not gap(band)):
            c = colour("N" if t.opt == o else "D", t.bw)
        ram[band] = ram[HUD_N + band] = c
        for k, b in enumerate(six(title_band(t, band))):
            ram[(2 + k) * HUD_N + band] = b
    return ram


def title_screen(t=None):
    """159 lines of 40 blocks: ' ' or the colour's letter."""
    t = t or Title()

    def band_lines(band):
        o = title_opt(band)
        c = " " if not o or gap(band) else ("N" if t.opt == o else "D")
        line = "".join(c if ch == "#" else " " for ch in title_band(t, band))
        return [line] * BAND_LINES[band]
    out = band_lines(HB_TOP) + band_lines(HB_TURN) + [" " * 40]
    out += ["    " + line + "    " for line in title_picture(t)]
    for band in range(HB_LOW, 0, -1):
        out += band_lines(band)
    return out


def write_title(out):
    with open(os.path.join(out, "titletab.inc"), "w") as f:
        f.write("; Made by tools/screen.py, for the title's slice.\n")
        f.write("; The name, 21 bytes a piece: for each of the first four rows of 21 lines, each of the\n")
        f.write("; four playfield bytes. Then the colour of each line of the first five rows, as a place in TCols.\n")
        dl = title_dl(Title())
        f.write("TitlePic\n")
        for row in range(4):
            for reg in range(4):
                f.write("        .byte %s\n" % dotbytes(dl[reg * 128 + row * ROW_LINES:reg * 128 + (row + 1) * ROW_LINES]))
        codes = title_static_codes()
        f.write("TitleLine\n")
        for row in range(5):
            f.write("        .byte %s\n" % ", ".join(str(c) for c in codes[row * ROW_LINES:(row + 1) * ROW_LINES]))
        cols = lambda table: dotbytes([table[c] for c in TITLE_ORDER] + [0, 0, 0])     # noqa: E731
        f.write("; The colours: player 1, player 2, white, gold, dim, and dark. Black and white's, then colour's.\n")
        f.write("TCols   .byte %s\n        .byte %s\n" % (cols(BW), cols(COLOURS)))
        f.write("T_WHITE = %d\nT_DIM   = %d\n" % (TITLE_ORDER.index("N"), TITLE_ORDER.index("D")))
        f.write("TRowTop .byte %s\n" % ", ".join(str(r * ROW_LINES) for r in range(H)))
        codes = [2 * (title_opt(band) or 0) + (1 if title_opt(band) and gap(band) else 0) for band in range(HUD_N)]
        f.write("; Each band of the bars: 0 dark, or twice the number of its choice, and 1 more for a gap.\n")
        f.write("THudC   .byte %s\n" % ", ".join(str(c) for c in codes))
        f.write("T_ANIM  = %d\n" % T_ANIM)
    with open(os.path.join(out, "titletext.inc"), "w") as f:
        f.write("; Made by tools/screen.py, for the title's words' slice.\n")

        def board_text(rows):
            """Five rows of up to 32 blocks as 20 bytes: each playfield byte's five rows."""
            out = []
            assert max(len(r) for r in rows) <= 32, rows
            for reg in range(4):
                for r in range(5):
                    line = rows[r].ljust(32, ".")
                    out.append(sum(place(sum(1 << b for b in range(4) if line[col * 4 + b] == "#"), col)
                                   for col in range(W) if COL_REG[col] == reg))
            return out

        def bar_text(text):
            """A word in the bars, from block 4, as 25 bytes: each of five playfield bytes' five rows."""
            rows = [("...." + r).ljust(40, ".") for r in text_rows(text)]
            return [six(rows[r])[k] for k in range(1, 6) for r in range(5)]
        f.write("; A picture and its word, 20 bytes each: for each of the four playfield bytes, five rows.\nAnimPic\n")
        for item in range(len(ANIM)):
            f.write("        .byte %s\n" % dotbytes(board_text(anim_rows(item))))
        f.write("; 1 PLAYER and 2 PLAYERS, the same way.\nPlayersPic\n")
        for text in PLAYERS:
            f.write("        .byte %s\n" % dotbytes(board_text(text_rows(text))))
        f.write("; The rival, 25 bytes each: for each of five playfield bytes, five rows. Plain, shrewd, sharp, and nothing.\nRivalPic\n")
        for who in (3, 0, 1, 2):
            f.write("        .byte %s\n" % dotbytes(bar_text(RIVALS[who])))
        f.write("; The lands' names, the same way.\n")
        for n, name in enumerate(LAND_NAMES):
            f.write("Land%d   .byte %s\n" % (n, dotbytes(bar_text(name))))
        f.write("LandLo  .byte %s\n" % ", ".join("<Land%d" % n for n in range(NLANDS)))
        f.write("LandHi  .byte %s\n" % ", ".join(">Land%d" % n for n in range(NLANDS)))
        f.write("Mul20   .byte %s\n" % ", ".join(str(20 * n) for n in range(len(ANIM))))
        f.write("Mul25   .byte 0, 25, 50, 75\n")
        f.write("N_ANIM  = %d\n" % len(ANIM))


def dotbytes(values):
    return ", ".join("$%02X" % b for b in values)


def write(out):
    os.makedirs(out, exist_ok=True)
    g, v = gen.new_game(2), View()
    with open(os.path.join(out, "consts.inc"), "w") as f:
        f.write("; Made by tools/screen.py.\n")
        f.write("FLASH   = %d\nFLASH_RIVAL = %d\n" % (FLASH, FLASH_RIVAL))
        f.write("C_WHO   = %d\nC_WHITE = %d\n" % (C_WHO, C_WHITE))
        f.write("; The board's colours: black and white's, then colour's.\n")
        f.write("    MAC COLS\n        .byte %s, 0\n        .byte %s, 0\n    ENDM\n"
                % (dotbytes([BW[c] for c in COLOUR_ORDER]), dotbytes([COLOURS[c] for c in COLOUR_ORDER])))
        f.write("; How many TV lines each band of the bars is shown for.\n")
        f.write("    MAC BANDLINES\n        .byte %s\n    ENDM\n" % ", ".join(str(n) for n in BAND_LINES))
    with open(os.path.join(out, "boardtab.inc"), "w") as f:
        f.write("; Made by tools/screen.py, for the board's slice.\n")
        f.write("; The board's pictures: five bytes each, a row each. Bit 0 is the left block.\nGlyph\n")
        for gl in GLYPHS:
            f.write("        .byte %s\n" % dotbytes(gl))
        f.write("Rev4    .byte %s\n" % dotbytes(REV4))
        f.write("ColReg  .byte %s\n" % ", ".join(str(n) for n in COL_REG))
        f.write("ColRev  .byte %s\n" % dotbytes([0x80 * n for n in COL_REV]))
        f.write("ColHigh .byte %s\n" % dotbytes([0x80 * n for n in COL_HIGH]))
        f.write("ColKeep .byte %s\n" % dotbytes([0x0F if n else 0xF0 for n in COL_HIGH]))
        f.write("RowTop  .byte %s\n" % ", ".join(str(r * ROW_LINES) for r in range(H)))
        f.write("LandLine .byte %s\n" % ", ".join(str(n) for n in LAND_LINE))
        f.write("; Which colour each line of a row of squares has, and the colours: black and white's, then colour's.\n")
        f.write("LinePat .byte %s\n" % ", ".join(str((COLOUR_ORDER + " ").index(c)) for c in LINE_PAT))
        f.write("Cols    COLS\n")
    write_title(out)
    with open(os.path.join(out, "hudtab.inc"), "w") as f:
        f.write("; Made by tools/screen.py, for the bars' slice.\n")
        f.write("; The bars' colours: player 1, player 2, food, gold; then black and white's.\n")
        f.write("BarCols .byte %s\n" % dotbytes([COLOURS[c] for c in "WEfg"] + [BW[c] for c in "WEfg"]))
        f.write("; The numbers: five bytes each, a row each, the left block in bit 3.\nDigit\n")
        for gl in DIGIT_GLYPHS:
            f.write("        .byte %s\n" % dotbytes([REV4[n] for n in gl]))
        f.write("; Each band's colour, as a code (tools/screen.py, rom_code): the left halves, then the right.\n")
        f.write("HudCL   .byte %s\n" % dotbytes([rom_code(b, 0) for b in range(HUD_N)]))
        f.write("HudCR   .byte %s\n" % dotbytes([rom_code(b, 1) for b in range(HUD_N)]))
        what = []
        for k in (1, 2, 3, 4):
            for band in range(HB_MENU, HB_MENU + 10, 2):
                what.append(six(band_blocks(g, v, band, all=True))[k])
                assert what[-1] == six(band_blocks(g, v, band + 1, all=True))[k]
        for band in range(HB_MENU, HB_MENU + 10):
            assert six(band_blocks(g, v, band, all=True))[0] == six(band_blocks(g, v, band, all=True))[5] == 0
        f.write("; The menu's blocks: a table's five rows, the bottom one first, then the next table's.\n")
        f.write("MenuV   .byte %s\n" % dotbytes(what))
        mx, mv, ma = [], [], []
        for a in range(7):
            blocks = "." * (4 + 4 * a) + "####" + "." * 40
            (k, b), = [(k, b) for k, b in enumerate(six(blocks[:40])) if b]
            mx.append((2 + k) * HUD_N + HB_MARK)
            mv.append(b)
            ma.append(k - 1)
        f.write("; The marker under action n: where its byte is, the byte, and which of the menu's four tables.\n")
        f.write("MarkX   .byte %s\n" % ", ".join(str(n) for n in mx))
        f.write("MarkV   .byte %s\n" % dotbytes(mv))
        f.write("MarkA   .byte %s\n" % ", ".join(str(n) for n in ma))
        f.write("ActBit  .byte $01, $02, $04, $08, $10, $20, $40\n")
        f.write("BarLo   .byte %s\n" % dotbytes([(1 << k) - 1 for k in range(9)]))
        f.write("BarHi   .byte %s\n" % dotbytes([(0xFF << (8 - k)) & 0xFF for k in range(9)]))


if __name__ == "__main__":
    if "--title" in sys.argv:
        for line in title_screen():
            print(line.rstrip())
    elif "--screen" in sys.argv:
        for line in full_screen(gen.new_game(2), View()):
            print(line.rstrip())
    else:
        write(sys.argv[1])
