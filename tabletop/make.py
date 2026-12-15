#!/usr/bin/env python3
"""Makes the tabletop set: Stake & Claim as a board game for two.

    python3 tabletop/make.py            writes site/tabletop/ and its zip
    python3 tabletop/make.py --check    also saves pictures of the STLs and
                                        PDF pages in tabletop/build/, to look at

Everything is drawn from the game's own tables: the pieces are the
cartridge's pictures (game-colour/tools/screen.py, PICTURES), the 32 lands
are the model's (game/tools/gen.py, LANDS), and the prices are the model's
rules (model/game.py, DEFAULT_RULES).

For a 3D printer (millimetres, print flat, no supports):
    home.stl claim.stl farm.stl mine.stl fort.stl   the five pieces
    tile.stl                                        a land tile
    board.stl, board-half.stl                       the board, whole or in two halves
For paper or card (A4):
    board.pdf     an empty board, for the land tiles or a pencil
    lands.pdf     the 32 lands, a board each
    pieces.pdf    counters for both players, and a store and turn sheet
    solo.pdf      a rival for one person to run with a die (tabletop/solo.py)
    rules.pdf     the rule book

Needs fpdf2 and, for --check, matplotlib and pdftoppm.
"""
import os
import struct
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
for d in ("game-colour/tools", "game/tools", "model"):
    sys.path.insert(0, os.path.join(TOP, d))
sys.path.insert(0, HERE)
import screen as S          # noqa: E402
import gen                  # noqa: E402
import game as M            # noqa: E402
from fpdf import FPDF       # noqa: E402
from fpdf.fonts import FontFace     # noqa: E402

OUT = os.path.join(TOP, "site", "tabletop")
R = M.DEFAULT_RULES if hasattr(M, "DEFAULT_RULES") else M.RULES
W, H = 8, 6

# ---- the pieces, as blocks ----

PIECES = [("claim", 0), ("farm", 1), ("mine", 2), ("fort", 3), ("home", S.P_HOME)]
BLOCK = 4.0             # a block of a picture, in millimetres
DEEP = 8.0              # how thick a piece is, lying flat as it prints
POCKET = 24.0           # a square of the board, inside its walls
WALL = 2.0
FLOOR = 2.0
TILE = 23.5


def piece_rows(pic):
    """A picture's five rows of three, on a foot five blocks wide."""
    return ["." + row + "." for row in S.PICTURES[pic].split()] + ["#####"]


def faces(xs, ys, zs, full):
    """The outside of a solid made of boxes on a grid. xs, ys and zs are the
    grid's lines; full(i, j, k) says whether a box is solid. Triangles, each
    wound so its normal points out."""
    nx, ny, nz = len(xs) - 1, len(ys) - 1, len(zs) - 1

    def at(i, j, k):
        return 0 <= i < nx and 0 <= j < ny and 0 <= k < nz and full(i, j, k)
    tris = []

    def quad(a, b, c, d):
        tris.extend([(a, b, c), (a, c, d)])
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                if not at(i, j, k):
                    continue
                x0, x1, y0, y1, z0, z1 = xs[i], xs[i + 1], ys[j], ys[j + 1], zs[k], zs[k + 1]
                if not at(i - 1, j, k):
                    quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0))
                if not at(i + 1, j, k):
                    quad((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1))
                if not at(i, j - 1, k):
                    quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))
                if not at(i, j + 1, k):
                    quad((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0))
                if not at(i, j, k - 1):
                    quad((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0))
                if not at(i, j, k + 1):
                    quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))
    return tris


def sound(tris):
    """Is the surface closed? Every edge must be used once each way."""
    edges = {}
    for t in tris:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            edges[(a, b)] = edges.get((a, b), 0) + 1
    return all(n == 1 and edges.get((b, a)) == 1 for (a, b), n in edges.items())


def volume(tris):
    v = 0.0
    for a, b, c in tris:
        v += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
              + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
    return v


