"""Checks on the rules. Run with: python3 -m pytest -q"""

import random

import pytest

from game import (Game, W, H, WATER, PLAIN, HILL, NONE, FARM, FORT,
                  EXPLORE, CLAIM, BUILD_FARM, BUILD_MINE, BUILD_FORT, ATTACK,
                  PASS, make_land, beside)
from rivals import NAMES, choose

END = (PASS, 0, 0)


def test_land_is_the_same_turned_round():
    for seed in range(1, 200):
        land = make_land(seed)
        for y in range(H):
            for x in range(W):
                assert land[y][x] == land[H - 1 - y][W - 1 - x]


def test_homes_are_plain_and_not_boxed_in_by_water():
    for seed in range(1, 200):
        g = Game(seed=seed)
        for hx, hy in g.homes.values():
            assert g.land[hy][hx] == PLAIN
            assert all(g.land[y][x] != WATER for x, y in beside(hx, hy))


def test_start():
    g = Game(seed=1)
    assert g.count(1) == g.count(2) == 1
    assert g.player == 1 and g.turn == 1
    assert g.food[1] == g.rules["start_food"]            # no income in the first turn of all
    assert g.food[2] == g.rules["start_food"]
    assert g.gold[2] == g.rules["start_gold"] + g.rules["second_gold"]
    assert g.seen[1][H - 1][0] and g.seen[1][H - 2][0] and g.seen[1][H - 1][1]
    assert not g.seen[1][0][W - 1]


def test_claim_costs_food_and_shows_the_land_beside():
    g = Game(seed=1)
    food = g.food[1]
    cost = g.claim_cost(1)
    g.play((CLAIM, 1, H - 1))
    assert g.owner[H - 1][1] == 1
    assert g.food[1] == food - cost
    assert g.seen[1][H - 1][2]
    assert g.player == 2


def test_an_illegal_move_is_refused():
    g = Game(seed=1)
    with pytest.raises(ValueError):
        g.play((CLAIM, 4, 3))           # not beside anything of ours
    with pytest.raises(ValueError):
        g.play((ATTACK, W - 1, 0))      # the enemy home, far away
    with pytest.raises(ValueError):
        g.play((BUILD_FARM, 0, H - 1))  # nothing is built on the home


def test_explore_is_free_and_shows_nine_squares():
    g = Game(seed=1)
    assert (EXPLORE, 0, H - 3) in g.moves()
    before = (g.food[1], g.gold[1])
    g.play((EXPLORE, 0, H - 3))
    assert (g.food[1], g.gold[1]) == before
    assert g.seen[1][H - 4][1] and g.seen[1][H - 3][0]
    # It does not use up the turn, and there is one a turn.
    assert g.player == 1 and g.actions_left == 1
    assert not any(m[0] == EXPLORE for m in g.moves())
    g.play(END)
    g.play(END)
    assert g.player == 1 and any(m[0] == EXPLORE for m in g.moves())


def test_a_farm_feeds():
    g = Game(seed=1)
    g.play((CLAIM, 1, H - 1))
    g.play(END)
    g.gold[1] = 50
    food_before, _ = g.income(1)
    g.play((BUILD_FARM, 1, H - 1))
    assert g.building[H - 1][1] == FARM
    assert g.income(1)[0] > food_before


def test_a_bigger_realm_pays_more():
    g = Game(seed=1)
    small = g.claim_cost(1)
    for x in range(1, 4):
        g.owner[H - 1][x] = 1
    assert g.claim_cost(1) > small


def _front(g):
    """Put the two realms side by side: 1 holds C3, 2 holds D3."""
    for x, y, p in ((2, 2, 1), (3, 2, 2)):
        g.land[y][x] = PLAIN
        g.owner[y][x] = p
        g.seen[1][y][x] = g.seen[2][y][x] = True


def test_attack_takes_the_square_and_what_stood_on_it_is_lost():
    g = Game(seed=1)
    _front(g)
    g.building[2][3] = FARM
    g.gold[1] = 50
    cost = g.attack_cost(1, 3, 2)
    g.play((ATTACK, 3, 2))
    assert g.owner[2][3] == 1
    assert g.building[2][3] == NONE
    assert g.gold[1] == 50 - cost


