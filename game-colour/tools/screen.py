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
# Two pages, on a display routine of their own (TitleKernel). 160 lines:
#
#   3    dark, while the two players are put in place
#   84   four rows of 21 lines in playfield blocks, as the board's: the
#        name on the title, a heading on the settings
#   70   five lines of small letters, 14 lines each: 4 dark, then five rows
#        of dots, each two lines tall
#   3    dark
#
# On the title the fourth line of letters is a picture instead: one of the
# game's, in playfield blocks as the game shows it, 13 lines after a dark one.
#
# The small letters are the two players, each shown three times: 48 dots
# in the middle of the screen, a colour clock a dot, where a playfield
# block is four. A line is centred in them.
#
#   The title: START, SETTINGS, and at the bottom one of the game's
#   pictures with its word under it, a new one every two seconds.
#   The settings: one or two people, the rival's level (with one player),
#   the fog, the sound, and the land's name.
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
    "O": "### #.# #.# #.# ###", "P": "### #.# ### #.. #..", "Q": "### #.# #.# ### ..#", "R": "### #.# ##. #.# #.#",
    "S": "### #.. ### ..# ###", "T": "### .#. .#. .#. .#.", "U": "#.# #.# #.# #.# ###",
    "V": "#.# #.# #.# #.# .#.", "W": "#...# #...# #.#.# ##.## #...#",
    "X": "#.# #.# .#. #.# #.#", "Y": "#.# #.# .#. .#. .#.",
    "1": DIGITS[1], "2": DIGITS[2],
}


# The pictures and their words, shown in turn.
PERSON = ".#. ### .#. #.# #.#"
ANIM = [(PICTURES[P_HOME], "HOME"), (MENU[0], "EXPLORE"), (MENU[1], "CLAIM"), (MENU[2], "FARM"),
        (MENU[3], "MINE"), (MENU[4], "FORT"), (MENU[5], "ATTACK"), (MENU[6], "END TURN")]
# The rival's level, by SET's low two bits: 0 shrewd, 1 sharp, 2 a person, 3 plain.
LEVELS = {3: "EASY", 0: "NORMAL", 1: "HARD"}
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
SET_FOG_OFF = 0x80                      # SET's top bit: the whole land is seen from the start


def text_rows(text):
    """A word in the small letters: five strings of # and ."""
    rows = [""] * 5
    for i, ch in enumerate(text):
        g = ["."] * 5 if ch == " " else FONT[ch].split()        # a space is two dots more between letters
        for r in range(5):
            rows[r] += ("." if i else "") + g[r]
    return rows


def picture_rows(pics, word=""):
    """Pictures side by side, and a word after them."""
    rows = [""] * 5
    for i, pic in enumerate(pics):
        for r, bits in enumerate(pic.split()):
            rows[r] += ("." if i else "") + bits
    if word:
        rows = [a + ".." + b for a, b in zip(rows, text_rows(word))]
    return rows


OVER_WORDS = ["REPORT CARD", "QR CODE", "NEW GAME"]      # the menu after a game


# Every line of small letters there is. A line is up to 48 dots.
TEXTS = ([[""] * 5, text_rows("START"), text_rows("SETTINGS"), picture_rows([PERSON]), picture_rows([PERSON, PERSON]),
          text_rows("EASY"), text_rows("NORMAL"), text_rows("HARD"), text_rows("FOG ON"), text_rows("FOG OFF"),
          text_rows("SOUND ON"), text_rows("SOUND OFF")]
         + [text_rows(word) for pic, word in ANIM] + [text_rows(n) for n in LAND_NAMES]
         + [text_rows(w) for w in OVER_WORDS])
TX_START, TX_SETTINGS, TX_ONE, TX_EASY, TX_FOG, TX_SOUND, TX_ANIM = 1, 2, 3, 5, 8, 10, 12
TX_LAND = TX_ANIM + len(ANIM)
TX_OVER = TX_LAND + NLANDS
SLOTS, SLOT_LINES, SLOT_GAP = 5, 14, 4
NAME_LINES = 4 * ROW_LINES
TEXT_X = 56                             # where the 48 dots start, in colour clocks
T_TOP = 3                               # dark lines before the name's