def write_stl(name, tris):
    def normal(a, b, c):
        u = [b[i] - a[i] for i in range(3)]
        v = [c[i] - a[i] for i in range(3)]
        n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        size = sum(x * x for x in n) ** 0.5 or 1
        return [x / size for x in n]
    with open(os.path.join(OUT, name), "wb") as f:
        f.write(("Stake & Claim: " + name).encode().ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        for a, b, c in tris:
            f.write(struct.pack("<12fH", *normal(a, b, c), *a, *b, *c, 0))


def piece_tris(pic):
    """A piece lying on its back: x across, y up the picture, z its thickness."""
    rows = piece_rows(pic)[::-1]            # the foot first
    xs = [i * BLOCK for i in range(6)]
    ys = [j * BLOCK for j in range(len(rows) + 1)]
    return faces(xs, ys, [0, DEEP], lambda i, j, k: rows[j][i] == "#")


def board_tris(cols, rows=H):
    """A tray of squares: a floor, and walls between the squares."""
    def lines(n):
        out = [0.0]
        for _ in range(n):
            out += [out[-1] + WALL, out[-1] + WALL + POCKET]
        return out + [out[-1] + WALL]
    xs, ys = lines(cols), lines(rows)
    return faces(xs, ys, [0, FLOOR, FLOOR + WALL],
                 lambda i, j, k: k == 0 or i % 2 == 0 or j % 2 == 0), (xs[-1], ys[-1])


def make_stls():
    made = {}
    for name, pic in PIECES:
        made[name + ".stl"] = piece_tris(pic)
    made["tile.stl"] = faces([0, TILE], [0, TILE], [0, 2.0], lambda i, j, k: True)
    made["board.stl"], whole = board_tris(W)
    made["board-half.stl"], half = board_tris(W // 2)
    for name, tris in made.items():
        assert sound(tris), name + " is not a closed surface"
        assert volume(tris) > 0, name + " is inside out"
        write_stl(name, tris)
    return made, whole, half


# ---- paper ----

RED, BLUE, GOLD, INK, PALE = (200, 60, 60), (70, 80, 200), (190, 150, 30), (30, 30, 30), (120, 120, 120)
LAND_NAME = ["Plain", "Hill", "Wood", "Water"]
LAND_INK = [(150, 205, 120), (205, 170, 105), (70, 125, 65), (140, 205, 235)]
SQ = 30.0               # a square on paper, in millimetres


class Doc(FPDF):
    foot = ("Stake & Claim, the tabletop set. stake-and-claim.retroverse.studio. "
            "Made with the help of generative AI models. CC BY-NC-SA 4.0.")

    def __init__(self, orientation="P", format="A4", margin=18, title="Stake & Claim: the tabletop set"):
        super().__init__(orientation=orientation, unit="mm", format=format)
        self.set_auto_page_break(True, 16)
        self.set_margins(margin, 16 if margin > 14 else 12, margin)
        self.set_title(title)
        self.set_author("RetroVerse Studios")

    def footer(self):
        self.set_y(-11)
        self.set_font("Helvetica", "", 7.5)
        self.set_text_color(*PALE)
        if self.foot:
            self.cell(0, 4, self.foot, align="C")

    def blocks(self, rows, x, y, size, ink):
        """A picture in blocks: rows of # and ., its top left at x, y."""
        self.set_fill_color(*ink)
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == "#":
                    self.rect(x + i * size, y + j * size, size + 0.05, size + 0.05, style="F")

    def name(self, x, y, size):
        """STAKE & CLAIM as the title screen draws it: a block there is 6.4 times as wide as a line is tall."""
        tints = {"W": RED, "E": BLUE, "N": (90, 90, 90)}
        for j, line in enumerate(S.title_picture(0)):
            for i, ch in enumerate(line):
                if ch != " ":
                    self.set_fill_color(*tints[ch])
                    self.rect(x + i * size, y + j * size / 6.4, size + 0.05, size / 6.4 + 0.05, style="F")

    def head(self, text):
        self.ln(2.5)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(*INK)
        self.multi_cell(0, 6.5, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(0.5)

    def para(self, text):
        self.set_font("Helvetica", "", 10.5)
        self.set_text_color(*INK)
        self.multi_cell(0, 5.3, text, markdown=True, align="L", new_x="LMARGIN", new_y="NEXT")
        self.ln(1.6)

    def steps(self, items):
        for n, text in enumerate(items, 1):
            self.set_font("Helvetica", "B", 10.5)
            self.cell(7, 5.3, "%d." % n)
            self.set_font("Helvetica", "", 10.5)
            self.multi_cell(0, 5.3, text, markdown=True, align="L", new_x="LMARGIN", new_y="NEXT")
            self.ln(0.8)
        self.ln(1)

    def table(self, rows, widths, head=True):
        self.set_draw_color(170, 170, 170)
        self.set_fill_color(255, 255, 255)
        self.set_text_color(*INK)
        with super().table(col_widths=widths, line_height=5.2, text_align="LEFT", first_row_as_headings=head,
                           borders_layout="HORIZONTAL_LINES", padding=1, cell_fill_mode="NONE", align="LEFT",
                           headings_style=FontFace(emphasis="BOLD", fill_color=(255, 255, 255))) as t:
            self.set_font("Helvetica", "", 10)
            for r in rows:
                t.row([str(c) for c in r])
        self.ln(3)


def draw_board(doc, x, y, land=None):
    """A board of 8 by 6 squares. With a land, each square in its colour."""
    doc.set_font("Helvetica", "", 8)
    for j in range(H):
        for i in range(W):
            if land:
                doc.set_fill_color(*LAND_INK[land[j][i]])
                doc.rect(x + i * SQ, y + j * SQ, SQ, SQ, style="F")
                doc.set_text_color(*(INK if land[j][i] != M.WOOD else (255, 255, 255)))
                doc.text(x + i * SQ + 1.5, y + j * SQ + SQ - 1.8, LAND_NAME[land[j][i]])
    doc.set_draw_color(*INK)
    doc.set_line_width(0.3)
    for i in range(W + 1):
        doc.line(x + i * SQ, y, x + i * SQ, y + H * SQ)
    for j in range(H + 1):
        doc.line(x, y + j * SQ, x + W * SQ, y + j * SQ)
    doc.set_line_width(1.2)                  # the two homes
    for (hx, hy), ink in (((0, H - 1), RED), ((W - 1, 0), BLUE)):
        doc.set_draw_color(*ink)
        doc.rect(x + hx * SQ + 1, y + hy * SQ + 1, SQ - 2, SQ - 2)
        doc.blocks(S.PICTURES[S.P_HOME].split(), x + hx * SQ + SQ - 8.5, y + hy * SQ + 2.5, 2, ink)
    doc.set_line_width(0.2)
    doc.set_text_color(*PALE)
    doc.set_font("Helvetica", "", 9)
    for i in range(W):
        doc.text(x + i * SQ + SQ / 2 - 1, y - 1.5, "ABCDEFGH"[i])
    for j in range(H):
        doc.text(x - 4, y + j * SQ + SQ / 2 + 1, str(j + 1))


def board_pdf():
    doc = Doc("L")
    doc.set_auto_page_break(False)
    doc.add_page()
    doc.set_font("Helvetica", "B", 12)
    doc.set_text_color(*INK)
    doc.text(28, 11, "Stake & Claim: the board")
    doc.set_font("Helvetica", "", 9)
    doc.text(90, 11, "Red's home is bottom left, blue's top right. Lay land tiles on it, or print a land from lands.pdf instead.")
    draw_board(doc, 28, 18)
    doc.output(os.path.join(OUT, "board.pdf"))


def lands_pdf():
    doc = Doc("L")
    doc.set_auto_page_break(False)
    for n, seed in enumerate(gen.LANDS):
        land = M.Game(seed=seed).land
        doc.add_page()
        doc.set_font("Helvetica", "B", 12)
        doc.set_text_color(*INK)
        doc.text(28, 11, "Land %d: %s" % (n + 1, S.LAND_NAMES[n].capitalize()))
        count = [sum(row.count(t) for row in land) for t in range(4)]
        doc.set_font("Helvetica", "", 9)
        doc.text(90, 11, "  ".join("%s %d" % (LAND_NAME[t], count[t]) for t in range(4))
                 + ".   Farms give double on plain, mines on hill. Wood is dearer to take. Water cannot be claimed.")
        draw_board(doc, 28, 18, land)
    doc.output(os.path.join(OUT, "lands.pdf"))


COUNTERS = [("home", S.P_HOME, 1), ("claim", 0, 26), ("farm", 1, 12), ("mine", 2, 12), ("fort", 3, 8)]
CSIZE = 24.0


def pieces_pdf():
    doc = Doc("P")
    doc.set_auto_page_break(False)
    for who, ink in (("Red", RED), ("Blue", BLUE)):
        doc.add_page()
        doc.set_font("Helvetica", "B", 12)
        doc.set_text_color(*INK)
        doc.text(14, 11, "Stake & Claim: %s's counters" % who.lower())
        doc.set_font("Helvetica", "", 9)
        doc.text(82, 11, "Print on card and cut along the lines. Flag: a claim. Then farm, mine, fort.")
        kinds = [(pic, name) for name, pic, n in COUNTERS for _ in range(n)]
        kinds += [(None, "FOOD x10"), (None, "FOOD x1"), (None, "GOLD x10"), (None, "GOLD x1")]
        for k, (pic, name) in enumerate(kinds):
            x, y = 14 + (k % 7) * (CSIZE + 2), 16 + (k // 7) * (CSIZE + 2)
            doc.set_draw_color(*ink)
            doc.set_line_width(0.6)
            doc.rect(x, y, CSIZE, CSIZE)
            if pic is None:                 # a marker for the store sheet
                doc.set_fill_color(*ink)
                doc.rect(x + 3, y + 3, CSIZE - 6, CSIZE - 6, style="F")
                doc.set_text_color(255, 255, 255)
                doc.set_font("Helvetica", "B", 8)
                doc.set_xy(x, y + CSIZE / 2 - 2)
                doc.cell(CSIZE, 4, name, align="C")
            else:
                doc.blocks(S.PICTURES[pic].split(), x + CSIZE / 2 - 4.5, y + 3.5, 3, ink)
                doc.set_text_color(*PALE)
                doc.set_font("Helvetica", "", 6.5)
                doc.set_xy(x, y + CSIZE - 4.6)
                doc.cell(CSIZE, 4, name.upper(), align="C")
    # The store and turn sheet: one for the table.
    doc.add_page()
    doc.set_font("Helvetica", "B", 12)
    doc.set_text_color(*INK)
    doc.text(14, 11, "Stake & Claim: stores and turns")
    doc.set_font("Helvetica", "", 9)
    doc.text(14, 16, "Each player puts a FOOD x10, FOOD x1, GOLD x10 and GOLD x1 marker on their own rows. A coin on the turn row counts the turns.")
    y = 22
    doc.set_line_width(0.3)
    for who, ink in (("RED", RED), ("BLUE", BLUE)):
        for label in ("FOOD x10", "FOOD x1", "GOLD x10", "GOLD x1"):
            doc.set_text_color(*ink)
            doc.set_font("Helvetica", "B", 8)
            doc.text(14, y + 9, who + " " + label)
            doc.set_draw_color(*ink)
            for i in range(10):
                doc.rect(44 + i * 15, y, 15, 15)
                doc.set_font("Helvetica", "", 11)
                doc.text(44 + i * 15 + 5.8, y + 9.5, str(i))
            y += 15
        y += 5
    doc.set_text_color(*INK)
    doc.set_draw_color(*INK)
    doc.set_font("Helvetica", "B", 8)
    doc.text(14, y + 4, "TURN (move the coin when blue has played)")
    y += 7
    for t in range(40):
        x, yy = 14 + (t % 10) * 18, y + (t // 10) * 12
        doc.rect(x, yy, 18, 12)
        doc.set_font("Helvetica", "", 11)
        doc.text(x + 6.5, yy + 7.8, str(t + 1))
    y += 54
    doc.set_xy(14, y)
    doc.set_left_margin(14)
    doc.set_font("Helvetica", "B", 10)
    doc.cell(0, 5, "Prices", new_x="LMARGIN", new_y="NEXT")
    doc.table(price_rows(), (38, 92, 52))
    doc.set_font("Helvetica", "", 9.5)
    doc.multi_cell(0, 4.8, "Add 1 to every price for each three squares you hold (3 to 5 squares: +1; 6 to 8: +2; "
                           "9 to 11: +3; and so on). " + attack_line(), new_x="LMARGIN", new_y="NEXT")
    doc.output(os.path.join(OUT, "pieces.pdf"))


def price_rows():
    return [("Action", "Where", "Price"),
            ("Claim", "An empty square sharing an edge with one of yours. Not water", "%d food" % R["claim_base"]),
            ("Farm", "A bare square of yours (a flag)", "%d gold" % R["farm_cost"]),
            ("Mine", "A bare square of yours", "%d gold" % R["mine_cost"]),
            ("Fort", "A bare square of yours", "%d gold" % R["fort_cost"]),
            ("Attack", "A rival square sharing an edge with one of yours", "%d gold and up" % R["attack_base"])]


def attack_line():
    return ("To attack, add to the %d gold: %d if the square is wood, %d if it has a fort, %d for each square sharing "
            "an edge with it that its owner also holds, and %d if it is the home."
            % (R["attack_base"], R["attack_wood"], R["attack_fort"], R["attack_support"], R["attack_home"]))


def rules_pdf():
    doc = Doc("P")
    doc.add_page()
    doc.name(18 + (174 - 32 * 3.4) / 2, 18, 3.4)
    doc.set_y(68)
    doc.set_font("Helvetica", "B", 15)
    doc.set_text_color(*INK)
    doc.cell(0, 8, "The tabletop set: rules for two players", align="C", new_x="LMARGIN", new_y="NEXT")
    doc.ln(2)
    doc.para("Stake & Claim is a small strategy game for the Atari 2600. This is the same game for a table: the "
          "cartridge's rules, its prices and its 32 lands, with pieces you print on card or on a 3D printer. Two "
          "realms start in opposite corners of one land and grow towards each other, a square at a time. A game "
          "takes about half an hour.")
    doc.para("On the cartridge the land starts hidden and you explore it. On a table both players see everything, "
          "which is the cartridge's FOG OFF setting, so there is no exploring here. The cartridge can also play "
          "the rival for you. On a table you need a second person.")

    doc.head("What you need")
    doc.steps([
        "**A board.** Print one page of lands.pdf: that page is the board, with the land on it. Or print "
        "board.pdf, or the 3D board, and lay 48 land tiles on it to match a page of lands.pdf.",
        "**Pieces.** Print both pages of counters from pieces.pdf on card and cut them out. Or print the five "
        "STL pieces in red and in blue. For each player: 1 home, about 26 claims, 12 farms, 12 mines and 8 forts. "
        "You will seldom need them all.",
        "**The store and turn sheet,** the third page of pieces.pdf, with its markers and a coin for the turn.",
    ])
    doc.head("Set up")
    doc.steps([
        "Choose a land. Red's home goes on the bottom left square and blue's on the top right.",
        "Each player starts with **%d food**. Blue also starts with **%d gold**, because red moves first."
        % (R["start_food"], R["second_gold"]),
        "Put the coin on turn 1. Red plays first.",
    ])
    doc.head("How you win")
    doc.steps([
        "**Take the other home** and you win at once.",
        "If nobody has when both have played **%d turns**, the player holding more squares wins." % R["turns"][1],
        "If the squares are level, the player with more food and gold together wins. If that is level too, it is a draw.",
    ])
    doc.head("A turn")
    doc.para("First your food and gold come in. Then you take **one action**, or pass. Then the other player does the same.")
    doc.table([("What comes in, each turn", "Food", "Gold"),
               ("Your home", R["home_food"], R["home_gold"]),
               ("Each farm", "%d, or %d on plain" % (R["farm_poor"], R["farm_good"]), ""),
               ("Each mine", "", "%d, or %d on hill" % (R["mine_poor"], R["mine_good"]))], (70, 52, 52))
    doc.para("Red gets nothing in on the very first turn of the game. Nobody can hold more than %d food or %d gold."
          % (R["store_max"], R["store_max"]))

    doc.head("The actions, and what they cost")
    doc.table(price_rows(), (26, 96, 52))
    doc.para("**A bigger realm pays more.** Add 1 to every price for each three squares you hold. With 3, 4 or 5 "
          "squares everything costs 1 more; with 6, 7 or 8, 2 more; and so on. Your home counts as a square.")
    doc.para("**Claim.** Put a flag of yours on the square. **Farm, mine, fort.** Swap your flag for the building. "
          "A square holds one thing, and a building stays. Nothing can be built on a home. "
          "**Attack.** Pay, take the rival's piece off the board, and put a flag of yours there. What stood on "
          "the square is lost.")
    doc.head("What makes a square dear to take")
    doc.table([("The square you attack", "Added to the %d gold" % R["attack_base"]),
               ("Is wood", R["attack_wood"]), ("Has a fort", R["attack_fort"]),
               ("Each square sharing an edge with it that its owner also holds", "%d each" % R["attack_support"]),
               ("Is the home", R["attack_home"])], (120, 54))
    doc.para("So one square pushed out in front is cheap to take, and a square in the middle of a realm is dear. "
          "Squares that only touch at a corner are not beside each other.")
    doc.head("Two rules that stop an attack")
    doc.steps([
        "**A fort shields its neighbours.** A square that shares an edge with a fort of its owner's cannot be "
        "attacked while that fort stands. The fort itself can be, at its price. One fort beside a home keeps the "
        "home safe until the fort falls.",
        "**No taking straight back.** A square taken by attack cannot be attacked in the other player's very "
        "next turn. Lay the new flag on its side to show it, and stand it up when your own next turn begins.",
    ])
    doc.head("A way to start")
    doc.para("These come from thousands of games the computer played against itself while the rules were tuned. "
          "They are a place to begin.")
    doc.steps([
        "**Claim first.** You start with food and no gold, and claiming is what food is for.",
        "**Then build as gold comes in.** Farms on plain and mines on hill give double.",
        "**Mix it.** In those games a player that only claimed, only built or only made forts lost most of the "
        "time. Claiming, building and attacking together won.",
        "**Keep your squares together.** Each neighbour makes a square 3 gold dearer to take.",
        "**One fort beside your home** when the rival comes near. A fort on every border square costs too many turns.",
        "**Attack what stands alone.**",
    ])
    doc.head("Printing in 3D")
    doc.para("The STL files are in millimetres and need no supports. Print the pieces lying flat, as they are in "
          "the file; they stand on their foot. Each is the cartridge's own picture of %d by 5 blocks, %g mm a "
          "block and %g mm thick, on a foot. Print a set in red and a set in blue. tile.stl is a land tile: "
          "print 48 in four colours, green for plain, brown for hill, dark green for wood and light blue for "
          "water, in the numbers the land's page gives. board.stl is the whole board, 210 by 158 mm. "
          "board-half.stl is half of it, 106 by 158 mm: print two and put them side by side."
          % (3, BLOCK, DEEP))
    doc.head("About this set")
    doc.para("Stake & Claim is made with the help of generative AI models, under the direction of Michael Borck. "
             "The models wrote the game's rules, its code and this rule book, and a program they wrote drew the "
             "boards, the counters and the 3D files from the game's own tables. The full account is AI-USE.md at "
             "github.com/retroverse-studios/stake-and-claim.")
    doc.para("The rules here are the cartridge's, which a test holds to a Python version over whole games. The "
             "3D files are new. A program checked that each is a closed shape of the stated size; how well they "
             "fit off a printer is not yet known, so print one piece and one tile before a whole set. Mistakes "
             "may remain. If you find one, please open an issue or send a pull request: "
             "github.com/retroverse-studios/stake-and-claim/issues")
    doc.para("The game learns from the strategy games that came before it and takes no code, names, maps or art from "
          "them; PRIOR-ART.md in the same place lists them. More 2600 games: 2600.retroverse.studio. "
          "The rule book, boards and counters are under CC BY-NC-SA 4.0. Atari and Atari 2600 are trademarks of "
          "their owner, which has no part in this.")
    doc.output(os.path.join(OUT, "rules.pdf"))


def solo_pdf():
    """The solo sheet: a rival one person runs with a die. Its rule and its
    trial are tabletop/solo.py."""
    import solo
    doc = Doc("P")
    doc.add_page()
    doc.set_font("Helvetica", "B", 15)
    doc.set_text_color(*INK)
    doc.cell(0, 8, "Stake & Claim on a table, for one", new_x="LMARGIN", new_y="NEXT")
    doc.ln(1)
    doc.para("With nobody to play against, you can run the rival yourself with one die. You are red and play by "
             "the rule book. Blue follows the rule below and makes no choices of its own. It pays the same prices "
             "you do, with the same rules about forts and about not taking a square straight back.")
    doc.head("Blue's turn")
    doc.para("First blue's food and gold come in, as yours do. Then:")
    doc.steps(solo.RULE)
    doc.head("Three levels")
    doc.para("Blue plays a simple game, so a harder rival is one with more coming in.")
    doc.table([("Level", "Each turn, on top of what comes in, blue gets")] +
              [(name.capitalize(), "nothing more" if more == 0 else "%d food and %d gold more" % (more, more))
               for name, more in solo.LEVELS], (40, 120))
    doc.head("How strong it is")
    won = solo.trial()
    doc.para("This rule was tried by a program before anyone printed it: %d games at each level against each of "
             "four computer players as red, on all 32 lands. The table is the share of those games blue won. "
             "The careless player makes any move at random. The other three are the players behind the "
             "cartridge's rival at its easy, normal and hard levels, which play a careful game. So blue beats a "
             "beginner at any level, and at hard it wins about half its games against the cartridge's normal player."
             % (10 * len(solo.gen.LANDS)))
    doc.table([("Blue's level", "Careless", "Easy player", "Normal player", "Hard player")] +
              [(name.capitalize(),) + tuple("%d%%" % won[name][k] for k in ("careless", "plain", "shrewd", "sharp"))
               for name, _ in solo.LEVELS], (40, 30, 30, 32, 30))
    doc.para("That trial is a program's: tabletop/solo.py at github.com/retroverse-studios/stake-and-claim. "
             "If the rule is unclear or plays badly at your table, please open an issue there.")
    doc.output(os.path.join(OUT, "solo.pdf"))
    return won


# ---- pictures to look at ----

def look(made):
    import subprocess
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    build = os.path.join(HERE, "build")
    os.makedirs(build, exist_ok=True)
    names = [n + ".stl" for n, _ in PIECES] + ["board-half.stl"]
    fig = plt.figure(figsize=(15, 5))
    for k, name in enumerate(names):
        ax = fig.add_subplot(1, len(names), k + 1, projection="3d")
        tris = made[name]
        ax.add_collection3d(Poly3DCollection(tris, facecolor=(0.8, 0.25, 0.25), edgecolor=(0.3, 0.05, 0.05), linewidth=0.2))
        top = max(max(p[i] for t in tris for p in t) for i in range(3))
        ax.set_xlim(0, top), ax.set_ylim(0, top), ax.set_zlim(0, top)
        ax.view_init(elev=55, azim=-70)
        ax.set_title(name)
        ax.set_axis_off()
    fig.savefig(os.path.join(build, "stl.png"), dpi=80)
    fig = plt.figure(figsize=(10, 2.6), facecolor="black")       # for the web page: the five pieces, red and blue
    for k, (name, _) in enumerate(PIECES * 2):
        ax = fig.add_subplot(1, 10, k + 1, projection="3d", facecolor="black")
        tris = [[(p[0], p[2], p[1]) for p in t] for t in made[name + ".stl"]]      # standing on its foot
        ink = ((0.78, 0.24, 0.24), (0.4, 0.08, 0.08)) if k < 5 else ((0.3, 0.34, 0.82), (0.1, 0.1, 0.4))
        ax.add_collection3d(Poly3DCollection(tris, facecolor=ink[0], edgecolor=ink[1], linewidth=0.4))
        ax.set_xlim(0, 20), ax.set_ylim(-6, 14), ax.set_zlim(0, 24)
        ax.set_box_aspect((20, 20, 24), zoom=1.15)
        ax.view_init(elev=14, azim=-72)
        ax.set_axis_off()
    fig.subplots_adjust(0, 0, 1, 1, 0, 0)
    fig.savefig(os.path.join(TOP, "site", "assets", "tabletop-pieces.png"), dpi=96, facecolor="black")
    subprocess.run(["pdftoppm", "-r", "45", "-png", "-f", "16", "-l", "16", "-singlefile",
                    os.path.join(OUT, "lands.pdf"), os.path.join(TOP, "site", "assets", "tabletop-land")], check=True)
    for pdf in ("rules", "pieces", "lands", "board", "solo"):
        subprocess.run(["pdftoppm", "-r", "50", "-png", "-l", "3", os.path.join(OUT, pdf + ".pdf"),
                        os.path.join(build, pdf)], check=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    made, whole, half = make_stls()
    board_pdf()
    lands_pdf()
    pieces_pdf()
    rules_pdf()
    solo_pdf()
    names = sorted(n for n in os.listdir(OUT) if n.endswith((".stl", ".pdf")) and not n.startswith("."))
    with zipfile.ZipFile(os.path.join(OUT, "stake-and-claim-tabletop.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            z.write(os.path.join(OUT, n), "stake-and-claim-tabletop/" + n)
    for name, tris in made.items():
        size = [max(p[i] for t in tris for p in t) for i in range(3)]
        print("%-15s %5d triangles, closed, %g x %g x %g mm" % (name, len(tris), *size))
    print("the board %g x %g mm, a half %g x %g mm; %d files in the zip" % (*whole, *half, len(names)))
    if "--check" in sys.argv:
        look(made)


if __name__ == "__main__":
    main()
