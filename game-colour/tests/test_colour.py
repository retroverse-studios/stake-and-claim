"""Hold the colour cartridge to the model, move by move.

    python3 tests/test_colour.py        (from game-colour/, after make)
    python3 tests/test_colour.py --quick    fewer games

The games are played side by side, one to a processor.

The rules are ../game's, and so is the way of testing them: the model's
players (../model/rivals.py) choose every move, each move is made in the
model and on the cartridge with the stick and the button, in the kit's
cycle-exact 6507, and after every move the cartridge's board, stores, turn
and player must be the model's. Before every move the menu must offer what
the model allows on that square, and nothing else.

What is new is the screen. In the games that look, after every move the
bytes the display routine draws from (the board's four tables and its
colours, and the bars' eight) must be the ones tools/screen.py works out
from the model.

After every game its report card, the menu and the report's QR code are the
model's too: every letter of the link, byte of the message and square of the
code (../tools/report.py, ../tools/send.py). tests/test_report.py has more of that.

Against the cartridge's own player, each of its moves must be the move
../game/tools/rival.py makes with the same dice.
"""
import multiprocessing, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOP = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(TOP, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
import screen as S                  # noqa: E402
import gen                          # noqa: E402  (the one-colour game's, through screen)
import rival                        # noqa: E402
import game as M                    # noqa: E402  (the model)
import balance                      # noqa: E402  (the model's one-idea players)
import report as R                  # noqa: E402  (what a report's link holds)
import send                         # noqa: E402  (and the code of it)

RAM_BOARD, RAM_DL, RAM_QR = 1, 2, 3
HUD_AT = 0x300
HOW = {"home taken": 1, "squares counted": 2, "stores counted": 3}


def letters(lab):
    """The link the cartridge made."""
    n = lab.z("PKLEN")
    return R.GAME + "".join(R.LETTERS[v & 31] for v in lab.m.e3ram[RAM_QR][0x200:0x200 + n - 1])


def shown(lab):
    """The squares in the picture's RAM: six strips, from the bottom row up."""
    ram, starts = lab.m.e3ram[0], (0, 81, 162, 0x100, 0x100 + 81, 0x100 + 162)
    return [list(ram[at + 16:at + 16 + send.N]) for at in starts]


def code_wrong(lab, want, most=900):
    """Run until the QR code is all there. What of it is not the code of the link `want`, in words."""
    for _ in range(most):
        if lab.z("room") == 2 and lab.z("clearing") == 0 and lab.z("QST") == lab.sym["QS_DONE"]:
            break
        lab.frame()
    else:
        return "the code was never finished"
    got = letters(lab)
    if got != want:
        at = next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
        return f"letter {at} of {len(want)} ({len(got)} on the cartridge): {got[max(0, at - 3):at + 8]}, not {want[max(0, at - 3):at + 8]}"
    words = list(lab.m.e3ram[RAM_QR][0x300:0x300 + 2 * send.BLOCK])
    if words != send.message(want):
        return f"the message's bytes {[i for i, (a, b) in enumerate(zip(words, send.message(want))) if a != b][:8]}"
    if shown(lab) != send.strips(send.squares(want)):
        return "the squares are not send.py's"
    return ""


class Table:
    """A cartridge and a model, playing the same game."""

    def __init__(self, land=0):
        self.first_land = land
        self.lab = Lab(os.path.join(ROOT, "build", "stakecolour.bin"),
                       os.path.join(ROOT, "build", "stakecolour.sym"))
        self.wrong = []         # what differed, in words
        self.moves = 0
        self.menus = 0
        self.looks = 0          # times the screen's bytes were compared
        self.level = 2          # the cartridge starts with the shrewd rival,
        self.land = 0           # on its first land
        self.lands = []
        self.think = []         # frames the computer took over each move
        self.rival_moves = 0
        self.flashes = 0        # squares that flashed after a move of the computer's
        self.blocks = 0         # most squares of the computer's shown as blocks at once
        self.stale = False
        self.v = S.View(2)
        self.cards = 0          # pages of the report card compared
        self.tips = set()
        self.tunes = set()
        self.links = []         # the report of each game
        self.fog_off = False
        self.notes = []         # the notes of the tune at the end of a game
        frame = self.lab.run.frame

        def listen(**kw):
            lines = frame(**kw)
            tia = self.lab.m.tia
            if tia[0x15] == 12 and tia[0x19] and self.notes[-1:] != [tia[0x17]]:
                self.notes.append(tia[0x17])
            return lines
        self.lab.run.frame = listen
        self.new()

    def new(self, level=None):
        if level is not None:
            self.level = level
        self.g = gen.new_game(self.level, self.land)
        self.v.level = self.level

    # ---- reading the cartridge
    def z(self, name, i=0):
        return self.lab.z(name, i)

    def poke(self, name, value):
        self.lab.m.ram[self.lab.sym[name] & 0x7F] = value

    def cart_board(self):
        return list(self.lab.m.e3ram[RAM_BOARD][:48])

    def cur(self):
        return self.z("CX"), self.z("CY")

    def say(self, text):
        if len(self.wrong) < 12:
            self.wrong.append("move %d, turn %d: %s" % (self.moves, self.g.turn, text))

    def settle(self, flash=False, limit=400):
        """Run until nothing is waiting to be drawn (and no square flashes)."""
        for _ in range(limit):
            if (self.z("QN") == 0 and self.z("DP") == 48 and self.z("HDIRT") == 0
                    and self.z("CROW") == 0 and self.z("SEEDN") == 48 and (not flash or self.z("FL") == 0)):
                return True
            self.lab.frame()
        self.say("the screen never settled")
        return False

    def same_state(self, what, mode=0):
        g = self.g
        if self.cart_board() != gen.board_bytes(g):
            diff = [i for i, (a, b) in enumerate(zip(self.cart_board(), gen.board_bytes(g))) if a != b]
            self.say("%s: squares %s differ" % (what, diff[:6]))
        got = (self.z("FOOD"), self.z("FOOD", 1), self.z("GOLD"), self.z("GOLD", 1))
        want = (g.food[1], g.food[2], g.gold[1], g.gold[2])
        if got != want:
            self.say("%s: the stores are %s, not %s" % (what, got, want))
        ram = self.lab.m.e3ram[RAM_BOARD]
        if (ram[53], ram[54]) != (g.count(1), g.count(2)):
            self.say("%s: the cartridge counts %d and %d squares, not %d and %d"
                     % (what, ram[53], ram[54], g.count(1), g.count(2)))
        if g.winner is None:
            got = (self.z("TURN"), self.z("PLAYER"), self.z("MODE"))
            want = (g.turn, g.player, mode)
            if got != want:
                self.say("%s: turn, player and mode are %s, not %s" % (what, got, want))
        else:
            want = g.winner | HOW[g.how] << 4
            if (self.z("WINNER"), self.z("MODE")) != (want, 3):
                self.say("%s: the winner byte is $%02X in mode %d, not $%02X in mode 3"
                         % (what, self.z("WINNER"), self.z("MODE"), want))

    def same_screen(self, what):
        """The bytes the display routine reads are the model's."""
        if self.stale:
            self.poke("DP", 0)
            self.stale = False
        if not self.settle(flash=True):
            return
        g, v = self.g, self.v
        self.looks += 1
        cx, cy = self.cur()
        v.cursor = cy * 8 + cx
        v.act = self.z("ACT")
        v.thinking = self.z("MODE") == 6
        ram = self.lab.m.e3ram[RAM_DL]
        board = gen.board_bytes(g)
        over = g.winner is not None
        shown = None if self.z("BLINK") & 0x10 else v.cursor
        want = S.display_list(board, shown, over)
        for t in range(4):
            got = list(ram[t * 128:t * 128 + S.BLINES])
            if got != want[t * 128:t * 128 + S.BLINES]:
                lines = [k for k in range(S.BLINES) if got[k] != want[t * 128 + k]]
                self.say("%s: the board's table %d differs in lines %s" % (what, t, lines[:6]))
        if list(ram[0x200:0x200 + S.BLINES]) != S.line_colours(v.bw):
            self.say("%s: the board's lines' colours differ" % what)
        got = list(ram[HUD_AT:HUD_AT + 8 * S.HUD_N])
        want = S.hud_ram(g, v)
        if got != want:
            names = ["left colour", "right colour", "PF0 left", "PF1 left", "PF2 left", "PF0 right", "PF1 right", "PF2 right"]
            bad = ["%s of band %d ($%02X, not $%02X)" % (names[i // S.HUD_N], i % S.HUD_N, got[i], want[i])
                   for i in range(len(got)) if got[i] != want[i]]
            self.say("%s: the bars differ: %s" % (what, "; ".join(bad[:4])))
        if not over and self.level:
            n = sum(1 for b in board if b & 0x70 == 0x20)
            self.blocks = max(self.blocks, n)

    def mask(self, x, y):
        """What the model's menu offers on a square, as the cartridge's bits."""
        m = 1 << M.PASS
        for action, _, _ in self.g.moves_at(self.g.player, x, y):
            m |= 1 << action
        return m

    # ---- the stick
    def go(self, x, y, walk):
        """The cursor to a square: by the stick, or (faster) straight into memory."""
        if not walk:
            self.poke("CX", x)
            self.poke("CY", y)
            self.poke("HDIRT", self.z("HDIRT") | 0x40)
            self.stale = True       # where the cursor was has not been drawn again
            return
        while self.cur() != (x, y):
            cx, cy = self.cur()
            self.lab.press("R" if cx < x else "L" if cx > x else "D" if cy < y else "U")

    def menu(self, x, y):
        """With the cursor on a square, the menu must be the model's."""
        for _ in range(40):
            if self.z("HDIRT") & 0x40 == 0:
                break
            self.lab.frame()
        self.menus += 1
        want = self.mask(x, y)
        if self.z("MODE") != 0 or self.z("MMASK") & 0x7F != want:
            self.say("the menu on %s is $%02X in mode %d, not $%02X"
                     % (M.square_name(x, y), self.z("MMASK") & 0x7F, self.z("MODE"), want))
            return False
        return True

    def choose(self, action, walk):
        """The marker to an action: fire held and the stick, or straight into memory."""
        if not walk:
            self.poke("ACT", action)
            return True
        lab = self.lab
        right = (action - self.z("ACT")) % 7 <= 3
        for _ in range(8):
            if self.z("ACT") == action:
                break
            for _ in range(2):
                lab.frame(fire=True)
            for _ in range(2):
                lab.frame("R" if right else "L", fire=True)
            lab.frame(fire=True)
        else:
            self.say("the marker never reached action %d" % action)
            return False
        board = self.cart_board()
        lab.frames(3)                   # fire let go after a push: nothing is done
        if self.cart_board() != board or self.z("MODE") != 0:
            self.say("letting fire go after a push did something")
        return True

    def tap(self):
        """Fire, tapped: the action is done in the frame the button is let go."""
        self.lab.frame(fire=True)
        self.lab.frame(fire=True)
        self.lab.frame()

    def play(self, move, walk=False, look=False):
        """One move, on the cartridge and in the model."""
        g = self.g
        action, x, y = move
        self.moves += 1
        if action == M.PASS:
            x, y = self.cur()
        self.go(x, y, walk)
        if not self.menu(x, y) or not self.choose(action, walk):
            return False
        if look:
            self.same_screen("before the move")     # the marker and the price
        g.play(move)
        if action == M.PASS:            # the end of the turn takes two taps
            board = self.cart_board()
            self.tap()
            if self.cart_board() != board or self.z("MODE") != 0 or not self.z("RIVAL") & 0x40:
                self.say("one tap on the end of the turn did more than arm it")
            self.lab.frames(2)
        self.tap()
        if self.z("RIVAL") & 0x40:
            self.say("the end of the turn is still armed after the move")
        if self.level and g.winner is None and g.player == 2:
            return self.answer(look)
        if action not in (M.EXPLORE, M.PASS) and (self.z("FSQ"), self.z("FL") > 0) != (y * 8 + x, True):
            self.say("the square did not flash after the move")
        self.lab.frame()
        self.passes()
        self.lab.frames(0 if g.winner is None else 4)   # the count at the end takes three frames
        self.same_state("after the move")
        if look:
            self.same_screen("after the move")
        return not self.wrong

    def passes(self):
        """A turn that ended with nothing done takes some frames more: the rules are asked if there was anything to do."""
        for n in range(20):
            if self.z("MODE") != 2:
                self.lab.frame()
                return
            self.lab.frame()
        self.say("the turn never passed on")

    def answer(self, look):
        """Player 1's move has ended their turn. Hold the computer's answer
        to the Python player's."""
        g, lab = self.g, self.lab
        was = self.cur()
        dice = rival.Dice(self.z("RND", 1), self.z("RND"))
        if self.z("MODE") != 2:
            self.say("the move did not end player 1's turn: mode %d" % self.z("MODE"))
            return False
        lab.frame()
        self.passes()
        self.same_state("after player 1's move", mode=6)
        made = []                   # an explore is free, so the computer may make two moves
        while True:
            move = rival.choose(g, self.level, dice)
            g.play(move)
            made.append(move)
            if g.winner is not None or g.player != 2:
                break
        self.rival_moves += len(made)
        for m in made[:-1]:         # the cursor stops on each move player 1 can see
            if g.seen[1][m[2]][m[1]]:
                was = (m[1], m[2])
        n = 2
        dark = True
        while self.z("MODE") == 6 and n < 600:
            lab.frame()
            n += 1
            if n == 30:             # while it thinks there is no menu
                ram = lab.m.e3ram[RAM_DL]
                for k in (3, 4, 5, 6):
                    at = HUD_AT + k * S.HUD_N
                    dark &= not any(ram[at + S.HB_MARK:at + S.HB_MENU + 10])
        if not dark:
            self.say("the menu showed while the computer was thinking")
        self.think.append(n)
        lab.frame()
        self.passes()
        lab.frames(4)
        self.same_state("after the computer's %s" % M.move_text(g, move))
        if (self.z("RND", 1), self.z("RND")) != (dice.hi, dice.lo):
            self.say("the dice are not the Python player's")
        shown = move[0] != M.PASS and g.seen[1][move[2]][move[1]]
        if self.cur() != ((move[1], move[2]) if shown else was):
            self.say("the cursor is on %s after the computer's %s" % (self.cur(), M.move_text(g, move)))
        if g.winner is None and move[0] != M.PASS:
            flash = shown or move[0] in (M.CLAIM, M.ATTACK)
            sq = move[2] * 8 + move[1]
            if flash:
                self.flashes += 1
                if (self.z("FSQ"), self.z("FL") > S.FLASH_RIVAL - 12) != (sq, True):
                    self.say("the square did not flash after the computer's %s" % M.move_text(g, move))
            elif self.z("FL"):
                self.say("a square flashed after the computer's %s, which player 1 cannot see" % M.move_text(g, move))
        if look:
            self.same_screen("after the computer's move")
        return not self.wrong

    def page(self, what, title, msel):
        """The title's room has settled on a page: every byte of its letters is the model's."""
        lab = self.lab
        ram = lab.m.e3ram[RAM_DL]
        for _ in range(300):
            if (self.z("room"), self.z("clearing"), self.z("HDIRT"), self.z("CROW"), self.z("DP")) == (0, 0, 0, 0, 16):
                break
            lab.frame()
        else:
            self.say(f"{what} never settled")
            return False
        want = S.title_text_ram(title)
        used = [k * 32 + i for k in range(6) for i in range(25)] + [192 + n for n in range(S.SLOTS)]
        got = list(ram[HUD_AT:HUD_AT + 256])
        bad = [i for i in used if got[i] != want[i]]
        if (self.z("Q", 3), self.z("MSEL")) != (title.page, msel) or bad:
            self.say(f"{what}: page {self.z('Q', 3)}, MSEL {self.z('MSEL')}, not {title.page} and {msel}; bytes {bad[:4]} differ")
            return False
        return True

    def card(self):
        """The game is over. The counts are the model's; the tune is the
        winner's or the loser's; fire brings the menu; the report card's
        four pages are the model's, byte for byte; the QR code is that of
        report.py's link; and NEW GAME goes to the title."""
        g, lab = self.g, self.lab
        got = list(lab.m.e3ram[RAM_BOARD][64:80])
        want = [g.stats[p][k] for p in (1, 2) for k in M.STATS]
        if got != want:
            self.say("the report card's counts are %s, not %s" % (got, want))
        lab.frames(60)
        tune = [19] if g.winner == 0 else [19, 15, 11, 9] if g.winner == 1 or not self.level else [15, 17, 19]
        if self.notes != tune:
            self.say("the tune at the end was %s, not %s" % (self.notes, tune))
        self.tunes.add(tuple(tune))
        lab.press(fire=True)
        if not self.page("the menu", S.Title(page=4), 0):
            return
        self.tap()
        for n in (0, 1, 2, 3, 0):
            p, half = 1 + n // 2, n % 2
            if not self.page(f"the report card, page {n}, which should say {S.card_lines(g, p, half)}", S.Title(page=2, card=(g, p, half)), n):
                return
            self.cards += 1
            self.tips.add(S.card_lines(g, p, 0)[4].strip())
            lab.press("DRUL"[n % 4])
        lab.frames(3)
        self.tap()
        self.page("the menu, from the card", S.Title(page=4), 0)
        lab.press("D")
        self.page("the menu, down", S.Title(page=4, opt=1), 1)
        self.tap()
        link = R.pack(self.level, self.land, self.fog_off, g.log)
        bad = code_wrong(lab, link)
        if bad:
            self.say("the QR code: " + bad)
        self.links.append(link)
        lab.press(fire=True)
        self.page("the menu, from the code", S.Title(page=4, opt=1), 1)
        lab.press("D")
        lab.press("D")                  # (there is no line under it)
        self.page("the menu, down again", S.Title(page=4, opt=2), 2)
        self.tap()
        lab.frames(3)
        if (self.z("room"), self.z("Q", 3)) != (0, 0):
            self.say("NEW GAME did not go to the title")

    def sweep(self):
        """The menu on every square."""
        for i in range(48):
            x, y = i % 8, i // 8
            self.go(x, y, False)
            self.lab.frame()
            self.menu(x, y)

    def title(self):
        """RESET: back to the title screen."""
        self.lab.press(reset=True)
        self.lab.frames(40)
        if self.z("room") != 0:
            self.say("RESET did not go back to the title")

    def start(self, level, land, fog_off=False):
        """From the title, a game against `level` on a land."""
        self.title()
        self.poke("SET", gen.SET_OF[level] | land << 2 | (0x80 if fog_off else 0))
        self.lab.press(fire=True)
        self.lab.frames(30)
        if self.z("room") != 1:
            self.say("fire on the title did not start a game")
        self.settle()

    def game(self, one, two, seed, walk=False, look=False, sweep_every=0, level=0, fog_off=False):
        """A whole game. level 0: between two of the model's players, as two
        people. Otherwise `one` against the cartridge's own player.
        -> the model, ended."""
        self.land = self.first_land
        self.lands.append(self.land)
        self.fog_off = fog_off
        self.start(level, self.land, fog_off)
        self.new(level)
        self.notes = []
        if fog_off:                 # both sides have seen the whole land
            for p in (1, 2):
                for row in self.g.seen[p]:
                    row[:] = [True] * 8
        self.same_state("at the start")
        rng = random.Random(seed)
        names = {1: one, 2: two}
        g = self.g
        n = 0
        while g.winner is None and not self.wrong:
            if sweep_every and n % sweep_every == 0:
                self.sweep()
            move = balance.choose(g, names[g.player], rng)  # with the computer, always player 1
            self.play(move, walk, look)
            n += 1
        if not self.wrong:
            self.lab.frames(4)
            self.same_state("when the game is over")
            if look:
                self.same_screen("when the game is over")
        return g


def opening():
    """The title, the settings, the first moves and a game with the stick."""
    r = []
    t = Table()
    lab = t.lab

    # ---- the title screen
    ram = lab.m.e3ram[RAM_DL]
    tm = S.Title()

    def title_wrong(what=""):
        """Settle, then what of the title's bytes is not the model's."""
        for _ in range(200):
            if t.z("HDIRT") == 0 and t.z("CROW") == 0 and t.z("DP") == 16:
                break
            lab.frame()
        else:
            return [what + ": never settled"]
        tm.item = t.z("ACT")
        bad = []
        want = S.title_dl(tm.page)
        for k in range(4):
            got = list(ram[k * 128:k * 128 + S.NAME_LINES])
            if got != want[k * 128:k * 128 + S.NAME_LINES]:
                bad.append("blocks' table %d, lines %s" % (k, [y for y in range(S.NAME_LINES) if got[y] != want[k * 128 + y]][:4]))
        got, want = list(ram[0x200:0x200 + S.NAME_LINES]), S.title_colours(tm)
        if got != want:
            bad.append("the blocks' colours, lines %s" % [y for y in range(S.NAME_LINES) if got[y] != want[y]][:4])
        if tm.page == 0:                # the picture, under the name's lines
            want = S.blocks_dl(S.ticker_picture(tm.item))
            at = S.NAME_LINES
            for k in range(4):
                if list(ram[k * 128 + at:k * 128 + at + S.PIC_LINES]) != want[k]:
                    bad.append("the picture's table %d" % k)
            if set(ram[0x200 + at:0x200 + at + S.PIC_LINES]) != {S.colour("g", tm.bw)}:
                bad.append("the picture's colour")
        got, want = list(ram[HUD_AT:HUD_AT + 256]), S.title_text_ram(tm)
        used = [k * 32 + i for k in range(6) for i in range(25)] + [192 + n for n in range(S.SLOTS)]
        bad += ["letters' byte %d ($%02X, not $%02X)" % (i, got[i], want[i]) for i in used if got[i] != want[i]][:3]
        got = (t.z("SET"), t.z("MSEL"), t.z("Q", 3), t.z("RIVAL") >> 7)
        if got != (tm.set, tm.opt, tm.page, int(tm.sound_off)):
            bad.append("SET, the line, the page and the sound are %s, not %s" % (got, (tm.set, tm.opt, tm.page, int(tm.sound_off))))
        return [what + ": " + b for b in bad]

    def held(stick):
        """Fire held, the stick pushed, and all let go."""
        lab.frame(fire=True)
        lab.frame(fire=True)
        for _ in range(3):
            lab.frame(stick, fire=True)
        lab.frame(fire=True)
        lab.frames(3)

    def who(n):
        tm.set = (tm.set & 0xFC) | n

    lab.frames(10)
    bad = title_wrong("at the start")
    r.append((not bad and t.z("room") == 0,
              "the cartridge starts on the title: the name, START in white, SETTINGS dim, and HOME with its picture, "
              "every byte the model's" + (f"; NOT: {bad}" if bad else "")))
    bad = []
    seen = []
    for _ in range(len(S.ANIM)):
        while t.z("BLINK") & (S.T_ANIM - 1):
            lab.frame()
        lab.frame()
        bad += title_wrong("the next picture")
        seen.append(S.ANIM[tm.item][1])
    r.append((not bad and seen == [w for _, w in S.ANIM[1:]] + [S.ANIM[0][1]],
              f"every {S.T_ANIM} frames the next picture and its word: {', '.join(seen)}" + (f"; NOT: {bad[:3]}" if bad else "")))
    bad = []
    lab.press("R")                      # the stick sideways does nothing here
    lab.press("U")
    bad += title_wrong("up on START")
    lab.press("D")
    tm.opt = 1
    bad += title_wrong("down")
    lab.press("D")
    bad += title_wrong("down on SETTINGS")
    lab.press(fire=True)
    tm.page, tm.opt = 1, 0
    bad += title_wrong("fire on SETTINGS")
    r.append((not bad and t.z("room") == 0,
              "down chooses SETTINGS and fire opens the page: a heading, one person in white, NORMAL, FOG ON, SOUND ON "
              "and HIGHLANDS dim" + (f"; NOT: {bad[:3]}" if bad else "")))

    # The rival's level
    bad = []
    seen = []
    lab.press("D")
    tm.opt = 1
    bad += title_wrong("down")
    for stick, n in (("R", 1), ("R", 3), ("R", 0), ("L", 3), ("L", 1)):
        held(stick)
        who(n)
        seen.append(S.LEVELS[n])
        bad += title_wrong("the level")
    lab.press("R")                      # and without fire
    who(3)
    seen.append(S.LEVELS[3])
    bad += title_wrong("the level, fire up")
    r.append((not bad and t.z("room") == 0,
              f"fire held and the stick, or the stick alone, changes the level and round, and does not leave the page: {', '.join(seen)}"
              + (f"; NOT: {bad[:3]}" if bad else "")))

    # Fog and sound
    bad = []
    lab.press("D")
    tm.opt = 2
    bad += title_wrong("down to the fog")
    held("R")
    tm.set |= 0x80
    bad += title_wrong("fog off")
    lab.press("D")
    tm.opt = 3
    bad += title_wrong("down to the sound")
    held("L")
    tm.sound_off = True
    bad += title_wrong("sound off")
    quiet = True
    for stick in "UD":                  # with the sound off a change makes none
        for k in range(6):
            lab.frame(stick if k < 3 else "")
            quiet &= lab.m.tia[0x19] == 0
    bad += title_wrong("up and down again")
    r.append((not bad and quiet, "FOG OFF and SOUND OFF, and with the sound off a change is silent"
              + (f"; NOT: {bad[:3]}" if bad else "")))

    # The land
    bad = []
    seen = []
    lab.press("D")
    tm.opt = 4
    bad += title_wrong("down to the land")
    lab.press("D")                      # there is no line under it
    bad += title_wrong("down at the last line")
    for stick in "RRLLLR":
        held(stick)
        land = (tm.land + (1 if stick == "R" else -1)) % S.NLANDS
        tm.set = (tm.set & 0x83) | land << 2
        seen.append(S.LAND_NAMES[land])
        bad += title_wrong("the land")
    for _ in range(60):                 # held, it goes on
        lab.frame("R", fire=True)
    lab.frames(3)
    far = (t.z("SET") >> 2) & 31
    tm.set = t.z("SET")
    bad += title_wrong("the land, held")
    r.append((not bad and far > 4 and t.z("room") == 0 and tm.set & 0x83 == 0x83,
              f"the land by its name, and round: {', '.join(seen)}; held for a second it reached {S.LAND_NAMES[far]}"
              + (f"; NOT: {bad[:3]}" if bad else "")))
    names = []
    for n in range(S.NLANDS):
        t.poke("SET", n << 2 | 0x83)
        t.poke("HDIRT", 0x10)
        tm.set = n << 2 | 0x83
        if title_wrong("land %d" % n):
            names.append(n)
    r.append((not names, f"all {S.NLANDS} names are drawn as the model spells them" + (f"; NOT lands {names}" if names else "")))

    # The players
    bad = []
    for _ in range(4):
        lab.press("U")
    tm.opt = 0
    bad += title_wrong("up to the first line")
    lab.press("U")                      # there is no line above
    bad += title_wrong("up at the first line")
    held("R")                           # two people: the level's line is gone
    who(2)
    bad += title_wrong("two players")
    lab.press("D")                      # and down goes past it
    tm.opt = 2
    bad += title_wrong("down past the level")
    lab.press("U")
    tm.opt = 0
    bad += title_wrong("up past the level")
    lab.press("L")                      # one player again: the level is the one chosen before
    who(3)
    bad += title_wrong("one player again")
    r.append((not bad, "two people: no level's line, and up and down pass it; one again brings back the level chosen before"
              + (f"; NOT: {bad[:3]}" if bad else "")))
    bad = []
    for kw, attr in (({"bw": True}, "bw"),):
        for page in (1, 0):
            set_switch(lab, kw)
            setattr(tm, attr, True)
            lab.frames(4)
            bad += title_wrong(attr)
            set_switch(lab, None)
            setattr(tm, attr, False)
            lab.frames(4)
            bad += title_wrong("back from " + attr)
            lab.press(select=True)          # SELECT: the other page
            tm.page, tm.opt = 1 - tm.page, 0
            bad += title_wrong("SELECT")
    r.append((not bad and tm.page == 1, "both pages in black and white, and back; SELECT goes from one to the other"
              + (f"; NOT: {bad[:3]}" if bad else "")))
    lab.press(fire=True)                # fire tapped on the settings: the title
    tm.page = 0
    bad = title_wrong("fire on the settings")
    r.append((not bad and t.z("room") == 0, "fire tapped on the settings goes back to the title, with START chosen"
              + (f"; NOT: {bad[:3]}" if bad else "")))

    # ---- no fog, and no sound, in the game
    lab.press(fire=True)
    lab.frames(30)
    t.settle()
    t.level, t.land = 1, tm.land
    t.new()
    for p in (1, 2):
        for row in t.g.seen[p]:
            row[:] = [True] * 8
    t.same_state("with no fog")
    t.same_screen("with no fog")
    seen_all = all(b & 0xC0 == 0xC0 for b in t.cart_board())
    lab.press("U")
    loud = 0
    for stick, fire in (("", 1), ("", 1), ("R", 1), ("R", 1), ("", 1), ("", 0), ("", 0), ("", 1), ("", 1), ("", 0), ("", 0)):
        lab.frame(stick, fire=bool(fire))       # the menu stepped, and then an action done
        loud = max(loud, lab.m.tia[0x19])
    r.append((not t.wrong and seen_all and t.z("room") == 1 and t.z("SND") > 0 and loud == 0,
              f"START with FOG OFF and SOUND OFF: the easy rival on {S.LAND_NAMES[tm.land]}, every square seen by both sides, "
              "the screen the model's, and no sound from the menu" + (f"; NOT: {t.wrong}" if t.wrong else "")))
    t.title()
    t.poke("SET", 0)
    t.poke("RIVAL", 0)
    t.level, t.land = 2, 0
    t.new()
    tm.set, tm.sound_off = 0, False
    lab.frames(2)

    # ---- the opening
    lab.press(fire=True)
    lab.frames(30)
    t.settle()
    g = t.g
    b = gen.board_bytes(g)
    r.append((t.cart_board() == b and t.z("room") == 1,
              "fire starts the game: the model's opening position is in RAM, all 48 squares"))
    t.same_state("at the start")
    t.same_screen("at the start")
    r.append((not t.wrong, "the screen's bytes are the model's: the board's four tables and its colours, and the bars' eight"
              + (f"; NOT: {t.wrong}" if t.wrong else "")))
    hud = lambda k, band: ram[HUD_AT + k * S.HUD_N + band]      # noqa: E731
    r.append((t.z("MMASK") & 0x7F == 1 << M.PASS and t.z("ACT") == 0
              and not any(hud(k, S.HB_MARK) for k in range(2, 8)),
              "on your home the menu shows only the end of the turn, and no marker until it is chosen"))
    held = t.cart_board()
    t.tap()
    lab.frames(3)
    r.append((t.cart_board() == held and t.z("MODE") == 0 and t.z("SND") > 0,
              "fire with the marker on an action the menu does not show does nothing, and sounds a low note"))
    lab.frames(12)
    t.poke("ACT", M.PASS)
    t.tap()
    armed = t.z("RIVAL") & 0x40 and t.z("MODE") == 0 and t.cart_board() == held
    mark = set()
    for _ in range(20):
        lab.frame()
        mark.add(any(hud(k, S.HB_MARK) for k in range(2, 8)))
    lab.press("R")
    lab.frames(4)
    off = not t.z("RIVAL") & 0x40 and t.z("MODE") == 0 and t.cart_board() == held
    lab.press("L")
    t.tap()
    lab.frames(2)
    t.poke("ACT", 0)
    r.append((bool(armed) and mark == {True, False} and off and t.z("RIVAL") & 0x40 and t.z("MODE") == 0,
              "one tap on the end of the turn only makes its marker blink; moving the cursor takes it back, and the next tap is a first tap again"))
    lab.press("R")
    lab.press("L")
    lab.frames(12)
    lab.press("U")
    t.menu(0, 4)
    t.choose(M.CLAIM, True)
    t.same_screen("on the square above")
    gold, n = S.price(g, t.v)
    r.append((not t.wrong and t.z("ACT") == M.CLAIM and (gold, n) == (0, g.claim_cost(1)),
              f"up, then fire held and the stick: the marker is under the claim, which costs {n} food; "
              "the price's dashes and dots are the model's" + (f"; NOT: {t.wrong}" if t.wrong else "")))
    lab.press("D")

    # ---- the switches
    for name, kw, attr in (("TV type at black and white: greys", {"bw": True}, "bw"),
                           ("left difficulty at A: the lines between are lit", {"left_a": True}, "filled")):
        setattr(t.v, attr, True)
        ok = set_switch(lab, kw)
        lab.frames(20)
        t.same_screen(name)
        low = set()
        if attr == "filled":
            for _ in range(4):
                lab.frame()
                low.add(S.HB_LOW - t.z("hudlow"))
        set_switch(lab, None)
        setattr(t.v, attr, False)
        lab.frames(20)
        t.same_screen("the switch back")
        r.append((ok and not t.wrong and (attr != "filled" or low == {0, 1}),
                  name + ", and back" + (", the board a line lower every other frame" if attr == "filled" else "")
                  + (f"; NOT: {t.wrong}" if t.wrong else "")))

    # ---- whole games
    first = t.game("sharp", "shrewd", 1, walk=True, look=True, sweep_every=12)
    r.append((not t.wrong, f"two people, a game by the stick, sharp against shrewd: {t.moves} moves, the board, stores "
              f"and screen the model's after each; {t.menus} menus the model's"
              + (f"; NOT: {t.wrong[:4]}" if t.wrong else "")))
    r.append((first.winner is not None and t.z("TAX") == first.count(1) and t.z("ATK") == first.count(2),
              f"it ended in turn {first.turn}, {first.how}: the numbers are each side's squares, "
              f"{first.count(1)} and {first.count(2)}, in their colours, and the fog is lifted"))
    held = t.cart_board()
    lab.press("R")
    r.append((t.cart_board() == held and t.z("MODE") == 3, "when the game is over the stick does nothing"))
    t.card()
    r.append((not t.wrong and t.cards == 5,
              "the counts kept through the game are the model's; the winner's tune played; fire brought the menu; its first line the report card, "
              "and the stick turned its four pages, each byte the model's: " + " / ".join(
                  " | ".join(x.strip() for x in S.card_lines(first, p, h)) for p in (1, 2) for h in (0, 1))
              + f"; the QR code is that of the game's {len(first.log)} moves in {len(t.links[-1])} letters; NEW GAME went to the title" + (f"; NOT: {t.wrong[:4]}" if t.wrong else "")))

    kept = t.z("SET")
    t.title()
    tm.set, tm.opt, tm.page = kept, 0, 0
    bad = title_wrong("after RESET")
    r.append((not t.wrong and not bad and t.z("room") == 0,
              "RESET goes back to the title with the choices as they were, and it is drawn again"
              + (f"; NOT: {bad[:3]}" if bad else "")))
    lab.finish(r)
    return r, facts(t, first)


def facts(t, g):
    return dict(ends={g.how}, think=t.think, rival=t.rival_moves, flashes=t.flashes, blocks=t.blocks, cards=t.cards, tips=t.tips,
                tunes=t.tunes, looks=t.looks, lands=t.lands, links=t.links, frames=t.lab.n)


NAMES = {1: "plain", 2: "shrewd", 3: "sharp"}


def played(job):
    """One whole game, on a cartridge of its own."""
    one, two, level, seed, look, fog_off, land = job
    t, r = Table(land), []
    if level == 0:
        g = t.game(one, two, seed, sweep_every=6 if "waller" in (one, two) else 20)
    else:
        g = t.game(one, None, seed, look=look, walk=look, sweep_every=20, level=level, fog_off=fog_off)
    if not t.wrong:
        t.card()
    who = "a draw" if g.winner == 0 else "the computer wins" if g.winner == 2 and level else f"player {g.winner} wins" if g.winner else "it stopped"
    r.append((not t.wrong, (f"{one} against {two}: " if not level else f"the model's {one} against the cartridge's {NAMES[level]} rival: ")
              + f"{t.moves} moves, turn {g.turn}, {g.how}, {who}" + (", the screen checked" if look else "") + (", with no fog" if fog_off else "")
              + (f"; NOT: {t.wrong[:4]}" if t.wrong else "")))
    t.lab.finish(r)
    return r[:1] + [x for x in r[1:] if not x[0]], facts(t, g)          # (the checks every cartridge owes: only if they fail)


def main():
    quick = "--quick" in sys.argv
    jobs = [("rusher", "plain", 0, 2, False, False), ("turtle", "turtle", 0, 3, False, False), ("waller", "raider", 0, 5, False, False),
            ("shrewd", None, 2, 11, True, False), ("sharp", None, 3, 12, False, False), ("plain", None, 1, 13, False, False),
            ("rusher", None, 3, 14, False, False), ("turtle", None, 2, 15, False, False), ("careless", None, 3, 17, False, False),
            ("sharp", None, 2, 21, True, True), ("rusher", None, 3, 22, False, True)]
    if quick:
        jobs = [jobs[0], jobs[3], jobs[9]]
    lands, land = [], 0
    for _ in jobs:                          # another land each game
        land = (land * 5 + 7) % len(gen.LANDS)
        lands.append(land)
    os.nice(10)                             # gives way to whatever else the computer is doing
    with multiprocessing.get_context("fork").Pool(max(2, min(6, (os.cpu_count() or 2) - 2))) as pool:
        first = pool.apply_async(opening)
        rest = pool.map_async(played, [(*j, n) for j, n in zip(jobs, lands)], 1)
        done = [first.get(), *rest.get()]
    r = [x for one, _ in done for x in one]
    fs = [f for _, f in done]
    total = lambda k: sum(f[k] for f in fs)                                             # noqa: E731
    every = lambda k: set().union(*(f[k] for f in fs))                                  # noqa: E731
    fine = all(ok for ok, _ in r)
    think = [n for f in fs for n in f["think"]]
    r.append((max(think) < 240, f"the computer took {len(think)} turns and made {total('rival')} moves, free explores among them, "
              f"each the Python player's; a turn took it {min(think)} to {max(think)} frames, "
              f"{sum(think) / len(think) / 60:.1f} seconds on average; the menu was dark each time"))
    r.append((total("flashes") > 0 and fine,
              f"{total('flashes')} of its moves flashed their square for {S.FLASH_RIVAL} frames; those player 1 could not see, "
              "other than a square changing hands, did not"))
    most = max(f["blocks"] for f in fs)
    r.append((most > 0, f"squares of the computer's that player 1 had not seen showed as blocks, up to {most} at once"))
    r.append((fine and total("cards") == 5 * len(fs), f"after every game the menu, the report card's counts, tune and pages were the model's: {total('cards')} "
              f"pages; the tips it gave: {', '.join(sorted(every('tips')))}; {len(every('tunes'))} tunes"))
    links = [x for f in fs for x in f["links"]]
    r.append((fine and len(links) == len(fs), f"and {len(links)} QR codes, of links of {min(map(len, links))} to {max(map(len, links))} letters, were "
              "report.py's and send.py's, every letter, byte and square"))
    r.append((total("looks") > (30 if quick else 50), f"the screen's bytes were compared with the model's {total('looks')} times"))
    r.append(({"home taken", "squares counted"} <= every("ends") or quick, f"the games ended in these ways: {', '.join(sorted(every('ends')))}"))
    r.append((len(set(lands)) == len(lands), f"the games were on these lands: {', '.join(str(n + 1) for n in lands)}"))
    print(f"  {total('frames')} frames in all")
    report(r)


PLAIN = []


def set_switch(lab, kw):
    """The TV type switch to black and white, or the left difficulty to A;
    None: both back."""
    if not PLAIN:
        PLAIN.append(lab.m.set_inputs)
    plain = PLAIN[0]
    lab.m.set_inputs = plain if kw is None else (lambda *a, **k: plain(*a, **dict(k, **kw)))
    return True


if __name__ == "__main__":
    main()
