#!/usr/bin/env python3
"""Makes the game's printed extras, into site/extras/.

    python3 extras/make.py              writes the PDFs
    python3 extras/make.py --check      also saves pictures of their pages in extras/build/

    manual.pdf      the manual, A5 pages (print two to a sheet, or as a booklet)
    reference.pdf   a quick reference card, A4, two sides
    atlas.pdf       the 32 lands on one sheet
    label.pdf       a cartridge's main label and end label, with bleed and cut lines
    box-front.pdf   a box front, 140 by 190 mm

As the tabletop set, these are drawn from the game's own tables: the
pictures, the lands and their names, and every price. The screens in the
manual are the pictures in site/assets/. The painting is art/hero.png.

Needs fpdf2 and Pillow and, for --check, pdftoppm.
"""
import importlib.util
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location("tabletop", os.path.join(TOP, "tabletop", "make.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
S, M, gen, R = T.S, T.M, T.gen, T.R
from PIL import Image       # noqa: E402

OUT = os.path.join(TOP, "site", "extras")
ASSETS = os.path.join(TOP, "site", "assets")
PAINTING = os.path.join(TOP, "art", "hero.png")
RED, BLUE, GOLD, INK, PALE = T.RED, T.BLUE, T.GOLD, T.INK, T.PALE
FOOT = "Stake & Claim. stake-and-claim.retroverse.studio. Made with the help of generative AI models."
ISSUES = "github.com/retroverse-studios/stake-and-claim/issues"

THINGS = [(S.P_HOME, "Home", "A house. Brings in %d food and %d gold a turn. Lose it and you lose the game."
           % (R["home_food"], R["home_gold"])),
          (0, "Claim", "A flag. A square of yours with nothing built on it."),
          (1, "Farm", "A fenced field. %d food a turn, %d on plain." % (R["farm_poor"], R["farm_good"])),
          (2, "Mine", "Works with a chimney. %d gold a turn, %d on hill." % (R["mine_poor"], R["mine_good"])),
          (3, "Fort", "A tower. Dear to take, and your squares beside it cannot be taken while it stands."),
          (S.P_BLOCK, "Unseen", "A solid block in the rival's colour: a square of theirs you have not seen.")]
MENU = [("?", "Explore", "Free, once a turn"), ("flag", "Claim", "Food"), ("field", "Farm", "Gold"),
        ("works", "Mine", "Gold"), ("tower", "Fort", "Gold"), ("sword", "Attack", "Gold"), (">", "End the turn", "Two taps")]
LANDS = [("Plain", "green", "Farms give double"), ("Hill", "brown", "Mines give double"),
         ("Wood", "dark green", "%d more to take" % R["attack_wood"]), ("Water", "light blue", "Cannot be claimed")]
START = [
    "**Explore every turn.** It is free, and you cannot claim or attack what you have not seen.",
    "**Claim first.** You start with food and no gold, and claiming is what food is for.",
    "**Then build as gold comes in.** Farms on plain and mines on hill give double. Keep food and gold coming in at about the same rate.",
    "**Mix it.** In the trials a player that only claimed, only built or only made forts lost most of its games. Claiming, building and attacking together won.",
    "**Keep your squares together.** Each neighbour makes a square %d gold dearer to take." % R["attack_support"],
    "**One fort beside your home** when the rival comes near. A fort on every border square costs too many turns.",
    "**Attack what stands alone,** and watch the bar at the top: if no home falls, squares decide it at turn %d." % R["turns"][1],
]


def crop(path, ratio, focus=0.5):
    """A picture cut to width over height = ratio, keeping the part round focus (0 left, 1 right)."""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    if w / h > ratio:
        nw = int(h * ratio)
        x = int((w - nw) * focus)
        return im.crop((x, 0, x + nw, h))
    nh = int(w / ratio)
    return im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))


def name_at(doc, x, width, y):
    """The blocky name, `width` wide. Returns its height."""
    size = width / 32
    doc.name(x, y, size)
    return 84 * size / 6.4


