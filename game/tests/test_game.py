"""Hold the cartridge to the model, move by move.

    python3 tests/test_game.py        (from game/, after make)

The model's players (../model/rivals.py) choose every move for both sides.
Each move is made twice: in the model, and on the cartridge with the stick
and the button, in the kit's cycle-exact 6507. After every move the
cartridge's board, stores, turn and player must be the model's. Before
every move the cartridge's menu must offer what the model allows on that
square, and nothing else. The first game also checks the picture and the
text, and every so often opens the menu on all 48 squares.

Then games against the cartridge's own player, at each of its three levels.
Player 1's moves come from the model's players. Player 2's are the
cartridge's, and each must be the move tools/rival.py makes with the same
dice.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOP = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(TOP, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G as FONT     # noqa: E402
import gen                          # noqa: E402
import rival                        # noqa: E402
import board as B                   # noqa: E402  (the look test's, through gen)
import game as M                    # noqa: E402  (the model)
import rivals                       # noqa: E402
import balance                      # noqa: E402  (the model's one-idea players)

RAM_BOARD = 1
HOW = {"home taken": 1, "squares counted": 2, "stores counted": 3}


class Table:
    """A cartridge and a model, playing the same game."""

    def __init__(self):
        self.lab = Lab(os.path.join(ROOT, "build", "stakeclaim.bin"),
                       os.path.join(ROOT, "build", "stakeclaim.sym"))
        self.wrong = []         # what differed, in words
        self.moves = 0
        self.menus = 0
        self.level = 2          # the cartridge starts with the shrewd rival,
        self.land = 0           # on its first land
        self.lands = []         # the lands RESET chose
        self.think = []         # frames the computer took over each move
        self.notes = 0          # times the bottom line had the computer's move to tell
        self.said = set()       # and what it said, when the words were read
        self.shields = 0        # menus opened on a square a fort kept safe from the player
        self.rival_moves = 0    # moves the computer made, its free explores among them
        self.new()

    def new(self, level=None):
        if level is not None:
            self.level = level
        self.g = gen.new_game(self.level, self.land)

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

    def mask(self, x, y):
        """What the model's menu offers on a square, as the cartridge's bits."""
        m = 0xC0
        for action, _, _ in self.g.moves_at(self.g.player, x, y):
            m |= 1 << action
        return m

    # ---- the stick
    def go(self, x, y, walk):
        """The cursor to a square: by the stick, or (faster) straight into memory."""
        if not walk:
            self.poke("CX", x)
            self.poke("CY", y)
            return
        while self.cur() != (x, y):
            cx, cy = self.cur()
            self.lab.press("R" if cx < x else "L" if cx > x else "D" if cy < y else "U")

    def open(self, x, y):
        """Fire on a square. The menu must be the model's."""
        self.lab.press(fire=True)
        self.menus += 1
        want = self.mask(x, y)
        g = self.g
        if (g.owner[y][x] == 3 - g.player and g.seen[g.player][y][x] and g.shielded(x, y)
                and g.touches(g.player, x, y) and (x, y) not in g.fresh[3 - g.player]
                and g.gold[g.player] >= g.attack_cost(g.player, x, y)):
            self.shields += 1       # only the fort stops the attack here
        if self.z("MODE") != 1 or self.z("MMASK") != want:
            self.say("the menu on %s is $%02X in mode %d, not $%02X"
                     % (M.square_name(x, y), self.z("MMASK"), self.z("MODE"), want))
            return False
        return True

    def choose(self, action):
        for _ in range(8):
            if self.z("MSEL") == action:
                return True
            self.lab.press("D")
        self.say("the menu never reached choice %d" % action)
        return False

    def play(self, move, walk=False, look=False):
        """One move, on the cartridge and in the model."""
        g = self.g
        action, x, y = move
        self.moves += 1
        if action == M.PASS:
            x, y = self.cur()
        self.go(x, y, walk)
        if not self.open(x, y) or not self.choose(action):
            return False
        if look:
            self.lab.frames(6)
            want = gen.menu_text(g, move if action != M.PASS else 6)
            got = self.lab.text(72, FONT)
            if got != want:
                self.say("the menu's line is %r, not %r" % (got, want))
        g.play(move)
        if self.level and g.winner is None and g.player == 2:
            return self.answer(look)
        self.lab.press(fire=True)
        self.lab.frames(2)
        self.same_state("after the move")
        if look:
            self.lab.frames(50)
            self.same_picture("after the move")
        return not self.wrong

    def answer(self, look):
        """Player 1's move is chosen in the menu. Press fire, and hold the
        computer's answer to the Python player's."""
        g, lab = self.g, self.lab
        was = self.cur()
        lab.frame(fire=True)
        dice = rival.Dice(self.z("RND", 1), self.z("RND"))
        if self.z("MODE") != 2:
            self.say("the move did not end player 1's turn: mode %d" % self.z("MODE"))
            return False
        lab.frames(2)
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
        while self.z("MODE") == 6 and n < 400:
            lab.frame()
            n += 1
        self.think.append(n)
        lab.frames(5)
        self.same_state("after the computer's %s" % M.move_text(g, move))
        if (self.z("RND", 1), self.z("RND")) != (dice.hi, dice.lo):
            self.say("the dice are not the Python player's")
        shown = move[0] != M.PASS and g.seen[1][move[2]][move[1]]
        if self.cur() != ((move[1], move[2]) if shown else was):
            self.say("the cursor is on %s after the computer's %s" % (self.cur(), M.move_text(g, move)))
        if g.winner is None:
            self.notes += 1
            if lab.m.e3ram[RAM_BOARD][55] != gen.note_byte(move, shown):
                self.say("the note of the computer's %s is $%02X, not $%02X"
                         % (M.move_text(g, move), lab.m.e3ram[RAM_BOARD][55], gen.note_byte(move, shown)))
            if look or self.notes % 5 == 0:     # the words: always in the game that looks, and now and then in the rest
                lab.frames(12)
                if lab.text(72, FONT) != gen.note_text(move, shown):
                    self.say("the bottom line is %r after the computer's move, not %r"
                             % (lab.text(72, FONT), gen.note_text(move, shown)))
                self.said.add(gen.note_text(move, shown).strip())
        if look:
            lab.frames(50)
            self.same_picture("after the computer's move", note=(move, shown))
        return not self.wrong

    def same_picture(self, what, notice=None, note=None):
        g = self.g
        b = gen.board_bytes(g)
        cx, cy = self.cur()
        c = cy * 8 + cx
        over = g.winner is not None
        want = B.render(b, not over, skip={c}) | gen.bar_dots(g)
        x0, y0 = cx * 12, cy * 10
        got = {p for p in self.lab.picture() if p[1] < 64
               and not (x0 <= p[0] < x0 + 12 and y0 <= p[1] < y0 + 10)}
        if got != want:
            self.say("%s: %d dots of the board differ" % (what, len(got ^ want)))
        if over:
            return
        top, bottom = self.lab.text(64, FONT), self.lab.text(72, FONT)
        if top != gen.status_text(g):
            self.say("%s: the top line is %r, not %r" % (what, top, gen.status_text(g)))
        want = gen.square_text(b[c], c) if notice is None else gen.setting_text(notice)
        if note is not None and g.winner is None:
            want = gen.note_text(*note)
        if bottom != want:
            self.say("%s: the bottom line is %r, not %r" % (what, bottom, want))

    def sweep(self):
        """Open the menu on every square, and go back."""
        for i in range(48):
            x, y = i % 8, i // 8
            self.go(x, y, False)
            self.open(x, y)
            self.lab.press("L")
            if self.z("MODE") != 0:
                self.say("left did not leave the menu on square %d" % i)

    def title(self):
        """RESET: back to the title screen."""
        self.lab.press(reset=True)
        self.lab.frames(40)
        if self.z("room") != 0:
            self.say("RESET did not go back to the title")

    def start(self, level, land):
        """From the title, a game against `level` on a land. The stick has
        its own check; here the choice goes straight into memory."""
        self.title()
        self.poke("SET", gen.SET_OF[level] | land << 2)
        self.lab.press(fire=True)
        self.lab.frames(90)
        if self.z("room") != 1:
            self.say("fire on the title did not start a game")

    def game(self, one, two, seed, walk=False, look=False, sweep_every=0, level=0):
        """A whole game. level 0: between two of the model's players, as two
        people. Otherwise `one` against the cartridge's own player.
        -> the model, ended."""
        self.land = (self.land * 5 + 7) % len(gen.LANDS)       # another land each game
        self.lands.append(self.land)
        self.start(level, self.land)
        self.new(level)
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
        if look and not self.wrong:
            self.lab.frames(60)
            self.same_picture("when the game is over")
        return g