def centred(rows):
    """Five rows as 48 dots, the line in the middle."""
    w = max(len(r) for r in rows)
    assert w <= 48, rows
    left = (48 - w) // 2
    return [("." * left + r).ljust(48, ".") for r in rows]


# ---- the report card: a third page, after a game. Its letters are made by
# the cartridge, each in a cell of 4 dots, 12 to a line.
CARD_CHARS = " 0123456789/+ABCDEFGHIKLMNOPQRSTUVWY"
CARD_FONT = dict(FONT, M="#.# ### ### #.# #.#", N="##. #.# #.# #.# #.#", W="#.# #.# ### ### #.#",
                 **{"/": "..# ..# .#. #.. #..", "+": "... .#. ### .#. ...", " ": "... ... ... ... ..."},
                 **{str(d): DIGITS[d] for d in range(10)})
CARD_WORDS = ["RED", "BLUE", "WON", "LOST", "A DRAW", "LOOKED", "IDLE", "RICH", "HOME TAKEN", "BY SQUARES",
              "BY STORES", "ALL LEVEL", "SQUARES", "FOOD", "GOLD"] + M.TIPS
HOW_WORDS = {"home taken": "HOME TAKEN", "squares counted": "BY SQUARES", "stores counted": "BY STORES"}


def card_lines(g, p, half):
    """The five lines of realm p's card, 12 letters each: its first half or its second."""
    r = M.report(g, p)
    num = lambda a, b: "%2d/%-2d" % (a, b)                      # noqa: E731
    if half == 0:
        head = "A DRAW" if r["draw"] else "%s %s" % (("RED", "BLUE")[p - 1], "WON" if r["won"] else "LOST")
        out = [head, "LOOKED " + num(r["looked"], r["chances"]), "IDLE      %2d" % r["idle"],
               "RICH   " + num(r["rich"], r["sites"]), r["tip"]]
    else:
        out = ["ALL LEVEL" if r["draw"] else HOW_WORDS[r["how"]], "SQUARES   %2d" % r["squares"],
               "LOST      %2d" % r["lost"], "FOOD %2d  +%-2d" % (r["food"], r["food_in"]),
               "GOLD %2d  +%-2d" % (r["gold"], r["gold_in"])]
    assert all(len(line) <= 12 for line in out), out
    return [line.ljust(12) for line in out]


def card_rows(line):
    """A card's line as five rows of 48 dots."""
    return ["".join(CARD_FONT[ch].split()[r] + "." for ch in line) for r in range(5)]


class Title:
    """What the title's pages show. Page 2 is the report card: card is
    (the game, the realm, which half). Page 4 is the menu after a game."""

    def __init__(self, set_byte=0, opt=0, item=0, page=0, card=None):
        self.set, self.opt, self.item, self.page = set_byte, opt, item, page
        self.card = card
        self.sound_off = False
        self.bw = False

    @property
    def who(self):
        return self.set & 3

    @property
    def land(self):
        return (self.set >> 2) & 31

    def rows(self, n):
        """Line n of the small letters, as five rows of 48 dots."""
        if self.page == 2:
            return card_rows(card_lines(*self.card)[n])
        return centred(TEXTS[self.slot(n)[0]])

    def slot(self, n):
        """(which of TEXTS, colour) for line n of the small letters."""
        if self.page == 2:
            return (0, "WE"[self.card[1] - 1] if n == 0 else "g" if n == 4 else "N")
        shade = lambda o: "N" if self.opt == o else "D"       # noqa: E731
        if self.page == 0:
            return [(0, " "), (TX_START, shade(0)), (TX_SETTINGS, shade(1)), (0, "D"), (TX_ANIM + self.item, "g")][n]   # (3 is the picture)
        if self.page == 4:
            return [(0, " "), *((TX_OVER + k, shade(k)) for k in range(3)), (0, "g")][n]
        return [(TX_ONE + (self.who == 2), shade(0)),
                (0 if self.who == 2 else TX_EASY + (self.who + 1) % 4, shade(1)),
                (TX_FOG + bool(self.set & SET_FOG_OFF), shade(2)),
                (TX_SOUND + self.sound_off, shade(3)),
                (TX_LAND + self.land, shade(4))][n]