def mini(doc, x, y, cell, land, owner=None, building=None, mark=None):
    """A small board: the land's colours, and in each owned square its picture."""
    for j, row in enumerate(land):
        for i, t in enumerate(row):
            doc.set_fill_color(*T.LAND_INK[t])
            doc.rect(x + i * cell, y + j * cell, cell, cell, style="F")
            if owner and owner[j][i]:
                ink = RED if owner[j][i] == 1 else BLUE
                pic = S.P_HOME if building[j][i] == "H" else building[j][i]
                doc.set_fill_color(255, 255, 255)
                doc.rect(x + i * cell + cell * 0.14, y + j * cell + cell * 0.1, cell * 0.72, cell * 0.8, style="F")
                b = cell * 0.13
                doc.blocks(S.PICTURES[pic].split(), x + i * cell + cell / 2 - 1.5 * b, y + j * cell + cell / 2 - 2.5 * b, b, ink)
    doc.set_draw_color(60, 60, 60)
    doc.set_line_width(0.15)
    for i in range(len(land[0]) + 1):
        doc.line(x + i * cell, y, x + i * cell, y + len(land) * cell)
    for j in range(len(land) + 1):
        doc.line(x, y + j * cell, x + len(land[0]) * cell, y + j * cell)
    if mark:
        doc.set_draw_color(0, 0, 0)
        doc.set_line_width(0.7)
        doc.rect(x + mark[0] * cell, y + mark[1] * cell, cell, cell)
        doc.set_line_width(0.2)


def example(squares):
    """A game laid out by hand, for the pictures of prices. squares: {(x, y): (owner, building)}.
    Red holds two squares, so nothing is added for its size."""
    g = M.Game(seed=1)
    g.land = [[M.PLAIN] * M.W for _ in range(M.H)]
    g.owner = [[0] * M.W for _ in range(M.H)]
    g.building = [[M.NONE] * M.W for _ in range(M.H)]
    for (x, y), (who, b) in squares.items():
        g.owner[y][x], g.building[y][x] = who, b
    assert g.size_tax(1) == 0
    return g


def example_picture(doc, x, y, g, x0, y0, w, h, mark, cell=9):
    land = [row[x0:x0 + w] for row in g.land[y0:y0 + h]]
    owner = [row[x0:x0 + w] for row in g.owner[y0:y0 + h]]
    building = [row[x0:x0 + w] for row in g.building[y0:y0 + h]]
    mini(doc, x, y, cell, land, owner, building, (mark[0] - x0, mark[1] - y0))


def strategy_examples(doc):
    """Three small boards with the price of the marked square, worked out by the model."""
    alone = example({(1, 2): (1, 0), (1, 3): (1, 0), (2, 2): (2, 0)})
    line = example({(1, 2): (1, 0), (1, 3): (1, 0), (2, 2): (2, 0), (3, 2): (2, 0), (2, 1): (2, 0)})
    fort = example({(1, 2): (1, 0), (1, 3): (1, 0), (2, 2): (2, 0), (3, 2): (2, M.FORT), (2, 1): (2, 0)})
    a, b = alone.attack_cost(1, 2, 2), line.attack_cost(1, 2, 2)
    assert fort.shielded(2, 2) and not fort.shielded(3, 2)
    c = fort.attack_cost(1, 3, 2)
    y = doc.get_y() + 1
    x = doc.l_margin
    texts = ["Alone: %d gold to take." % a, "With two of its own beside it: %d gold." % b,
             "Beside its fort: cannot be taken. The fort itself would cost %d, if red could reach it." % c]
    for k, g in enumerate((alone, line, fort)):
        example_picture(doc, x + k * 42, y, g, 0, 0, 4, 4, (2, 2))
        doc.set_xy(x + k * 42, y + 37)
        doc.set_font("Helvetica", "", 8)
        doc.set_text_color(*INK)
        doc.multi_cell(38, 3.8, texts[k], align="L")
    doc.set_y(y + 52)
    return a, b, c


# ---- the manual ----

TIPS = [('NEVER IDLE', 'You ended 3 or more turns with nothing done, when there was something you could have done'), ('LOOK AROUND', 'You skipped 5 or more looks, and more than you took'), ('BUILD FORTS', 'You lost 3 or more squares over the number you took'), ('FARM PLAINS', '3 or more of your farms are off the plain'), ('MINE HILLS', '3 or more of your mines are off the hill'), ('SPEND GOLD', '20 or more gold was left in your store'), ('MORE MINES', '40 or more food was left. Food only pays for claims, so that much means too many farms'), ('WELL PLAYED, or TRY AGAIN', 'None of those')]


