"""Stake & Claim: play the computer's players against each other.

    python3 tourney.py                 every pair, 200 games each way
    python3 tourney.py --games 50      fewer games
    python3 tourney.py --actions 2     two actions a turn
    python3 tourney.py --show sharp shrewd --seed 7    watch one game
"""

import argparse
import random

from game import Game, board_text, move_text
from rivals import NAMES, choose


def play_game(first, second, seed, actions=1, show=False):
    game = Game(seed=seed, actions=actions)
    rng = random.Random(seed * 7919 + 1)
    names = {1: first, 2: second}
    while game.winner is None:
        p = game.player
        move = choose(game, names[p], rng)
        if show:
            print("turn %2d  %-8s %s" % (game.turn, names[p], move_text(game, move)))
        game.play(move)
        if show and game.player != p and p == 2:
            print(board_text(game), "\n")
    if show:
        print(board_text(game))
        who = {0: "a draw", 1: first + " (first)", 2: second + " (second)"}
        print("\nWinner: %s, %s, in turn %d" % (who[game.winner], game.how, game.turn))
    return game


def tournament(games, actions):
    print("Actions a turn: %d.  Each pair plays %d lands, each side once.\n"
          % (actions, games))
    wins = {a: {b: 0.0 for b in NAMES} for a in NAMES}
    first_wins = draws = total = 0
    by_home = 0
    turns = 0
    for i, a in enumerate(NAMES):
        for b in NAMES[i + 1:]:
            for seed in range(1, games + 1):
                for first, second in ((a, b), (b, a)):
                    g = play_game(first, second, seed, actions)
                    total += 1
                    turns += g.turn
                    by_home += g.how == "home taken"
                    if g.winner == 0:
                        draws += 1
                        wins[a][b] += 0.5
                        wins[b][a] += 0.5
                    else:
                        winner = first if g.winner == 1 else second
                        loser = second if g.winner == 1 else first
                        wins[winner][loser] += 1
                        first_wins += g.winner == 1
    per = games * 2
    print("Games won, as a percentage. Read along the row: row beat column.\n")
    print(" " * 10 + "".join("%9s" % n for n in NAMES))
    for a in NAMES:
        cells = "".join("%9s" % ("-" if a == b else "%d" % round(100 * wins[a][b] / per))
                        for b in NAMES)
        print("%-10s%s" % (a, cells))
    print()
    print("The realm that moves first won %d%% of games that had a winner."
          % round(100 * first_wins / max(1, total - draws)))
    print("Games ended by taking the home: %d%%.  Draws: %d%%."
          % (round(100 * by_home / total), round(100 * draws / total)))
    print("Average length: %.1f turns of %d." % (turns / total, Game(actions=actions).turn_limit))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--games", type=int, default=200)
    ap.add_argument("--actions", type=int, default=1, choices=(1, 2, 4))
    ap.add_argument("--show", nargs=2, metavar=("FIRST", "SECOND"), choices=NAMES)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    if args.show:
        play_game(args.show[0], args.show[1], args.seed, args.actions, show=True)
    else:
        tournament(args.games, args.actions)