def main():
    r = []
    t = Table()
    lab = t.lab

    # ---- the title screen
    lab.frames(60)
    r.append(({p for p in lab.picture() if p[1] < 50} == gen.title_dots() and t.z("room") == 0,
              "the cartridge starts on the title screen, and its picture is the model's, dot for dot"))
    rows = (56, 64, 72)
    lines = [lab.text(row, FONT) for row in rows]
    r.append((lines == gen.title_text(0, 0), f"under it: {[l.strip() for l in lines]}"))
    seen = []
    for n in (1, 2, 3, 0):
        lab.press(select=True)
        lab.frames(8)
        seen.append(lab.text(56, FONT)[12:].strip())
        if lab.text(56, FONT) != gen.title_text(0, n)[0]:
            seen.append("WRONG")
    r.append(("WRONG" not in seen, f"SELECT steps player 2 on: {', '.join(seen)}"))
    seen = []
    for push, line, want in (("L", 0, 3), ("R", 0, 0), ("D", 1, 0), ("R", 1, 4), ("L", 1, 0), ("L", 1, 31 << 2),
                             ("R", 1, 0), ("U", 0, 0)):
        lab.press(push)
        lab.frames(10)
        got = [lab.text(row, FONT) for row in rows]
        seen.append(got[line][12:].strip())
        if got != gen.title_text(line, want) or t.z("SET") != want:
            seen.append("WRONG")
    r.append(("WRONG" not in seen, f"the stick chooses a line and changes it, round from the last land to the first: {', '.join(seen)}"))

    # ---- the opening
    lab.press(fire=True)
    lab.frames(90)
    g = t.g
    b = gen.board_bytes(g)
    r.append((t.cart_board() == b and t.z("room") == 1,
              "fire starts the game: the model's opening position is in RAM, all 48 squares"))
    t.same_picture("at the start", notice=0)
    r.append((not t.wrong, f"the board is the model's, dot for dot; the top line is {lab.text(64, FONT)!r}"
              + (f"; NOT: {t.wrong}" if t.wrong else "")))
    r.append((lab.text(72, FONT) == gen.setting_text(0),
              f"the bottom line says who player 2 is: {lab.text(72, FONT)!r}"))
    lab.press("R")
    lab.press("L")
    lab.frames(6)
    r.append((lab.text(72, FONT) == gen.square_text(b[B.HOME1], B.HOME1),
              f"a touch of the stick, and it names the cursor's square: {lab.text(72, FONT)!r}"))
    seen = []
    for n in (1, 2, 3):
        t.start(gen.SETTINGS[n][0], 0)
        seen.append(lab.text(72, FONT)[:12].strip())
        if (lab.text(72, FONT) != gen.setting_text(n)
                or t.cart_board() != gen.board_bytes(gen.new_game(gen.SETTINGS[n][0]))):
            seen.append("WRONG")
    r.append(("WRONG" not in seen and not t.wrong, f"each choice of player 2 starts its own game: {', '.join(seen)}"))
    bad = []
    for land in range(len(gen.LANDS)):
        t.start(0, land)                    # two people
        if (t.cart_board() != gen.board_bytes(gen.new_game(0, land))
                or lab.text(72, FONT) != gen.setting_text(2, land)):
            bad.append(land)
    r.append((not bad, f"all {len(gen.LANDS)} lands are laid out as the model draws them"
              + (f"; NOT: {bad}" if bad else "")))
    t.start(2, 0)                           # and back to the shrewd rival on the first land
    lab.press("R")
    lab.press("L")
    lab.frames(6)

    # ---- the menu
    lab.press(fire=True)
    lab.frames(6)
    r.append((t.z("MODE") == 1 and t.z("MMASK") == 0xC0 and lab.text(72, FONT) == gen.menu_text(g, 6),
              f"fire on your home opens a menu with nothing to do but {lab.text(72, FONT)!r}"))
    lab.press("D")
    lab.frames(6)
    r.append((lab.text(72, FONT) == gen.menu_text(g, 7), f"down: {lab.text(72, FONT)!r}"))
    lab.press(fire=True)
    lab.frames(6)
    r.append((t.z("MODE") == 0 and t.cart_board() == b and t.z("PLAYER") == 1
              and lab.text(72, FONT) == gen.square_text(b[B.HOME1], B.HOME1),
              "BACK puts the cursor back and uses nothing up"))
    lab.press("U")
    lab.press(fire=True)
    lab.frames(6)
    want = gen.menu_text(g, (M.CLAIM, 0, 4))
    r.append((lab.text(72, FONT) == want, f"fire on the square above: {lab.text(72, FONT)!r}"))
    lab.press("R")
    r.append((t.z("MODE") == 0, "the stick pushed sideways leaves the menu"))

    # ---- whole games
    quick = "--rival" in sys.argv         # only the games against the computer
    first = t.game("sharp", "shrewd", 1, walk=True, look=True, sweep_every=12)
    r.append((not t.wrong, f"a game by the stick, sharp against shrewd: {t.moves} moves, the board, stores, "
              f"picture and text the model's after each; {t.menus} menus the model's"
              + (f"; NOT: {t.wrong[:4]}" if t.wrong else "")))
    top, bottom = lab.text(64, FONT), lab.text(72, FONT)
    r.append((first.winner is not None and top[:2] == ("P%d" % first.winner if first.winner else "A ")
              and bottom[:12] == "P1 %02d  P2 %02d" % (first.count(1), first.count(2)),
              f"it ended in turn {first.turn}, {first.how}: {top.strip()!r} / {bottom.strip()!r}"))
    held = t.cart_board()
    lab.press(fire=True)
    lab.press("R")
    r.append((t.cart_board() == held and t.z("MODE") == 3, "when the game is over the stick and button do nothing"))

    ends = {first.how}
    pairs = [("rusher", "plain", 2), ("turtle", "turtle", 3), ("plain", "sharp", 4), ("careless", "turtle", 6),
             ("waller", "raider", 5), ("raider", "waller", 7)]
    if quick:
        pairs = []
    for one, two, seed in pairs:
        if t.wrong:
            break
        before = t.moves
        g = t.game(one, two, seed, sweep_every=6 if "waller" in (one, two) else 20)
        ends.add(g.how)
        who = "a draw" if g.winner == 0 else "player %d wins" % g.winner
        r.append((not t.wrong, f"{one} against {two}: {t.moves - before} moves, turn {g.turn}, {g.how}, {who}"
                  + (f"; NOT: {t.wrong[:4]}" if t.wrong else "")))
    r.append((not t.wrong, f"in all: {t.moves} moves and {t.menus} menus, every one the model's"))
    if not quick and not t.wrong:
        # ---- a fort keeps the squares beside it safe: a position laid out by hand
        kept = t.land
        t.start(0, 0)
        t.new(0)
        g = t.g
        for x, y, p in ((3, 3, 1), (4, 3, 1), (3, 2, 2), (4, 2, 2)):    # player 1 under D3 and E3
            g.land[y][x] = M.PLAIN
            g.owner[y][x] = p
        for row in g.seen[1]:
            row[:] = [True] * 8
        g.building[2][4] = M.FORT
        g.gold[1] = 60
        ram = lab.m.e3ram[RAM_BOARD]
        ram[:48] = gen.board_bytes(g)
        ram[53], ram[54] = g.count(1), g.count(2)
        t.poke("GOLD", 60)
        steps = []
        t.go(3, 2, False)
        ok = t.open(3, 2)
        steps.append(ok and not t.z("MMASK") & 1 << M.ATTACK and g.shielded(3, 2))
        lab.press("L")
        steps.append(t.play((M.ATTACK, 4, 2)) is not False and g.owner[2][4] == 1)   # the fort itself falls
        t.play((M.PASS, 0, 0))
        t.go(3, 2, False)
        ok = t.open(3, 2)
        steps.append(ok and bool(t.z("MMASK") & 1 << M.ATTACK))
        lab.press("L")
        t.land = kept              # the games that follow go on to new lands
        r.append((all(steps) and not t.wrong,
                  "a fort keeps the square beside it safe: with 60 gold ATTACK is not offered on it, the fort "
                  "can be taken, and then the square can" + (f"; NOT: {steps} {t.wrong[:3]}" if not all(steps) or t.wrong else "")))

    # ---- against the cartridge's own player
    names = {1: "plain", 2: "shrewd", 3: "sharp"}
    trials = [("shrewd", 2, 11, True), ("sharp", 3, 12, False), ("plain", 1, 13, False), ("rusher", 3, 14, False),
              ("turtle", 2, 15, False), ("sharp", 1, 16, False), ("careless", 3, 17, False), ("shrewd", 3, 18, False)]
    for one, level, seed, look in trials:
        if t.wrong:
            break
        before = t.moves
        g = t.game(one, None, seed, look=look, walk=look, sweep_every=20, level=level)
        ends.add(g.how)
        who = "a draw" if g.winner == 0 else "the computer wins" if g.winner == 2 else "player 1 wins"
        r.append((not t.wrong, f"the model's {one} against the cartridge's {names[level]} rival: {t.moves - before} moves "
                  f"each, turn {g.turn}, {g.how}, {who}" + (", picture and text checked" if look else "")
                  + (f"; NOT: {t.wrong[:4]}" if t.wrong else "")))
    if t.think:
        r.append((max(t.think) < 120, f"the computer took {len(t.think)} turns and made {t.rival_moves} moves, free explores among them, "
                  f"each the Python player's; a turn took it {min(t.think)} to {max(t.think)} frames, "
                  f"{sum(t.think) / len(t.think) / 60:.1f} seconds on average"))

    if t.notes:
        r.append((not t.wrong and len(t.said) >= 6,
                  f"after each of its moves the cartridge kept what the computer did, {t.notes} times; the bottom "
                  f"line said it in the model's words each time it was read: {len(t.said)} different lines, "
                  f"among them {sorted(t.said)[:4]}"))
    r.append(({"home taken", "squares counted"} <= ends, f"the games ended in these ways: {', '.join(sorted(ends))}"))
    kept = t.z("SET") & 0x7F
    t.title()
    lines = [lab.text(row, FONT) for row in (56, 64, 72)]
    r.append((not t.wrong and lines == gen.title_text(0, kept),
              f"RESET goes back to the title with the choices as they were: {[l.strip() for l in lines[:2]]}"))
    r.append((len(set(t.lands)) > 6, f"the games were on these lands: {', '.join(str(n + 1) for n in t.lands)}"))

    lab.finish(r)
    report(r)


if __name__ == "__main__":
    main()