def manual_pdf():
    doc = T.Doc("P", "A5", margin=12, title="Stake & Claim: the manual")
    doc.foot = FOOT
    doc.set_auto_page_break(True, 14)
    W = 148 - 24

    def need(mm):
        """A new page, if less than this much of the page is left."""
        if doc.get_y() + mm > 210 - 14:
            doc.add_page()

    # the cover
    doc.add_page()
    doc.set_fill_color(18, 28, 22)
    doc.rect(0, 0, 148, 210, style="F")
    doc.image(crop(PAINTING, 148 / 100), 0, 0, 148, 100)
    doc.set_fill_color(0, 0, 0)
    doc.rect(14, 108, 120, 60, style="F")
    name_at(doc, 24, 100, 114)
    doc.set_text_color(235, 225, 200)
    doc.set_font("Helvetica", "B", 13)
    doc.set_xy(0, 176)
    doc.cell(148, 7, "GAME MANUAL", align="C", new_x="LMARGIN", new_y="NEXT")
    doc.set_font("Helvetica", "", 9.5)
    doc.cell(0, 5, "A small strategy game for the Atari 2600. An early build.", align="C", new_x="LMARGIN", new_y="NEXT")
    doc.cell(0, 5, "RetroVerse Studios", align="C")

    need(60)
    doc.head("Two realms, one land")
    doc.para("Two realms start in opposite corners of a land of 8 squares by 6 and grow towards each other, a square "
             "at a time. You are player 1, red, in the bottom left. The rival is blue, in the top right, and is "
             "played by the cartridge or by a second person. You take turns, as in a board game, and nothing "
             "moves while you think. The whole land is on one screen.")
    doc.head("How you win")
    doc.steps(["**Take the rival's home.** The game ends at once and you win. The rival can do the same to you.",
               "**Or hold more squares after turn %d.** If no home has fallen, the squares are counted." % R["turns"][1],
               "If the squares are level, the realm with more food and gold in store wins."])
    doc.head("Starting")
    doc.para("The cartridge is 32K, type 3E. It plays from a multi-cartridge, in the Stella emulator, and in the "
             "browser on the game's page. On the title, push up or down to choose START or SETTINGS and press fire.")
    y = doc.get_y()
    doc.image(os.path.join(ASSETS, "title.png"), 12, y, 60)
    doc.image(os.path.join(ASSETS, "settings.png"), 76, y, 60)
    doc.set_y(y + 42)
    need(60)
    doc.para("**The settings.** Up and down choose a line; left and right change it. Fire goes back to the title.")
    doc.table([("Line", "Choices"),
               ("Players", "One figure: you against the cartridge. Two: two people, passing the joystick"),
               ("Level", "EASY, NORMAL or HARD: how well the cartridge plays"),
               ("Fog", "FOG ON: you see only the land your realm has reached. FOG OFF: both see it all"),
               ("Sound", "On or off"),
               ("Land", "One of 32, by name. They are all in the atlas")], (24, W - 24))

    need(60)
    doc.head("The screen")
    y = doc.get_y()
    doc.image(os.path.join(ASSETS, "midgame.png"), 12, y, 78)
    doc.set_xy(94, y)
    doc.set_font("Helvetica", "", 8.6)
    doc.set_left_margin(94)
    doc.multi_cell(42, 4.2, "From the top:\n**1.** Who is ahead: a bar from the middle, red to the left, blue to the "
                            "right, a block for each square in the lead.\n**2.** The turns left.\n**3.** The land.\n"
                            "**4.** Your food, green, and your gold, yellow.\n**5.** The price of the marked action.\n"
                            "**6.** The menu, and the white marker under it.", markdown=True, align="L")
    doc.set_left_margin(12)
    doc.set_y(y + 56)
    doc.para("Each square you own shows a picture in red; the rival's are blue. Under the picture is a bar for "
             "the land. Dark squares are land you have not seen. A square that changes flashes.")
    need(74)
    y = doc.get_y()
    for k, (pic, name, text) in enumerate(THINGS):
        yy = y + k * 11.5
        doc.blocks(S.PICTURES[pic].split(), 14, yy, 1.9, RED if pic != S.P_BLOCK else BLUE)
        doc.set_xy(24, yy)
        doc.set_font("Helvetica", "B", 9.5)
        doc.set_text_color(*INK)
        doc.cell(18, 4.6, name)
        doc.set_font("Helvetica", "", 9.5)
        doc.multi_cell(W - 30, 4.6, text, align="L")
    doc.set_y(y + 6 * 11.5 + 1)
    need(34)
    doc.table([("Land", "Its bar", "What it does")] + LANDS, (24, 34, W - 58))

    need(60)
    doc.head("A turn")
    doc.para("First your food and gold come in. Then you may **explore once**, which is free, and take "
             "**one action**. Then the rival does the same.")
    doc.steps(["Move the cursor to a square. The menu shows, as small pictures, what you can do there and can pay for.",
               "Hold fire and push left or right to move the white marker to the action you want. Its price shows "
               "above the menu: a dash for each 5 and a dot for each 1, under the food or under the gold.",
               "Tap fire to do it. A low note means the menu does not offer that action here.",
               "The last picture ends your turn. It takes **two taps**: the first makes the marker blink, and "
               "moving the cursor takes it back."])
    need(56)
    doc.table([("Menu, left to right", "Does", "Paid in")] + [(a if len(a) > 1 else '"%s"' % a, b, c) for a, b, c in MENU],
              (40, 46, W - 86))
    doc.para("If a picture is missing from the menu, you cannot do that on this square, or cannot pay for it yet. "
             "While the rival thinks the menu is dark.")
    need(62)
    doc.head("The controls")
    doc.table([("Joystick", "Move the cursor"), ("Fire held, left or right", "Move the marker along the menu"),
               ("Fire tapped", "Do the marked action"), ("RESET", "Back to the title, settings kept"),
               ("SELECT", "On the title: the settings, and back"),
               ("Left difficulty", "B striped, A filled"), ("TV type", "Colour, or greys")], (46, W - 46), head=False)

    need(60)
    doc.head("What things cost")
    doc.table(T.price_rows(), (20, 68, W - 88))
    doc.para("**A bigger realm pays more.** Every price goes up by 1 for each three squares you hold. "
             "Exploring is free, once a turn, and shows a hidden square and the eight round it.")
    doc.para("**What comes in each turn:** %d food and %d gold from your home; %d food from a farm, %d on plain; "
             "%d gold from a mine, %d on hill. You start with %d food. You move first, so nothing comes in on "
             "your first turn, and the rival starts with %d gold."
             % (R["home_food"], R["home_gold"], R["farm_poor"], R["farm_good"], R["mine_poor"], R["mine_good"],
                R["start_food"], R["second_gold"]))
    need(50)
    doc.head("Taking a square")
    doc.table([("The square you attack", "Added to the %d gold" % R["attack_base"]),
               ("Is wood", R["attack_wood"]), ("Has a fort", R["attack_fort"]),
               ("Each square beside it that its owner also holds", "%d each" % R["attack_support"]),
               ("Is the home", R["attack_home"])], (84, W - 84))
    need(44)
    doc.steps(["**A fort shields its neighbours.** A square beside its owner's fort cannot be taken while the "
               "fort stands. Take the fort first.",
               "**No taking straight back.** A square taken by force cannot be taken back on the very next turn."])
    doc.para("**If the rival takes a square of yours:** you cannot take it back next turn. The turn after, you "
             "can, if you have the gold. It comes back bare, and the turn after that is the first you can build on it.")

    need(60)
    doc.head("A way to start")
    doc.para("These come from thousands of games the computer played against itself while the rules were tuned. "
             "They are a place to begin.")
    doc.steps(START)
    need(76)
    doc.head("Why a line is stronger")
    doc.para("Red wants the marked blue square. Red holds two squares, so nothing is added for its size.")
    strategy_examples(doc)

    need(160)
    doc.head("When the game is over")
    doc.para("A short tune plays: rising if you won, falling if the computer did. The fog lifts and the board "
             "stays to look at. Press fire for the menu. Up and down choose a line, and fire does it.")
    doc.table([("The menu", "What it does"),
               ("REPORT CARD", "Your card. Push the stick for its second page, and again for the rival's two"),
               ("QR CODE", "A square code that opens the game on your phone. It takes a few seconds to draw"),
               ("NEW GAME", "The title, to start another game")], (30, W - 30))
    doc.para("Fire on the card or the code comes back to the menu. SELECT or RESET goes to the title.")
    y = doc.get_y() + 1
    doc.image(os.path.join(ASSETS, "card.png"), 12, y, W)
    doc.set_y(y + W * 424 / 1296 + 1)
    doc.set_font("Helvetica", "", 7.5)
    doc.multi_cell(W, 3.6, "The card of a game in which red ended nearly every turn with nothing done.", align="L")
    doc.ln(1)
    doc.table([("Line", "What it counts"),
               ("LOOKED 0/21", "Turns with a look round, of the turns that still had something to find"),
               ("IDLE", "Turns you ended with nothing done, when there was something you could have done"),
               ("RICH 0/0", "Farms on plain and mines on hill, of all the farms and mines you built"),
               ("SQUARES", "The squares you held at the end"),
               ("LOST", "Squares the other realm took from you"),
               ("FOOD 43 +2", "Food left in store, and what came in each turn at the end. GOLD is the same")],
              (30, W - 30))
    need(70)
    doc.para("The yellow line on the first page is one thing to try next time: the first of these that fits.")
    doc.table([("It says", "When")] + TIPS, (40, W - 40))

    need(105)
    doc.head("The report on your phone")
    doc.para("Choose QR CODE and point your phone's camera at the square code. Your game opens as a page of "
             "history, with a map that plays every turn again. You can name it, print it and save it. The whole "
             "report is in the link the code holds. Saved games stay in that browser, on that device, and "
             "nowhere else.")
    y = doc.get_y() + 1
    doc.image(os.path.join(ASSETS, "code.png"), 12, y, 70)
    doc.set_y(y + 70 * 424 / 640 + 1)
    doc.set_font("Helvetica", "", 7.5)
    doc.multi_cell(W, 3.6, "This one works. It is from a game a program lost.", align="L")
    doc.ln(1)
    doc.para("Eight Realms is a book of tactics and strategy: eight games, the turn each was really won, and what "
             "each habit is worth. It is at stake-and-claim.retroverse.studio/eight-realms.html")

    need(60)
    doc.head("The rival")
    doc.para("The cartridge gives every move open to it a score and makes the best one. It sees only the land "
             "its own realm has explored, and it pays the prices you pay. At EASY there is more chance in what "
             "it picks. At NORMAL it takes the best-scoring move every time. At HARD it also guards its home "
             "with a fort when you come near, and saves up for your home.")
    doc.head("On a table")
    doc.para("The game's page also has a tabletop set: the same rules as a board game for two, with pieces to "
             "print on card or on a 3D printer, and a sheet for playing alone against a rival run by a die.")
    need(80)
    doc.head("About this cartridge")
    doc.para("Stake & Claim is made with the help of generative AI models, under the direction of Michael Borck. "
             "The models drafted the brief, wrote the rules in Python, the 6507 assembly, the tests and this "
             "manual, and a generative image model painted the picture on the cover. Michael chose what the game "
             "is. In his words: 'I check the work by playing it. I do not review the code line by line; the "
             "automated checks do that job.' A test plays whole games on the cartridge and holds every move to "
             "the Python rules.")
    doc.para("The people of the Atari 2600 scene worked out the methods this game stands on, and they are the "
             "experts. The game learns from the strategy games that came before it and takes no code, names, "
             "maps or art from them. AI-USE.md and PRIOR-ART.md at github.com/retroverse-studios/stake-and-claim "
             "give the full account.")
    doc.para("Mistakes may remain. If you find one, please open an issue or send a pull request: " + ISSUES)
    doc.para("More games: 2600.retroverse.studio. Atari and Atari 2600 are trademarks of their owner, which has "
             "no part in this.")
    doc.output(os.path.join(OUT, "manual.pdf"))


