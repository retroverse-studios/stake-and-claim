"""The cartridge's computer player, in Python, sum for sum.

    python3 tools/rival.py              a trial against the model's own players

src/rooms/rival.inc is the same player in 6507 code, and tests/test_game.py
holds the two together move by move. The model's players (../model/rivals.py)
score with fractions and Python's dice. This one scores in whole numbers up
to 255, ten times the model's, and throws the cartridge's dice.

Levels: 1 plain, 2 shrewd, 3 sharp.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "model"))
import game as G        # noqa: E402

PUSH = {1: 2, 2: 3, 3: 6}       # wanting squares nearer the other home
CHANCE = {1: 63, 2: 1, 3: 1}    # how much of the dice is added to a score
CLAIM_LAND = (70, 70, 60, 50)   # plain, hill, wood, water
GUARD_DIST = 3
GUARD = True                    # False: the sharp rival without its home guard, for trials


class Dice:
    """The cartridge's 16-bit shift register, step for step (RivalDice)."""

    def __init__(self, hi, lo):
        self.hi, self.lo = hi, lo

    def throw(self):
        c = self.hi & 1                         # lda RND+1 / lsr
        a = (self.lo >> 1) | (c << 7)           # lda RND / ror
        c = self.lo & 1
        a ^= self.hi                            # eor RND+1 / sta RND+1
        self.hi = a
        a = (a >> 1) | (c << 7)                 # ror
        a ^= self.lo                            # eor RND / sta RND
        self.lo = a
        a ^= self.hi                            # eor RND+1 / sta RND+1
        self.hi = a
        return a


def facts(g, p, level):
    """What the rival works out once a turn."""
    e = 3 - p
    ex, ey = g.homes[e]
    food, gold = g.income(p)
    saving = (level == 3 and g.touches(p, ex, ey) and g.seen[p][ey][ex] and not g.shielded(ex, ey)
              and g.gold[p] < g.attack_cost(p, ex, ey))
    hx, hy = g.homes[p]
    # The sharp rival guards its home: once it sees a square of the other
    # realm's within three steps of it, a fort beside the home comes first.
    guard = level == 3 and GUARD and not g.shielded(hx, hy) and any(
        g.seen[p][y][x] and g.owner[y][x] == e
        for y in range(G.H) for x in range(G.W) if 0 < abs(x - hx) + abs(y - hy) <= GUARD_DIST)
    return dict(etax=g.size_tax(e), diff=max(-9, min(9, gold - food)), saving=saving, guard=guard)


def score(g, p, move, level, f):
    action, x, y = move
    e = 3 - p
    hx, hy = g.homes[p]
    ex, ey = g.homes[e]
    near = 12 - (abs(x - ex) + abs(y - ey))
    by_home = abs(x - hx) + abs(y - hy) == 1
    land = g.land[y][x]
    border = any(g.seen[p][ny][nx] and g.owner[ny][nx] == e for nx, ny in G.beside(x, y))
    sharp = level == 3
    r = g.rules

    if action == G.EXPLORE:
        # Free, once a turn, so it comes before all but taking the home.
        return 200 + 6 * sum(1 for nx, ny in G.around(x, y) if not g.seen[p][ny][nx])
    if action == G.CLAIM:
        return CLAIM_LAND[land] + PUSH[level] * near + 10 * border + 20 * (sharp and by_home)
    if action in (G.BUILD_FARM, G.BUILD_MINE):
        if f["saving"]:
            return 5
        best = G.PLAIN if action == G.BUILD_FARM else G.HILL
        s = (90 if land == best else 60) - 20 * border
        d = f["diff"] if action == G.BUILD_FARM else -f["diff"]
        return max(0, s + 10 * d)
    if action == G.BUILD_FORT:
        if sharp and by_home and f["guard"]:
            return 200
        if f["saving"]:
            return 5
        if not border:
            return 25 if sharp and by_home else 5
        if not sharp:
            return 40
        s = 70 if by_home else 40
        cost = (r["attack_base"] + f["etax"] + (r["attack_wood"] if land == G.WOOD else 0)
                + r["attack_support"] * sum(1 for nx, ny in G.beside(x, y) if g.owner[ny][nx] == p))
        return s + 30 * (g.gold[e] >= cost)
    if action == G.ATTACK:
        if (x, y) == (ex, ey):
            return 255
        s = 70 + PUSH[level] * near + 30 * (g.building[y][x] in (G.FARM, G.MINE))
        if sharp:
            s += 60 * by_home - 60 * f["saving"]
        return s
    return 0


def choose(g, level, dice):
    """The move the rival makes now. Throws the dice once for every move open to it."""
    p = g.player
    f = facts(g, p, level)
    best, best_score = (G.PASS, 0, 0), 0
    for y in range(G.H):
        for x in range(G.W):
            for move in g.moves_at(p, x, y):
                s = min(255, score(g, p, move, level, f) + (dice.throw() & CHANCE[level]))
                if s > best_score:
                    best, best_score = move, s
    return best


def trial(games=60):
    """This player against the model's, both seats, on many lands."""
    import random
    import rivals
    names = {1: "plain", 2: "shrewd", 3: "sharp"}
    print("the cartridge's player against the model's, %d games each, half in each seat" % games)
    for level in (1, 2, 3):
        for other in ("plain", "shrewd", "sharp"):
            won = drawn = 0
            for n in range(games):
                g = G.Game(seed=n + 1, actions=1)
                rng = random.Random(n)
                dice = Dice(n & 255 or 1, (n * 37 + 11) & 255)
                seat = 1 + n % 2
                while g.winner is None:
                    if g.player == seat:
                        g.play(choose(g, level, dice))
                    else:
                        g.play(rivals.choose(g, other, rng))
                won += g.winner == seat
                drawn += g.winner == 0
            print("  the cartridge's %-6s beats the model's %-6s %3d%%  (%d drawn)"
                  % (names[level], other, round(100 * won / games), drawn))


if __name__ == "__main__":
    trial()
