"""Stake & Claim: the players the computer runs.

Three rivals for the game (plain, shrewd, sharp) and three test players
(careless, turtle, rusher) that are only here to try the rules.

None of them looks ahead. Each gives every open move a score and takes the
best. That is work a 6507 can do, a square a frame.

None of them cheats. They use what their realm has seen, the stores of both
realms (which are on the screen), and nothing else.
"""

import random

from game import (W, H, PLAIN, HILL, WOOD, NONE, FARM, MINE, FORT,
                  EXPLORE, CLAIM, BUILD_FARM, BUILD_MINE, BUILD_FORT, ATTACK,
                  PASS, beside, around)

# How each player weighs things. Guesses, to be tuned with the tournament.
STYLES = {
    #            push: wanting squares nearer the enemy
    #            fight: added to every attack
    #            noise: how much chance is in the choice
    #            wary: watches what the enemy can afford (the sharp rival)
    "plain":   dict(push=0.2, fight=0.0, noise=5.0, wary=False),
    "shrewd":  dict(push=0.3, fight=0.0, noise=0.1, wary=False),
    "sharp":   dict(push=0.6, fight=0.0, noise=0.1, wary=True),
    "turtle":  dict(push=0.0, fight=-9.0, noise=0.1, wary=False),
    "rusher":  dict(push=0.9, fight=4.0, noise=0.1, wary=False),
}
NAMES = ["careless"] + list(STYLES)
RIVALS = ["plain", "shrewd", "sharp"]


def choose(game, name, rng=random):
    """The move this player makes now."""
    p = game.player
    moves = game.moves(p)
    if name == "careless":
        real = moves[:-1]
        return rng.choice(real) if real else moves[-1]
    style = STYLES[name]
    best, best_score = moves[-1], 0.0
    for move in moves[:-1]:
        s = score(game, p, move, style) + rng.uniform(0, style["noise"])
        if s > best_score:
            best, best_score = move, s
    return best


def sees_enemy_beside(game, p, x, y):
    e = 3 - p
    return any(game.seen[p][ny][nx] and game.owner[ny][nx] == e
               for nx, ny in beside(x, y))


def score(game, p, move, style):
    action, x, y = move
    e = 3 - p
    hx, hy = game.homes[p]
    ex, ey = game.homes[e]
    near_enemy = (W + H - 2) - (abs(x - ex) + abs(y - ey))   # 0 far, 12 at it
    by_home = abs(x - hx) + abs(y - hy) == 1
    land = game.land[y][x]
    border = sees_enemy_beside(game, p, x, y)
    wary = style["wary"]

    # The sharp rival saves for the enemy's home when it stands beside it.
    saving = False
    if wary and game.touches(p, ex, ey) and not game.shielded(ex, ey):
        saving = game.gold[p] < game.attack_cost(p, ex, ey)

    if action == EXPLORE:
        hidden = sum(1 for nx, ny in around(x, y) if not game.seen[p][ny][nx])
        # It is free, once a turn: look before doing anything but taking the home.
        return (20.0 if game.rules["explore_free"] else 1.0) + 0.6 * hidden

    if action == CLAIM:
        s = 5.0 + (2, 2, 1, 0)[land] + style["push"] * near_enemy
        if border:
            s += 1.0
        if wary and by_home:
            s += 2.0                 # keep the enemy off the home's edges
        return s

    if action in (BUILD_FARM, BUILD_MINE):
        if saving:
            return 0.5
        food, gold = game.income(p)
        if action == BUILD_FARM:
            s = 6.0 + (3 if land == PLAIN else 0) + (gold - food)
        else:
            s = 6.0 + (3 if land == HILL else 0) + (food - gold)
        if border:
            s -= 2.0                 # the enemy would take it
        return s

    if action == BUILD_FORT:
        if saving:
            return 0.5
        if not border:
            return 2.5 if (wary and by_home) else 0.5
        s = 4.0
        if wary:
            if game.gold[e] >= game.attack_cost(e, x, y):
                s += 3.0             # they can take it this turn
            if by_home:
                s += 3.0
        return s

    if action == ATTACK:
        if (x, y) == (ex, ey):
            return 1000.0
        s = 7.0 + style["fight"] + style["push"] * near_enemy
        if game.building[y][x] in (FARM, MINE):
            s += 3.0
        if wary:
            if by_home:
                s += 6.0             # drive them from the home's edges
            if saving:
                s -= 6.0
        return s

    return 0.0