# ---- the reference card ----

def reference_pdf():
    doc = T.Doc("L", "A4", margin=12, title="Stake & Claim: quick reference")
    doc.foot = FOOT
    doc.set_auto_page_break(False)
    half = (297 - 36) / 2

    def column(n):
        doc.set_left_margin(12 + n * (half + 12))
        doc.set_right_margin(297 - (12 + n * (half + 12)) - half)
        doc.set_xy(12 + n * (half + 12), 12)

    doc.add_page()
    column(0)
    name_at(doc, 12, 60, 12)
    doc.set_xy(78, 16)
    doc.set_font("Helvetica", "B", 15)
    doc.set_text_color(*INK)
    doc.cell(60, 8, "Quick reference")
    doc.set_y(42)
    doc.head("What is on a square")
    y = doc.get_y()
    for k, (pic, name, text) in enumerate(THINGS):
        yy = y + k * 11
        doc.blocks(S.PICTURES[pic].split(), 14, yy, 1.8, RED if pic != S.P_BLOCK else BLUE)
        doc.set_xy(24, yy)
        doc.set_font("Helvetica", "B", 9.5)
        doc.set_text_color(*INK)
        doc.cell(18, 4.6, name)
        doc.set_font("Helvetica", "", 9.5)
        doc.multi_cell(half - 30, 4.6, text, align="L")
    doc.set_y(y + 6 * 11 + 1)
    doc.table([("Land", "Its bar", "What it does")] + LANDS, (26, 36, half - 62))
    doc.head("How you win")
    doc.para("Take the rival's home, or hold more squares after turn %d. If the squares are level, more food "
             "and gold in store." % R["turns"][1])
    column(1)
    doc.head("A turn")
    doc.para("Food and gold come in. Explore once, free. Then one action.")
    doc.table([("Menu, left to right", "Does", "Paid in")] + [(a if len(a) > 1 else '"%s"' % a, b, c) for a, b, c in MENU],
              (42, 46, half - 88))
    doc.head("The controls")
    doc.table([("Joystick", "Move the cursor"), ("Fire held, left or right", "Move the marker along the menu"),
               ("Fire tapped", "Do the marked action. Twice to end the turn"),
               ("RESET", "Back to the title, settings kept"), ("SELECT", "On the title: the settings, and back"),
               ("Left difficulty", "B striped, A filled"), ("TV type", "Colour, or greys")], (46, half - 46), head=False)
    doc.head("The screen, from the top")
    doc.para("Who is ahead (a bar from the middle). The turns left. The land. Your food, green, and gold, yellow. "
             "The price of the marked action: a dash is 5, a dot is 1. The menu and its white marker.")

    doc.add_page()
    column(0)
    doc.head("What comes in each turn")
    doc.table([("From", "Food", "Gold"), ("Your home", R["home_food"], R["home_gold"]),
               ("A farm", "%d, or %d on plain" % (R["farm_poor"], R["farm_good"]), ""),
               ("A mine", "", "%d, or %d on hill" % (R["mine_poor"], R["mine_good"]))], (40, 44, half - 84))
    doc.head("What things cost")
    doc.table(T.price_rows(), (20, 72, half - 92))
    doc.para("**Add 1 to every price for each three squares you hold.**")
    doc.table([("Squares you hold", "0-2", "3-5", "6-8", "9-11", "12-14", "15-17", "18-20"),
               ("Added", 0, 1, 2, 3, 4, 5, 6)], (34,) + ((half - 34) / 7,) * 7)
    doc.head("Taking a square")
    doc.table([("The square you attack", "Added to the %d gold" % R["attack_base"]),
               ("Is wood", R["attack_wood"]), ("Has a fort", R["attack_fort"]),
               ("Each square beside it that its owner also holds", "%d each" % R["attack_support"]),
               ("Is the home", R["attack_home"])], (88, half - 88))
    column(1)
    doc.head("Two rules that stop an attack")
    doc.steps(["**A fort shields its neighbours.** A square beside its owner's fort cannot be taken while the fort stands.",
               "**No taking straight back.** A square taken by force cannot be taken back on the very next turn."])
    doc.head("A lost square")
    doc.table([("Turn", "What you can do"), ("The rival takes it", ""), ("Your next turn", "Not take it back"),
               ("The turn after", "Take it back, if you can pay"), ("The turn after that", "Build on it")], (44, half - 44))
    doc.head("A way to start")
    doc.steps(START)
    doc.output(os.path.join(OUT, "reference.pdf"))