def title_picture(page):
    """The 84 lines of blocks: 32 blocks each, ' ' or the colour's letter."""
    rows = [[" "] * 32 for _ in range(NAME_LINES)]
    if page == 0:
        for text, x, y, step, lit, c in TITLE_WORDS:
            for ch in text:
                glyph = BIG[ch].split()
                for r, bits in enumerate(glyph):
                    for k in range(lit):
                        for i, b in enumerate(bits):
                            if b == "#":
                                rows[y + r * step + k][x + i] = c
                x += len(glyph[0]) + 1
    else:                               # the heading, in the small letters, in blocks
        for r, bits in enumerate(text_rows("SETTINGS")):
            for k in (0, 1):
                for i, b in enumerate(bits):
                    if b == "#":
                        rows[30 + 3 * r + k][i] = "g"
    return ["".join(r) for r in rows]


PIC_AT, PIC_TOP, PIC_LINES = 15, 3, 13  # the picture: its first block of the 32, dark lines over it, and its lines


def ticker_picture(item):
    """The 13 lines of blocks the title shows in place of its fourth line of
    letters: one of the game's pictures, each row two lines."""
    rows = [" " * 32] * PIC_TOP
    for bits in ANIM[item][0].split():
        rows += [(" " * PIC_AT + "".join("g" if b == "#" else " " for b in bits)).ljust(32)] * 2
    assert len(rows) == PIC_LINES
    return rows


def blocks_dl(lines):
    """Lines of 32 blocks as the four playfield bytes of each."""
    out = [[0] * len(lines) for _ in range(4)]
    for y, line in enumerate(lines):
        for col in range(W):
            n = sum(1 << b for b in range(4) if line[col * 4 + b] != " ")
            out[COL_REG[col]][y] |= place(n, col)
    return out


def title_dl(page):
    """The four tables of 84 bytes the blocks are drawn from, as display_list's."""
    dl = [0] * 512
    for y, line in enumerate(title_picture(page)):
        for col in range(W):
            n = sum(1 << b for b in range(4) if line[col * 4 + b] != " ")
            dl[COL_REG[col] * 128 + y] |= place(n, col)
    return dl


def title_line_codes(page):
    """The colour of each of the 84 lines, as a place in TITLE_ORDER (7: dark)."""
    out = []
    for line in title_picture(page):
        cs = set(line) - {" "}
        assert len(cs) <= 1, "a line has two colours"
        out.append(TITLE_ORDER.index(cs.pop()) if cs else 7)
    return out


SHADES = [0xE, 0xC, 0xA, 0x8, 0x6, 0x4]  # a word of the name, from its top line to its bottom


