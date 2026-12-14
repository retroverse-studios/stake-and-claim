"""What the game cartridge is built from, and what its test compares with.

    python3 tools/gen.py build/gen      writes tiles.inc, sample.inc and start.inc

The squares' pictures are the look test's (../look-test/tools/board.py).
The land and the opening position are the model's (../model/game.py).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(TOP, "look-test", "tools"))
sys.path.insert(0, os.path.join(TOP, "model"))
import board as B       # noqa: E402
import game as G        # noqa: E402

# The lands the cartridge holds, by the model's numbers. The first is the one
# the look tests drew. RESET picks another.
LANDS = [92] + list(range(1, 32))
ACTIONS = 1             # actions a turn


# Who player 2 is, by the cartridge's SET: its level (0 a person, 1 the plain
# rival, 2 the shrewd, 3 the sharp) and what the bottom line says as a game starts.
SETTINGS = [(2, "RIVAL SHREWD"), (3, "RIVAL SHARP "), (0, "TWO PLAYERS "), (1, "RIVAL PLAIN ")]
SET_OF = {level: n for n, (level, _) in enumerate(SETTINGS)}


def setting_text(n, land=0):
    return SETTINGS[n][1] + "  LAND %02d   " % (land + 1)


def new_game(level=0, land=0):
    """The model's game as the cartridge plays it, on the cartridge's land
    number `land`. Two people share one screen and one sight of the land;
    against the computer each has its own."""
    return G.Game(seed=LANDS[land], actions=ACTIONS, shared_sight=level == 0)


def board_bytes(g):
    return B.board_bytes(g)


OWNER7 = ["       ", "P1'S   ", "P2'S   "]


def square_text(byte, index):
    """The 24 characters the bottom line shows for a square, outside the menu."""
    name = "ABCDEFGH"[index % 8] + str(index // 8 + 1) + "  "
    if not byte & 0x40:
        return name + B.LAND8[4] + B.SEEN12
    thing = 4 if index in (B.HOME1, B.HOME2) else (byte >> 2) & 3
    return name + B.LAND8[byte & 3] + B.THING5[thing] + OWNER7[(byte >> 4) & 3]


def status_text(g):
    """The top line while the game is on."""
    p = g.player
    return "P%d   FOOD %02d GOLD %02d T%02d" % (p, g.food[p], g.gold[p], g.turn)


NOTE12 = ["P2 EXPLORED ", "P2 CLAIMED  ", "P2 BUILT    ", "P2 BUILT    ", "P2 BUILT    ",
          "P2 SEIZED   ", "P2 WAITED   "]
NOTE8 = ["", "LAND AT ", "FARM AT ", "MINE AT ", "FORT AT ", "LAND AT "]


def note_text(move, shown):
    """The bottom line after the computer's move, until the stick or the
    button is touched. shown: player 1 can see the square."""
    action, x, y = move
    if action in (0, 6):
        return NOTE12[action] + " " * 12
    if not shown:
        return NOTE12[action] + "OUT OF SIGHT"
    return NOTE12[action] + NOTE8[action] + "ABCDEFGH"[x] + str(y + 1) + "  "


def note_byte(move, shown):
    """What the cartridge keeps of the computer's move."""
    return 0x80 | (0x40 if shown and move[0] != 6 else 0) | move[0]


def bar_dots(g):
    """The bar under the board: player 1's squares from the left, solid, and
    player 2's from the right, every other dot. Rows 61 and 62."""
    xs = set(range(2 * g.count(1))) | {95 - 2 * k for k in range(g.count(2))}
    return {(x, y) for x in xs for y in (61, 62)}


NAME10 = ["EXPLORE   ", "CLAIM     ", "FARM      ", "MINE      ", "FORT      ",
          "ATTACK    ", "END TURN  ", "BACK      "]


def menu_text(g, move):
    """The bottom line for a choice in the menu. move: (action, x, y), or 6 or 7."""
    if move in (6, 7):
        return "> " + NAME10[move] + " " * 12
    food, gold = g.cost(g.player, move)
    price = "%02d FOOD   " % food if food else "%02d GOLD   " % gold if gold else "FREE      "
    return "> " + NAME10[move[0]] + "  " + price


# ---- the title screen

# Its letters, 6 dots by 8, drawn twice the size.
BIG = {
    "S": """
.####.
######
##....
#####.
.#####
....##
######
.####.""",
    "T": """
######
######
..##..
..##..
..##..
..##..
..##..
..##..""",
    "A": """
.####.
######
##..##
##..##
######
######
##..##
##..##""",
    "K": """
##..##
##.##.
####..
###...
###...
####..
##.##.
##..##""",
    "E": """
######
######
##....
#####.
#####.
##....
######
######""",
    "&": """
.###..
##.##.
##.##.
.###..
###.##
##.##.
##.##.
.##.##""",
    "C": """
.####.
######
##..##
##....
##....
##..##
######
.####.""",
    "L": """
##....
##....
##....
##....
##....
##....
######
######""",
    "I": """
######
######
..##..
..##..
..##..
..##..
######
######""",
    "M": """
##..##
######
######
##..##
##..##
##..##
##..##
##..##""",
    " ": "\n" + "\n".join(["......"] * 8),
}
TITLE_ROWS = 50             # the title's picture: 5 rows of blocks, each 24 dots by 10
# Under the name, a row of the game's own squares: player 1's realm on the
# left, player 2's on the right, and land nobody holds between them.
STRIP = [(0x50, B.HOME1), (0x54, 1), (0x5C, 1), (0x42, 1), (0x41, 1), (0x6C, 1), (0x69, 1), (0x60, B.HOME2)]
TITLE_P2 = ["SHREWD RIVAL", "SHARP RIVAL ", "A PERSON    ", "PLAIN RIVAL "]