# ---- the atlas ----

def atlas_pdf():
    doc = T.Doc("P", "A4", margin=12, title="Stake & Claim: the 32 lands")
    doc.foot = FOOT
    doc.set_auto_page_break(False)
    doc.add_page()
    doc.set_font("Helvetica", "B", 14)
    doc.set_text_color(*INK)
    doc.text(12, 14, "Stake & Claim: the 32 lands")
    doc.set_font("Helvetica", "", 8.5)
    x = 92
    for t, (name, _, what) in enumerate(LANDS):
        doc.set_fill_color(*T.LAND_INK[t])
        doc.rect(x, 10.5, 4, 4, style="F")
        doc.text(x + 5, 13.8, "%s" % name)
        x += 27
    doc.set_xy(12, 17)
    doc.multi_cell(186, 4.2, "Red's home is bottom left and blue's top right. Each land's bottom half is its top half "
                             "turned round, so neither side starts better off. Choose one on the settings page. Under "
                             "each name: how many squares of plain (P), hill (H), wood (Wd) and water (Wa).", align="L")
    cell = 4.6
    for n, seed in enumerate(gen.LANDS):
        land = M.Game(seed=seed).land
        x, y = 17 + (n % 4) * 47, 33 + (n // 4) * 31.5
        owner = [[0] * M.W for _ in range(M.H)]
        building = [[0] * M.W for _ in range(M.H)]
        owner[M.H - 1][0], owner[0][M.W - 1] = 1, 2
        building[M.H - 1][0] = building[0][M.W - 1] = "H"
        mini(doc, x, y, cell, land, owner, building)
        count = [sum(row.count(t) for row in land) for t in range(4)]
        doc.set_font("Helvetica", "B", 8)
        doc.set_text_color(*INK)
        doc.text(x, y - 1, "%d  %s" % (n + 1, S.LAND_NAMES[n].capitalize()))
        doc.set_font("Helvetica", "", 6.3)
        doc.set_text_color(*PALE)
        doc.text(x + 21, y - 1, "P%d H%d Wd%d Wa%d" % tuple(count))
    doc.output(os.path.join(OUT, "atlas.pdf"))


# ---- the label and the box front ----

LABEL_W, LABEL_H, END_H, BLEED = 69.85, 85.725, 14.29, 3.2      # 2 3/4 by 3 3/8 inches, and 9/16; 1/8 inch of bleed


def cut_marks(doc, x, y, w, h):
    doc.set_draw_color(120, 120, 120)
    doc.set_line_width(0.15)
    for cx, dx in ((x, -1), (x + w, 1)):
        for cy, dy in ((y, -1), (y + h, 1)):
            doc.line(cx + dx * (BLEED + 1), cy, cx + dx * (BLEED + 6), cy)
            doc.line(cx, cy + dy * (BLEED + 1), cx, cy + dy * (BLEED + 6))


def label_pdf():
    doc = T.Doc("P", "A4", margin=14, title="Stake & Claim: cartridge label")
    doc.foot = FOOT
    doc.set_auto_page_break(False)
    doc.add_page()
    doc.set_font("Helvetica", "B", 13)
    doc.set_text_color(*INK)
    doc.text(14, 16, "Stake & Claim: a cartridge label")
    doc.set_font("Helvetica", "", 9.5)
    doc.set_xy(14, 20)
    doc.multi_cell(182, 4.8, "The main label is %.1f by %.1f mm (2 3/4 by 3 3/8 inches) and the end label %.1f by %.1f mm "
                             "(2 3/4 by 9/16 inches): the sizes homebrew makers give for a standard Atari 2600 cartridge "
                             "shell. Each is printed %.1f mm larger all round, as bleed. Cut where the grey marks point, "
                             "not at the picture's edge. Print at 100%%, with no scaling, on label paper. Measure your "
                             "shell first: shells differ, and this sheet has not been tried on one."
                    % (LABEL_W, LABEL_H, LABEL_W, END_H, BLEED), align="L")
    x, y = (210 - LABEL_W) / 2, 52
    doc.set_fill_color(0, 0, 0)
    doc.rect(x - BLEED, y - BLEED, LABEL_W + 2 * BLEED, LABEL_H + 2 * BLEED, style="F")
    hgt = name_at(doc, x + 6, LABEL_W - 12, y + 6)
    top = y + 6 + hgt + 5
    ph = 36
    doc.image(crop(PAINTING, (LABEL_W + 2 * BLEED) / ph, 0.35), x - BLEED, top, LABEL_W + 2 * BLEED, ph)
    doc.set_text_color(235, 225, 200)
    doc.set_font("Helvetica", "B", 8.5)
    doc.set_xy(x, top + ph + 3)
    doc.cell(LABEL_W, 4, "TWO REALMS. ONE LAND. A RIVAL THAT PLANS.", align="C")
    doc.set_font("Helvetica", "", 7)
    doc.set_xy(x, top + ph + 8.5)
    doc.cell(LABEL_W, 3.5, "RETROVERSE STUDIOS   -   32K, 3E   -   1 OR 2 PLAYERS", align="C")
    cut_marks(doc, x, y, LABEL_W, LABEL_H)
    y2 = y + LABEL_H + 24
    doc.set_fill_color(0, 0, 0)
    doc.rect(x - BLEED, y2 - BLEED, LABEL_W + 2 * BLEED, END_H + 2 * BLEED, style="F")
    doc.set_fill_color(*RED)
    doc.rect(x + 4, y2 + 4.6, 5, 5, style="F")
    doc.set_fill_color(*BLUE)
    doc.rect(x + LABEL_W - 9, y2 + 4.6, 5, 5, style="F")
    doc.set_text_color(255, 255, 255)
    doc.set_font("Helvetica", "B", 15)
    doc.set_xy(x, y2 + 3.6)
    doc.cell(LABEL_W, 7, "STAKE & CLAIM", align="C")
    cut_marks(doc, x, y2, LABEL_W, END_H)
    doc.output(os.path.join(OUT, "label.pdf"))


BOX_W, BOX_H = 140.0, 190.0


def box_pdf():
    doc = T.Doc("P", "A4", margin=14, title="Stake & Claim: box front")
    doc.foot = FOOT
    doc.set_auto_page_break(False)
    doc.add_page()
    doc.set_font("Helvetica", "", 9)
    doc.set_text_color(*INK)
    doc.text(14, 12, "Stake & Claim: a box front, %d by %d mm. A front panel to print, not a box to fold. Cut where the grey marks point."
             % (BOX_W, BOX_H))
    x, y = (210 - BOX_W) / 2, 40
    doc.set_fill_color(0, 0, 0)
    doc.rect(x - BLEED, y - BLEED, BOX_W + 2 * BLEED, BOX_H + 2 * BLEED, style="F")
    hgt = name_at(doc, x + 14, BOX_W - 28, y + 12)
    top = y + 12 + hgt + 10
    ph = 72
    doc.image(crop(PAINTING, (BOX_W + 2 * BLEED) / ph, 0.35), x - BLEED, top, BOX_W + 2 * BLEED, ph)
    doc.set_text_color(235, 225, 200)
    doc.set_font("Helvetica", "B", 13)
    doc.set_xy(x, top + ph + 7)
    doc.cell(BOX_W, 6, "TWO REALMS. ONE LAND. A RIVAL THAT PLANS.", align="C")
    doc.set_font("Helvetica", "", 9.5)
    doc.set_xy(x + 12, top + ph + 16)
    doc.multi_cell(BOX_W - 24, 4.8, "Explore, stake your claims, build and fight, one square at a time. "
                                    "A turn-based strategy game on a single screen, for one player against the "
                                    "cartridge or two with one joystick.", align="C")
    doc.set_font("Helvetica", "", 7.5)
    doc.set_xy(x, y + BOX_H - 10)
    doc.cell(BOX_W, 4, "RETROVERSE STUDIOS   -   A GAME CARTRIDGE FOR THE ATARI 2600   -   32K, 3E", align="C")
    cut_marks(doc, x, y, BOX_W, BOX_H)
    doc.output(os.path.join(OUT, "box-front.pdf"))


def main():
    os.makedirs(OUT, exist_ok=True)
    manual_pdf()
    reference_pdf()
    atlas_pdf()
    label_pdf()
    box_pdf()
    print("written:", ", ".join(sorted(n for n in os.listdir(OUT) if n.endswith(".pdf") and not n.startswith("."))))
    if "--check" in sys.argv:
        build = os.path.join(HERE, "build")
        os.makedirs(build, exist_ok=True)
        for pdf in ("manual", "reference", "atlas", "label", "box-front"):
            subprocess.run(["pdftoppm", "-r", "60", "-png", os.path.join(OUT, pdf + ".pdf"), os.path.join(build, pdf)], check=True)


if __name__ == "__main__":
    main()