def title_line_shades(page):
    """How bright each of the 84 lines is, in colour: 0 is the colour as it is.
    The two words of the name go from light at the top to dark at the bottom."""
    lines = title_picture(page)
    out = [0] * len(lines)
    for c in "WE":
        ys = [y for y, line in enumerate(lines) if c in line]
        for y in ys:
            out[y] = SHADES[min(5, (y - ys[0]) * 6 // max(1, ys[-1] - ys[0]))]
    return out


def title_colours(t):
    out = []
    for c, lum in zip(title_line_codes(t.page & 1), title_line_shades(t.page & 1)):
        v = 0 if c == 7 else colour(TITLE_ORDER[c], t.bw)
        out.append(v & 0xF0 | lum if lum and not t.bw else v)
    return out


def text_bytes(rows):
    """A line of small letters as 30 bytes: for each of the six players' bytes, five rows."""
    rows = rows if len(rows[0]) == 48 else centred(rows)
    return [sum(0x80 >> b for b in range(8) if rows[r][k * 8 + b] == "#") for k in range(6) for r in range(5)]


def title_text_ram(t):
    """The bytes the small letters are drawn from: six tables of 32, a byte
    for each of the 25 rows, and at 192 the five lines' colours."""
    ram = [0] * 256
    for n in range(SLOTS):
        text, c = t.slot(n)
        for i, b in enumerate(text_bytes(t.rows(n))):
            ram[(i // 5) * 32 + n * 5 + i % 5] = b
        ram[192 + n] = colour(c, t.bw)
    return ram


def title_screen(t=None):
    """157 lines of 160 colour clocks: ' ' or the colour's letter."""
    t = t or Title()
    out = [" " * 160] * T_TOP
    out += [" " * 16 + "".join(c * 4 for c in line) + " " * 16 for line in title_picture(t.page & 1)]
    for n in range(SLOTS):
        text, c = t.slot(n)
        if n == 3 and t.page == 0:
            out += [" " * 160] + [" " * 16 + "".join(ch * 4 for ch in line) + " " * 16 for line in ticker_picture(t.item)]
            continue
        out += [" " * 160] * SLOT_GAP
        for row in t.rows(n):
            line = " " * TEXT_X + "".join(c if ch == "#" else " " for ch in row)
            out += [line.ljust(160)] * 2
    return out


def write_title(out):
    with open(os.path.join(out, "titletab.inc"), "w") as f:
        f.write("; Made by tools/screen.py, for the title's slice.\n")
        f.write("; The blocks of each page, 21 bytes a piece: for each of four rows of 21 lines, each of\n")
        f.write("; the four playfield bytes. The title's 16 pieces, then the settings'.\n")
        for page in (0, 1):
            dl = title_dl(page)
            for row in range(4):
                for reg in range(4):
                    f.write("Pic%-2d   .byte %s\n" % (page * 16 + row * 4 + reg,
                                                    dotbytes(dl[reg * 128 + row * ROW_LINES:reg * 128 + (row + 1) * ROW_LINES])))
        f.write("PicLo   .byte %s\n" % ", ".join("<Pic%d" % n for n in range(32)))
        f.write("PicHi   .byte %s\n" % ", ".join(">Pic%d" % n for n in range(32)))
        f.write("; The colour of each of a page's 84 lines, as a place in TCols; and in the top four bits, if\n; they are not 0, how bright it is in colour.\nTitleLine\n")
        for page in (0, 1):
            codes = [c | lum << 4 for c, lum in zip(title_line_codes(page), title_line_shades(page))]
            for row in range(4):
                f.write("        .byte %s\n" % ", ".join(str(c) for c in codes[row * ROW_LINES:(row + 1) * ROW_LINES]))
        cols = lambda table: dotbytes([table[c] for c in TITLE_ORDER] + [0, 0, 0])     # noqa: E731
        f.write("; The colours: player 1, player 2, white, gold, dim, and dark. Black and white's, then colour's.\n")
        f.write("TCols   .byte %s\n        .byte %s\n" % (cols(BW), cols(COLOURS)))
        f.write("T_WHITE = %d\nT_GOLD  = %d\nT_DIM   = %d\n" % tuple(TITLE_ORDER.index(c) for c in "NgD"))
        f.write("TRowTop .byte %s\n" % ", ".join(str(r * ROW_LINES) for r in range(4)))
        f.write("TRowEnd .byte %s\n" % ", ".join(str(r * ROW_LINES + 20) for r in range(4)))
        f.write("Mul21   .byte %s\n" % ", ".join(str(21 * n + 20) for n in range(8)))
        f.write("T_ANIM  = %d\nN_ANIM  = %d\n" % (T_ANIM, len(ANIM)))
        f.write("; The pictures that show with their words: the five rows of the left middle playfield byte,\n; then of the right.\n")
        for i in range(len(ANIM)):
            dl = blocks_dl(ticker_picture(i))
            assert not any(dl[0]) and not any(dl[3])
            f.write("%s .byte %s\n" % ("TickPic" if i == 0 else "       ", dotbytes(dl[1][PIC_TOP::2] + dl[2][PIC_TOP::2])))
    with open(os.path.join(out, "titletext.inc"), "w") as f:
        f.write("; Made by tools/screen.py, for the title's words' slice.\n")
        f.write("; Every line of small letters, 30 bytes each: for each of the six players' bytes, five rows.\n")
        f.write("; Nothing, START, SETTINGS, one person, two, EASY, NORMAL, HARD, FOG ON, FOG OFF, SOUND ON,\n")
        f.write("; SOUND OFF, the pictures and their words, the lands' names, the menu after a game.\n")
        for n, rows in enumerate(TEXTS):
            f.write("Tx%-2d    .byte %s\n" % (n, dotbytes(text_bytes(rows))))
        f.write("TxLo    .byte %s\n" % ", ".join("<Tx%d" % n for n in range(len(TEXTS))))
        f.write("TxHi    .byte %s\n" % ", ".join(">Tx%d" % n for n in range(len(TEXTS))))
        f.write("TX_START = %d\nTX_SETTINGS = %d\nTX_ONE  = %d\nTX_EASY = %d\nTX_FOG  = %d\nTX_SOUND = %d\nTX_ANIM = %d\nTX_LAND = %d\nTX_OVER = %d\n"
                % (TX_START, TX_SETTINGS, TX_ONE, TX_EASY, TX_FOG, TX_SOUND, TX_ANIM, TX_LAND, TX_OVER))


def write_card(out):
    codes = {ch: 5 * i for i, ch in enumerate(CARD_CHARS)}
    with open(os.path.join(out, "cardtab.inc"), "w") as f:
        f.write("; Made by tools/screen.py, for the report card's slice.\n")
        f.write("; The card's letters: five rows each, three dots and a gap, in the low four bits.\n; %s\nCardFont\n" % CARD_CHARS)
        for ch in CARD_CHARS:
            f.write("        .byte %s\n" % dotbytes(int(r.replace("#", "1").replace(".", "0"), 2) << 1 for r in CARD_FONT[ch].split()))
        f.write("CH_0    = %d\nCH_SLASH = %d\nCH_PLUS = %d\n" % (codes["0"], codes["/"], codes["+"]))
        f.write("; Its words, each ended by $FF. A letter is its place in CardFont.\nCardStr\n")
        at = 0
        for n, word in enumerate(CARD_WORDS):
            name = "S_TIP%d" % (n - len(CARD_WORDS) + len(M.TIPS)) if word in M.TIPS else "S_" + word.replace(" ", "_")
            f.write("%-12s = %d\n        .byte %s, $FF\n" % (name, at, dotbytes(codes[ch] for ch in word)))
            at += len(word) + 1
        assert at <= 256
        f.write("CardTips .byte %s\n" % ", ".join("S_TIP%d" % n for n in range(len(M.TIPS))))
        f.write("; The tips, as ../model/game.py has them.\n")
        for n, tip in enumerate(M.TIPS):
            f.write("TIP_%-8s = %d\n" % (tip.split()[-1] if tip.split()[-1] not in ("PLAYED", "AGAIN", "IDLE", "AROUND") else tip.split()[0], n))
        f.write("T_IDLE  = %d\nT_MISS  = %d\nT_LOST  = %d\nT_POOR  = %d\nT_HOARD = %d\nT_GLUT  = %d\n"
                % (M.TIP_IDLE, M.TIP_MISS, M.TIP_LOST, M.TIP_POOR, M.TIP_HOARD, M.TIP_GLUT))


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
        f.write("TEXT_X  = %d\nNAME_LINES = %d\nSLOTS   = %d\nPIC_TOP = %d\nPIC_LINES = %d\n" % (TEXT_X, NAME_LINES, SLOTS, PIC_TOP, PIC_LINES))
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
    write_card(out)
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
    if "--settings" in sys.argv:
        for line in title_screen(Title(page=1)):
            print(line.rstrip())
    elif "--title" in sys.argv:
        for line in title_screen():
            print(line.rstrip())
    elif "--screen" in sys.argv:
        for line in full_screen(gen.new_game(2), View()):
            print(line.rstrip())
    else:
        write(sys.argv[1])
