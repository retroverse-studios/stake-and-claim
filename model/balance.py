"""Stake & Claim: is the rule set balanced?

    python3 balance.py              every question below, 150 lands each
    python3 balance.py --games 40   quicker

It plays the computer's players, and five one-idea players made for this
file, against each other, and prints what a designer would ask:

  1. Does moving first matter?
  2. Does one plan beat every other?
  3. Is every action used?
  4. Can the realm that falls behind come back?
  5. How do games end, and how close are they?

It cannot say whether the game is fun, or how a person plays.
"""

import argparse
import random
from collections import Counter

from game import (Game, EXPLORE, CLAIM, BUILD_FARM, BUILD_MINE, BUILD_FORT,
                  ATTACK, PASS, PLAIN, HILL, W, H)
import rivals

ACTIONS = ["explore", "claim", "farm", "mine", "fort", "attack", "pass"]


# ---- four players with one idea each

def _near(game, p, x, y):
    ex, ey = game.homes[3 - p]
    return (W + H - 2) - (abs(x - ex) + abs(y - ey))


def grabber(game, rng):
    """Land and nothing else: claims, explores, never builds, never fights."""
    p = game.player
    moves = game.moves(p)
    claims = [m for m in moves if m[0] == CLAIM]
    if claims:
        return max(claims, key=lambda m: _near(game, p, m[1], m[2]) + rng.random())
    looks = [m for m in moves if m[0] == EXPLORE]
    return rng.choice(looks) if looks else moves[-1]


def banker(game, rng):
    """Income first: a farm or a mine on every square it can, then land.
    Never fights."""
    p = game.player
    moves = game.moves(p)
    builds = [m for m in moves if m[0] in (BUILD_FARM, BUILD_MINE)]
    if builds:
        food, gold = game.income(p)

        def worth(m):
            land = game.land[m[2]][m[1]]
            if m[0] == BUILD_FARM:
                return (3 if land == PLAIN else 0) + (gold - food) + rng.random()
            return (3 if land == HILL else 0) + (food - gold) + rng.random()
        return max(builds, key=worth)
    claims = [m for m in moves if m[0] == CLAIM]
    if claims:
        return rng.choice(claims)
    looks = [m for m in moves if m[0] == EXPLORE]
    return rng.choice(looks) if looks else moves[-1]


def raider(game, rng):
    """Takes the cheapest enemy square whenever it can pay. Otherwise plays
    as the shrewd rival does."""
    p = game.player
    hits = [m for m in game.moves(p) if m[0] == ATTACK]
    if hits:
        return min(hits, key=lambda m: game.attack_cost(p, m[1], m[2]) + rng.random())
    return rivals.choose(game, "shrewd", rng)


def waller(game, rng):
    """A fort on every square that touches the enemy. Otherwise shrewd,
    and it never attacks."""
    p = game.player
    moves = game.moves(p)
    forts = [m for m in moves if m[0] == BUILD_FORT
             and rivals.sees_enemy_beside(game, p, m[1], m[2])]
    if forts:
        return rng.choice(forts)
    move = rivals.choose(game, "turtle", rng)
    return move


def guard(game, rng):
    """Sharp, with one fort beside its home once the enemy is within three
    steps. With the shield rule that one fort keeps the home safe until it
    falls."""
    p = game.player
    e = 3 - p
    hx, hy = game.homes[p]
    move = rivals.choose(game, "sharp", rng)
    if move[0] == ATTACK and (move[1], move[2]) == game.homes[e]:
        return move
    near = any(game.owner[y][x] == e and game.seen[p][y][x] and 0 < abs(x - hx) + abs(y - hy) <= 3
               for y in range(H) for x in range(W))
    if near and not game.shielded(hx, hy):
        forts = [m for m in game.moves(p) if m[0] == BUILD_FORT and abs(m[1] - hx) + abs(m[2] - hy) == 1]
        if forts:
            return rng.choice(forts)
    return move


EXTRA = {"grabber": grabber, "banker": banker, "raider": raider, "waller": waller, "guard": guard}
PLAYERS = ["plain", "shrewd", "sharp", "turtle", "rusher"] + list(EXTRA)


def choose(game, name, rng):
    if name in EXTRA:
        return EXTRA[name](game, rng)
    return rivals.choose(game, name, rng)


# ---- one game, with notes taken

