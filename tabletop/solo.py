#!/usr/bin/env python3
"""The solo rival of the tabletop set: a rival one person can run with a die.

    python3 tabletop/solo.py            plays it against the model's players and prints how it does

The rule a person follows is RULE below, in words, and choose() is the same
rule for the computer, so the sheet in the set can be tried over many games
before anyone prints it. The die rival is blue, player 2, as on the sheet.
Both sides see the whole land, as on a table.
"""
import os
import random
import sys

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ("game/tools", "model"):
    sys.path.insert(0, os.path.join(TOP, d))
import game as M        # noqa: E402
import rivals           # noqa: E402
import gen              # noqa: E402

RULE = [
    "If blue can pay to take your home, it does, and wins.",
    "Otherwise roll a die for blue.",
    "1, 2 or 3: CLAIM. Blue claims the empty square it can reach that is nearest your home.",
    "4 or 5: BUILD. Blue builds on its bare square nearest its own home: a mine on hill, a farm on anything else. "
    "But if one of your squares is within two steps of blue's home and blue has no fort beside its home, "
    "it builds a fort on a bare square beside its home instead, if it has one.",
    "6: ATTACK. Blue takes the cheapest square of yours that it can pay for.",
    "If blue cannot do what the die says, it tries the other two, in this order: attack, claim, build. If it can do none, it passes.",
    "Ties: count steps across and up, not diagonally. If two squares are still level, blue takes the one nearer "
    "the top of the board, then the one further left.",
]


def steps(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def choose(g, roll):
    """Blue's move for this roll."""
    p, e = 2, 1
    mine, yours = g.homes[p], g.homes[e]
    moves = g.moves(p)[:-1]
    by = {}
    for m in moves:
        by.setdefault(m[0], []).append(m)
    for m in by.get(M.ATTACK, []):
        if (m[1], m[2]) == yours:
            return m

    def claim():
        c = by.get(M.CLAIM)
        return min(c, key=lambda m: (steps((m[1], m[2]), yours), m[2], m[1])) if c else None

    def build():
        bare = sorted({(m[1], m[2]) for a in M.BUILDS for m in by.get(a, [])},
                      key=lambda s: (steps(s, mine), s[1], s[0]))
        if not bare:
            return None
        near = any(g.owner[y][x] == e and steps((x, y), mine) <= 2 for y in range(M.H) for x in range(M.W))
        fort = any(g.owner[y][x] == p and g.building[y][x] == M.FORT for x, y in M.beside(*mine))
        if near and not fort:
            for s in bare:
                if steps(s, mine) == 1 and (M.BUILD_FORT, s[0], s[1]) in moves:
                    return (M.BUILD_FORT, s[0], s[1])
        for s in bare:
            want = M.BUILD_MINE if g.land[s[1]][s[0]] == M.HILL else M.BUILD_FARM
            if (want, s[0], s[1]) in moves:
                return (want, s[0], s[1])
        return None

    def attack():
        a = by.get(M.ATTACK)
        return min(a, key=lambda m: (g.attack_cost(p, m[1], m[2]), m[2], m[1])) if a else None
    order = {1: (claim, attack, build), 2: (claim, attack, build), 3: (claim, attack, build),
             4: (build, attack, claim), 5: (build, attack, claim), 6: (attack, claim, build)}[roll]
    for act in order:
        m = act()
        if m:
            return m
    return (M.PASS, 0, 0)


LEVELS = [("easy", 0), ("normal", 1), ("hard", 2)]      # food and gold more for blue each turn, on top of its income


def play(first, land, seed, more=0):
    g = M.Game(seed=gen.LANDS[land])
    g.seen = {q: [[True] * M.W for _ in range(M.H)] for q in (1, 2)}
    rng = random.Random(seed)
    top = g.rules["store_max"]
    while g.winner is None:
        if g.player == 1:
            g.play(rivals.choose(g, first, rng))
        else:
            g.food[2], g.gold[2] = min(top, g.food[2] + more), min(top, g.gold[2] + more)
            g.play(choose(g, rng.randint(1, 6)))
    return g


def trial(games=10):
    """{level: {red's player: share of games the die rival wins, in percent}}"""
    out = {}
    for level, more in LEVELS:
        out[level] = {}
        for first in ("careless", "plain", "shrewd", "sharp"):
            won = sum(play(first, land, land * 100 + k, more).winner == 2
                      for land in range(len(gen.LANDS)) for k in range(games))
            out[level][first] = round(100 * won / (games * len(gen.LANDS)))
    return out


def main():
    print("The die rival as blue, on the 32 lands, 10 games a land. The share of games it wins")
    print("against each of the model's players as red (careless picks any move at random):")
    for level, row in trial().items():
        print("  %-7s" % level + "  ".join("%s %2d%%" % kv for kv in row.items()))


if __name__ == "__main__":
    main()
