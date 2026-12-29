"""The report of a finished game: what its link holds after the #.

    python3 tools/report.py LINK         read one back, move by move
    python3 tools/report.py check        have the lands or the rules changed since the edition they are known by?

The report page (site/stake-and-claim in the reports repo) reads the same
letters. It has the rules too, so the link is every move and nothing else,
and the page plays the game again.

The first letter is the game: F is Stake & Claim. Then a string of bits,
high bit first, five to a letter, 0s to the end of the last letter. The
letters are 0 to 9 and A to V, for 0 to 31.

  3      the edition of the lands and the rules (EDITION)
  5      the land, 0 to 31
  2      who the second player is: 0 a person, 1 easy, 2 normal, 3 hard
  1      no fog?
  then   the turns, red's and blue's by turns, till the game is over:
  1        a look round first? Not there if this player had seen the whole
           land when the turn began
  6          the square looked at, if so
  8        what ended the turn: 0 nothing done; 1 to 240 is 1 + 48 x what
           + the square, where what is 0 claim, 1 farm, 2 mine, 3 fort and
           4 attack; GAVE the player gave the game up (no cartridge does yet)
  5      a check: from 0, for every five bits before it, five times what it was and
           those bits, the low 5. One wrong letter always shows

Squares are 0 to 47, a row at a time from the top left.

It always fits. A look shows the square and all round it, so no square
beside one looked at is ever looked at again, and a land of 8 by 6 has room
for 12 such squares. 40 turns each come to 80 x 9 + 24 x 6 bits and the 11 at
the start: 175 letters and the check. The code has room for MOST.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import screen as S      # noqa: E402
import gen              # noqa: E402  (the one-colour game's, through screen)
import game as M        # noqa: E402  (the model)

GAME, MOST, GAVE = "F", 183, 255
LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV"
EDITION = 1
EDITIONS = {1: "c545a46ca40bd6e0"}


def edition_data():
    """What the page needs: the lands, the rules' numbers, the card's, and the pictures."""
    rules = {k: v for k, v in M.RULES.items() if k != "turns"}
    rules["turns"] = M.RULES["turns"][gen.ACTIONS]
    lands = []
    for n, name in enumerate(S.LAND_NAMES):
        lands.append([name.title(), "".join(str(t) for row in gen.new_game(1, n).land for t in row)])
    return dict(rules=rules, lands=lands,
                tips=dict(idle=M.TIP_IDLE, miss=M.TIP_MISS, lost=M.TIP_LOST, poor=M.TIP_POOR, hoard=M.TIP_HOARD, glut=M.TIP_GLUT),
                pictures=dict(zip(("bare", "farm", "mine", "fort", "home", "block"), S.GLYPHS)))


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:16]


def start(level, land, fog_off):
    """The model's game as the cartridge starts it."""
    g = gen.new_game(level, land)
    if fog_off:
        for p in (1, 2):
            g.seen[p] = [[True] * M.W for _ in range(M.H)]
    return g


def check(fives):
    c = 0
    for v in fives:
        c = (5 * c + v) & 31
    return c


def pack(level, land, fog_off, log):
    """The link's letters, from the model's log of a finished game."""
    g = start(level, land, fog_off)
    out, fresh = f"{EDITION:03b}{land:05b}{level:02b}{int(fog_off)}", True
    for _, _, move in log:
        action, x, y = move
        square = y * M.W + x
        if fresh:
            blind = not all(all(row) for row in g.seen[g.player])
            out += str(int(action == M.EXPLORE)) if blind else ""
        if action == M.EXPLORE:
            out += f"{square:06b}"
        else:
            out += f"{0 if action == M.PASS else 1 + 48 * (action - M.CLAIM) + square:08b}"
        fresh = action != M.EXPLORE
        g.play(move)
    assert g.winner is not None and fresh
    out += "0" * (-len(out) % 5)
    fives = [int(out[i:i + 5], 2) for i in range(0, len(out), 5)]
    fives.append(check(fives))
    assert len(fives) <= MOST
    return GAME + "".join(LETTERS[v] for v in fives)


def unpack(link):
    """The game a link holds, played again: (the model's game, level, land, no fog)."""
    fives = [LETTERS.index(c) for c in link[1:]]
    if link[0] != GAME or check(fives[:-1]) != fives[-1]:
        raise ValueError("not a whole link")
    bits, at = "".join(f"{v:05b}" for v in fives[:-1]), 0

    def n(k):
        nonlocal at
        if at + k > len(bits):
            raise ValueError("the link stops before the game does")
        at += k
        return int(bits[at - k:at], 2)
    if n(3) != EDITION:
        raise ValueError("another edition")
    land, level, fog_off = n(5), n(2), bool(n(1))
    g = start(level, land, fog_off)
    while g.winner is None:
        if not all(all(row) for row in g.seen[g.player]) and n(1):
            s = n(6)
            g.play((M.EXPLORE, s % M.W, s // M.W))
        v = n(8)
        if v:
            what, s = divmod(v - 1, 48)
            g.play((M.CLAIM + what, s % M.W, s // M.W))
        else:
            g.play((M.PASS, 0, 0))
    return g, level, land, fog_off


def main():
    if sys.argv[1:] == ["check"]:
        now = fingerprint(edition_data())
        if now != EDITIONS[EDITION]:
            sys.exit(f"The lands or the rules are not those of edition {EDITION} ({now}). See the top of this file.")
        print(f"the lands and the rules are those of edition {EDITION}")
    elif len(sys.argv) == 2 and sys.argv[1][:1] == GAME:
        g, level, land, fog_off = unpack(sys.argv[1])
        for turn, p, move in g.log:
            print(f"{turn:3} {('red', 'blue')[p - 1]:5}{M.move_text(g, move)}")
        print(f"{S.LAND_NAMES[land]}, {('two people', 'easy', 'normal', 'hard')[level]}{', no fog' * fog_off}. {len(sys.argv[1]) - 1} letters of {MOST}. "
              f"{('A draw', 'Red won', 'Blue won')[g.winner]}, {g.how}")
    else:
        sys.exit(__doc__.split("\n\n")[1])


if __name__ == "__main__":
    main()