def play(first, second, seed):
    game = Game(seed=seed)
    rng = random.Random(seed * 7919 + 1)
    names = {1: first, 2: second}
    used = {1: Counter(), 2: Counter()}
    lead = {}                       # turn -> who held more squares as it ended
    while game.winner is None:
        p, turn = game.player, game.turn
        move = choose(game, names[p], rng)
        used[p][move[0]] += 1
        game.play(move)
        if p == 2 and turn in (10, 20, 30):
            a, b = game.count(1), game.count(2)
            lead[turn] = 1 if a > b else 2 if b > a else 0
    return game, used, lead


def pct(n, d):
    return "%3d%%" % round(100 * n / d) if d else "   -"


def main(games):
    seeds = range(1, games + 1)

    print("STAKE & CLAIM: BALANCE.  %d lands, each played from both seats.\n" % games)

    # 1. the first move
    print("1. DOES MOVING FIRST MATTER?")
    print("   The same player in both seats. 50% is fair.\n")
    for name in ("plain", "shrewd", "sharp", "rusher", "grabber"):
        w = Counter()
        for s in seeds:
            g, _, _ = play(name, name, s)
            w[g.winner] += 1
        print("   %-8s first seat wins %s, second %s, drawn %s"
              % (name, pct(w[1], games), pct(w[2], games), pct(w[0], games)))

    # 2. every plan against every other
    print("\n2. DOES ONE PLAN BEAT EVERY OTHER?")
    print("   Games won, as a percentage. Row beat column.\n")
    wins = {a: {b: 0.0 for b in PLAYERS} for a in PLAYERS}
    ends, lengths, margins = Counter(), [], []
    use = {n: Counter() for n in PLAYERS}
    held = {10: [0, 0], 20: [0, 0], 30: [0, 0]}     # [leader won, had a leader]
    total = 0
    for i, a in enumerate(PLAYERS):
        for b in PLAYERS[i + 1:]:
            for s in seeds:
                for first, second in ((a, b), (b, a)):
                    g, used, lead = play(first, second, s)
                    total += 1
                    ends[g.how] += 1
                    lengths.append(g.turn)
                    if g.how != "home taken":
                        margins.append(abs(g.count(1) - g.count(2)))
                    use[first] += used[1]
                    use[second] += used[2]
                    for t, who in lead.items():
                        if who and g.winner:
                            held[t][1] += 1
                            held[t][0] += who == g.winner
                    if g.winner == 0:
                        wins[a][b] += 0.5
                        wins[b][a] += 0.5
                    else:
                        winner, loser = (first, second) if g.winner == 1 else (second, first)
                        wins[winner][loser] += 1
    per = games * 2
    print("   " + " " * 9 + "".join("%8s" % n for n in PLAYERS) + "     all")
    table = []
    for a in PLAYERS:
        cells = "".join("%8s" % ("-" if a == b else "%d" % round(100 * wins[a][b] / per)) for b in PLAYERS)
        overall = sum(wins[a].values()) / (per * (len(PLAYERS) - 1))
        table.append((overall, a))
        print("   %-9s%s%7d%%" % (a, cells, round(100 * overall)))
    print()
    for a in PLAYERS:
        losses = [b for b in PLAYERS if b != a and wins[a][b] < wins[b][a]]
        print("   %-8s loses to: %s" % (a, ", ".join(losses) or "nobody"))

    # 3. the actions
    print("\n3. IS EVERY ACTION USED?")
    print("   Each player's moves, as a share of all it made.\n")
    print("   " + " " * 9 + "".join("%9s" % a for a in ACTIONS))
    for n in PLAYERS:
        all_ = sum(use[n].values())
        print("   %-9s" % n + "".join("%9s" % pct(use[n][k], all_) for k in range(7)))

    # 4. coming back
    print("\n4. CAN THE REALM THAT FALLS BEHIND COME BACK?")
    print("   Of games where one realm held more squares at that turn, how often it went on to win.\n")
    for t in (10, 20, 30):
        won, had = held[t]
        print("   ahead after turn %d: wins %s   (the other realm came back %s)"
              % (t, pct(won, had), pct(had - won, had)))

    # 5. endings
    print("\n5. HOW DO GAMES END, AND HOW CLOSE ARE THEY?\n")
    for how, n in ends.most_common():
        print("   %-16s %s" % (how, pct(n, total)))
    lengths.sort()
    print("   length: %.1f turns on average; a quarter are over by turn %d"
          % (sum(lengths) / len(lengths), lengths[len(lengths) // 4]))
    if margins:
        margins.sort()
        close = sum(1 for m in margins if m <= 2)
        print("   games that went to the count: decided by %d squares at the middle; %s by 2 or fewer"
              % (margins[len(margins) // 2], pct(close, len(margins))))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--games", type=int, default=150)
    main(ap.parse_args().games)
