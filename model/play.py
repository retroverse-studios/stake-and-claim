"""Stake & Claim: play it at the keyboard.

    python3 play.py                    you against the shrewd rival
    python3 play.py --rival sharp      plain, shrewd or sharp
    python3 play.py --actions 2        1, 2 or 4 actions a turn
    python3 play.py --two              two people, one keyboard
    python3 play.py --seed 7           the land numbered 7 (default: a new one)

Arrow keys move the cursor. Space or Enter is the fire button: it opens a
list of what can be done on the square. Q leaves.
"""

import argparse
import curses
import random

from game import (Game, W, H, PASS, ACTION_NAMES, LAND_NAMES, BUILDING_NAMES,
                  cell_text, move_text, square_name)
from rivals import RIVALS, choose

TOP, LEFT = 3, 4          # where the board starts on the screen
CELL = 5                  # characters a square takes across
FIRE = (ord(" "), 10, 13, curses.KEY_ENTER)


class Screen:
    def __init__(self, stdscr, game, args):
        self.scr = stdscr
        self.game = game
        self.args = args
        self.cx, self.cy = game.homes[1]
        self.news = ["You are [ ] in the bottom left. The rival is : : ."]
        self.marks = set()       # squares the rival just changed

    def viewer(self):
        return self.game.player if self.args.two else 1

    def put(self, y, x, text, attr=0):
        try:
            self.scr.addstr(y, x, text, attr)
        except curses.error:
            pass                 # the window is too small; draw what fits

    def draw(self, menu=None, chosen=0):
        g = self.game
        v = self.viewer()
        self.scr.erase()
        who = "Player %d" % g.player if self.args.two else (
            "Your turn" if g.player == 1 else "The rival's turn")
        self.put(0, 1, "STAKE & CLAIM    turn %d of %d    %s, %d action%s left" % (
            g.turn, g.turn_limit, who, g.actions_left,
            "" if g.actions_left == 1 else "s"))
        self.put(2, LEFT, "".join("  %s  " % c for c in "ABCDEFGH"))
        for y in range(H):
            self.put(TOP + y * 2, 1, str(y + 1))
            for x in range(W):
                attr = 0
                if (x, y) in self.marks:
                    attr = curses.A_BOLD | curses.A_UNDERLINE
                if (x, y) == (self.cx, self.cy):
                    attr = curses.A_REVERSE
                self.put(TOP + y * 2, LEFT + x * CELL, cell_text(g, x, y, v), attr)
        row = TOP + H * 2
        for p in (1, 2):
            if self.args.two:
                name = "[ ] player 1" if p == 1 else ": : player 2"
            else:
                name = "[ ] you     " if p == 1 else ": : rival   "
            f, gold = g.income(p)
            self.put(row, 1, "%s squares %2d   food %2d (+%d)   gold %2d (+%d)" % (
                name, g.count(p), g.food[p], f, g.gold[p], gold))
            row += 1
        row += 1
        self.put(row, 1, self.describe(v))
        row += 2
        for line in self.news[-4:]:
            self.put(row, 1, line)
            row += 1
        row += 1
        if menu:
            for i, (label, _) in enumerate(menu):
                self.put(row + i, 3, label, curses.A_REVERSE if i == chosen else 0)
        else:
            self.put(row, 1, "Arrows move.  Space: act on this square.  Q: leave.")
            self.put(row + 1, 1, "Land:  . plain   ^ hill   * wood   ~ water   "
                                 "···· not yet seen")
            self.put(row + 2, 1, "Built: H home   F farm   M mine   X fort")
        self.scr.refresh()

    def describe(self, v):
        g, x, y = self.game, self.cx, self.cy
        name = square_name(x, y)
        if not g.seen[v][y][x]:
            return "%s: not yet seen." % name
        text = "%s: %s" % (name, LAND_NAMES[g.land[y][x]])
        owner = g.owner[y][x]
        if owner:
            if self.args.two:
                text += ", player %d's" % owner
            else:
                text += ", yours" if owner == 1 else ", the rival's"
        if g.is_home(x, y):
            text += ", the home square"
        elif g.building[y][x]:
            text += ", with a " + BUILDING_NAMES[g.building[y][x]]
        if owner and owner != g.player:
            text += ". To take it: %d gold" % g.attack_cost(g.player, x, y)
        return text + "."

    def menu_for(self):
        g = self.game
        items = []
        for move in g.moves_at(g.player, self.cx, self.cy):
            food, gold = g.cost(g.player, move)
            price = ("%d food" % food if food else
                     "%d gold" % gold if gold else "free")
            items.append(("%-14s %s" % (ACTION_NAMES[move[0]], price), move))
        if not items:
            self.news.append("Nothing can be done on %s now."
                             % square_name(self.cx, self.cy))
        items.append(("End turn", (PASS, 0, 0)))
        items.append(("Back", None))
        return items

    def human_turn(self):
        """One action by the person at the keyboard. False means leave."""
        g = self.game
        menu, chosen = None, 0
        while True:
            self.draw(menu, chosen)
            key = self.scr.getch()
            if key in (ord("q"), ord("Q")):
                return False
            if menu is None:
                if key == curses.KEY_LEFT:
                    self.cx = max(0, self.cx - 1)
                elif key == curses.KEY_RIGHT:
                    self.cx = min(W - 1, self.cx + 1)
                elif key == curses.KEY_UP:
                    self.cy = max(0, self.cy - 1)
                elif key == curses.KEY_DOWN:
                    self.cy = min(H - 1, self.cy + 1)
                elif key in FIRE:
                    self.marks.clear()
                    menu, chosen = self.menu_for(), 0
            else:
                if key == curses.KEY_UP:
                    chosen = (chosen - 1) % len(menu)
                elif key == curses.KEY_DOWN:
                    chosen = (chosen + 1) % len(menu)
                elif key in FIRE:
                    move = menu[chosen][1]
                    if move is None:
                        menu = None
                        continue
                    who = "Player %d" % g.player if self.args.two else "You"
                    self.news.append("%s %s." % (who, move_text(g, move)))
                    g.play(move)
                    return True
                else:
                    menu = None

    def rival_turn(self, rng):
        g = self.game
        self.marks.clear()
        while g.winner is None and g.player == 2:
            move = choose(g, self.args.rival, rng)
            action, x, y = move
            text = move_text(g, move)
            g.play(move)
            if action == PASS:
                continue
            if g.seen[1][y][x]:
                self.news.append("The rival %s." % text)
                self.marks.add((x, y))
            else:
                self.news.append("The rival did something out of sight.")

    def run(self):
        g = self.game
        rng = random.Random()
        while g.winner is None:
            if g.player == 1 or self.args.two:
                if not self.human_turn():
                    return
            else:
                self.rival_turn(rng)
        if self.args.two:
            result = "A draw" if g.winner == 0 else "Player %d wins" % g.winner
        else:
            result = {0: "A draw", 1: "You win", 2: "The rival wins"}[g.winner]
        self.news.append("%s: %s. Squares %d to %d. Press Q." % (
            result, g.how, g.count(1), g.count(2)))
        self.args.two = True          # nothing to hide once the game is over
        g.seen[1] = g.seen[2] = [[True] * W for _ in range(H)]
        while True:
            self.draw()
            if self.scr.getch() in (ord("q"), ord("Q")):
                return


def main(stdscr, args):
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    stdscr.keypad(True)
    game = Game(seed=args.seed, actions=args.actions, shared_sight=args.two)
    Screen(stdscr, game, args).run()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Play Stake & Claim.")
    ap.add_argument("--rival", default="shrewd", choices=RIVALS)
    ap.add_argument("--actions", type=int, default=1, choices=(1, 2, 4))
    ap.add_argument("--two", action="store_true", help="two people, one keyboard")
    ap.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()
    if args.seed is None:
        args.seed = random.randrange(1, 10000)
    curses.wrapper(main, args)
    print("That was land number %d." % args.seed)