def title_dots():
    """The title screen's picture: {(column, row)}."""
    lit = set()
    for line, left, top in (("STAKE &", 3, 0), ("CLAIM", 16, 19)):
        for i, ch in enumerate(line):
            for y, row in enumerate(BIG[ch].strip("\n").split("\n")):
                assert len(row) == 6, (ch, row)
                for x, c in enumerate(row):
                    if c == "#":
                        lit |= {(left + i * 13 + x * 2 + dx, top + y * 2 + dy) for dx in (0, 1) for dy in (0, 1)}
    for i, (byte, index) in enumerate(STRIP):
        for r, bits in enumerate(B.tile_rows(B.tile_for(byte | 0x40, index))):
            lit |= {(i * 12 + c, 40 + r) for c in range(12) if bits & (0x800 >> c)}
    assert all(0 <= x < 96 and 0 <= y < TITLE_ROWS for x, y in lit)
    return lit


def title_text(line, set_byte):
    """The title's three lines of text. line: the one the stick is on."""
    return ["%s PLAYER 2  %s" % (">" if line == 0 else " ", TITLE_P2[set_byte & 3]),
            "%s LAND      %02d          " % (">" if line == 1 else " ", ((set_byte >> 2) & 31) + 1),
            "   PRESS FIRE TO PLAY   "]


def write(gen):
    with open(os.path.join(gen, "titlepic.inc"), "w") as f:
        lit = title_dots()
        f.write("; Made by tools/gen.py. The title's picture in blocks of three bytes across by ten\n")
        f.write("; rows: the first byte's ten rows, then the second's, then the third's. Blocks go\n")
        f.write("; left to right, then down.\nTitlePic\n")
        for br in range(TITLE_ROWS // 10):
            for bc in range(4):
                for c in range(3):
                    rows = [sum(0x80 >> x for x in range(8) if ((bc * 3 + c) * 8 + x, br * 10 + y) in lit)
                            for y in range(10)]
                    f.write("        .byte " + ",".join("$%02X" % b for b in rows) + "\n")
    B.write(gen)                    # tiles.inc (and the look test's sample.inc, not used here)
    g = new_game(2)                 # each side's own sight; RulesSeed shares it for two people
    r = g.rules
    with open(os.path.join(gen, "lands.inc"), "w") as f:
        f.write("; Made by tools/gen.py from the model.\n")
        f.write("; What every land starts with: the two homes, and what each side has seen.\n")
        f.write("Start\n")
        b = board_bytes(g)
        flat = [t for row in g.land for t in row]
        over = [v & 0xFC for v in b]
        for y in range(6):
            f.write("        .byte %s\n" % ", ".join("$%02X" % v for v in over[y * 8:(y + 1) * 8]))
        f.write("; The lands, 12 bytes each: four squares a byte, the first in the low two bits.\n")
        f.write("Lands\n")
        for n in range(len(LANDS)):
            lg = new_game(2, n)
            assert [v & 0xFC for v in board_bytes(lg)] == over
            flat = [t for row in lg.land for t in row]
            packed = [sum(flat[i + k] << (2 * k) for k in range(4)) for i in range(0, 48, 4)]
            f.write("        .byte %s\n" % ", ".join("$%02X" % v for v in packed))
        f.write("NLANDS          = %d\n" % len(LANDS))
    with open(os.path.join(gen, "start.inc"), "w") as f:
        f.write("; Made by tools/gen.py from the model: how a game begins, and every price.\n")
        f.write("START_FOOD1     = %d\n" % g.food[1])
        f.write("START_GOLD1     = %d\n" % g.gold[1])
        f.write("START_FOOD2     = %d\n" % g.food[2])
        f.write("START_GOLD2     = %d\n" % g.gold[2])
        f.write("NACTS           = %d\n" % g.actions)
        f.write("TURNS           = %d\n" % g.turn_limit)
        for key in ("home_food", "home_gold", "claim_base", "farm_cost", "fort_cost",
                    "attack_base", "attack_wood", "attack_fort", "attack_home",
                    "attack_support", "store_max"):
            f.write("%-15s = %d\n" % ("R_" + key.upper(), r[key]))
        assert r["mine_cost"] == r["farm_cost"] and r["fort_cost"] == r["farm_cost"] + 1
        f.write("; A realm of n squares pays n / %d more for everything.\n" % r["size_per"])
        f.write("Div3    .byte %s\n" % ", ".join("%d" % (n // r["size_per"]) for n in range(49)))
        # What a square gives each turn, by its low four bits: built * 4 + land.
        food = [0] * 16
        gold = [0] * 16
        for land in range(4):
            food[G.FARM * 4 + land] = r["farm_good"] if land == G.PLAIN else r["farm_poor"]
            gold[G.MINE * 4 + land] = r["mine_good"] if land == G.HILL else r["mine_poor"]
        f.write("    MAC YIELDS\n")
        f.write("FoodOf  .byte %s\n" % ", ".join(str(v) for v in food))
        f.write("GoldOf  .byte %s\n" % ", ".join(str(v) for v in gold))
        f.write("    ENDM\n")


if __name__ == "__main__":
    write(sys.argv[1])