def test_a_fort_and_a_neighbour_make_a_square_dearer():
    g = Game(seed=1)
    _front(g)
    bare = g.attack_cost(1, 3, 2)
    g.building[2][3] = FORT
    assert g.attack_cost(1, 3, 2) == bare + g.rules["attack_fort"]
    g.owner[2][4] = 2
    assert g.attack_cost(1, 3, 2) == bare + g.rules["attack_fort"] + g.rules["attack_support"]


def test_a_fort_shields_the_squares_beside_it_but_not_itself():
    g = Game(seed=1)
    _front(g)
    g.owner[2][4] = 2
    g.gold[1] = 99
    assert (ATTACK, 3, 2) in g.moves_at(1, 3, 2)
    g.building[2][4] = FORT                 # player 2's fort beside the square
    assert g.shielded(3, 2)
    assert (ATTACK, 3, 2) not in g.moves_at(1, 3, 2)
    assert not g.shielded(4, 2)             # the fort itself can still be taken
    g.building[2][4] = NONE
    g.building[2][3] = FORT
    assert not g.shielded(3, 2)
    assert (ATTACK, 3, 2) in g.moves_at(1, 3, 2)


def test_a_square_cannot_be_taken_straight_back():
    g = Game(seed=1)
    _front(g)
    g.owner[2][4] = 2
    g.gold[1] = g.gold[2] = 90
    g.play((ATTACK, 3, 2))
    assert g.player == 2
    assert (ATTACK, 3, 2) not in g.moves()
    g.play(END)
    g.play(END)
    assert (ATTACK, 3, 2) in g.moves()      # a turn later it can be


def test_taking_the_home_wins():
    g = Game(seed=1)
    g.owner[0][W - 2] = 1
    g.seen[1][0][W - 1] = True
    g.gold[1] = 90
    g.play((ATTACK, W - 1, 0))
    assert g.winner == 1 and g.how == "home taken"
    with pytest.raises(ValueError):
        g.play(END)


def test_the_count_at_the_end():
    g = Game(seed=1)
    g.owner[H - 1][1] = 1
    for _ in range(g.turn_limit * 2):
        g.play(END)
    assert g.winner == 1 and g.how == "squares counted"
    assert g.turn == g.turn_limit


def test_actions_a_turn():
    g = Game(seed=1, actions=2)
    g.play((CLAIM, 1, H - 1))
    assert g.player == 1 and g.actions_left == 1
    g.play(END)
    assert g.player == 2 and g.actions_left == 2


def test_two_people_see_the_same_land():
    g = Game(seed=1, shared_sight=True)
    assert g.seen[1] is g.seen[2]
    assert g.seen[1][0][W - 1]


def test_stores_stop_at_the_top():
    g = Game(seed=1)
    g.food[1] = g.gold[1] = 99
    g.play(END)
    g.play(END)
    assert g.food[1] == 99 and g.gold[1] == 99


@pytest.mark.parametrize("actions", [1, 2, 4])
def test_every_player_finishes_games_with_legal_moves(actions):
    """Each of the computer's players, against each other, on 15 lands.
    play() refuses an illegal move, so finishing is the check."""
    for a in NAMES:
        for b in NAMES:
            for seed in range(1, 16):
                g = Game(seed=seed, actions=actions)
                rng = random.Random(seed)
                while g.winner is None:
                    g.play(choose(g, a if g.player == 1 else b, rng))
                    assert 0 <= g.food[1] <= 99 and 0 <= g.gold[2] <= 99
                assert g.turn <= g.turn_limit


def test_no_player_looks_at_land_it_has_not_seen():
    """Change the land a realm has not seen. Its choice must not change."""
    for name in NAMES:
        if name == "careless":
            continue
        for seed in range(1, 30):
            g = Game(seed=seed)
            h = Game(seed=seed)
            for y in range(H):
                for x in range(W):
                    if not h.seen[1][y][x]:
                        h.land[y][x] = HILL if h.land[y][x] != HILL else PLAIN
            assert choose(g, name, random.Random(1)) == choose(h, name, random.Random(1))
