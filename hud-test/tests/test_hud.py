"""Check the HUD look test in the kit's cycle-exact 6507, beside the model
in tools/hud.py.

    python3 tests/test_hud.py      (from hud-test/, after make)

The kit's 6507 draws no picture. So this compares what the display routine
reads from cartridge RAM, 512 bytes for the board and 252 for the bars,
with the model's, and counts the lines of every frame. `make shot` compares
a real picture with the model.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(os.path.dirname(ROOT), "kit")
sys.path.insert(0, os.path.join(KIT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
import hud as L                     # noqa: E402

BANK = 1
W, H, N = L.W, L.H, L.N
BRD = 0x300
HUD = 0x200


def main():
    lab = Lab(os.path.join(ROOT, "build", "hudboard.bin"), os.path.join(ROOT, "build", "hudboard.sym"))
    r = []
    st = L.State()

    def ram_board():
        return list(lab.m.e3ram[BANK][BRD:BRD + N])

    def lines():
        return list(lab.m.e3ram[BANK][:512])

    def bars():
        return list(lab.m.e3ram[BANK][HUD:HUD + 9 * L.HUD_N])

    def strip(dl):
        """The lines without the cursor's bars."""
        return [0 if i % 8 == 7 else v for i, v in enumerate(dl)]

    def letters_ok():
        return strip(lines()) == strip(L.display_list(st.board))

    def cur():
        return lab.z("CY") * W + lab.z("CX")

    def poke(name, value):
        lab.m.ram[lab.sym[name] & 0x7F] = value

    def state_ok():
        return (ram_board() == st.board and bars() == L.hud_ram(st) and cur() == st.cursor
                and lab.z("ACT") == st.act and lab.z("WHO") == st.who and lab.z("TURN") == st.left
                and [lab.z("STF"), lab.z("STF", 1)] == st.food and [lab.z("STG"), lab.z("STG", 1)] == st.gold)

    def check(what):
        ok = state_ok() and lines() in (L.display_list(st.board, st.cursor), L.display_list(st.board))
        r.append((ok, f"{what}: the board, its lines and the bars are the model's"))

    def move(stick, n=1):
        for _ in range(n):
            lab.press(stick)
            x, y = st.cursor % W, st.cursor // W
            x = min(W - 1, x + 1) if stick == "R" else max(0, x - 1) if stick == "L" else x
            y = min(H - 1, y + 1) if stick == "D" else max(0, y - 1) if stick == "U" else y
            st.cursor = y * W + x

    def step(stick="R"):
        """Hold fire, push the stick right or left, let both go: the menu moves and nothing is done."""
        for held in ("", stick, stick, stick, "", ""):
            lab.frame(held, fire=True)
        lab.frames(3)

    def choose(act):
        """Step the menu until the marker is on the action. It must be one that can be done here."""
        while st.act != act:
            step()
            L.select(st)
            lab.frames(2)

    def force(act):
        """Put the marker on an action the menu would not stop on."""
        poke("ACT", act)
        poke("HDIRT", lab.z("HDIRT") | 0x18)
        st.act = act

    def go(square):
        poke("CX", square % W)
        poke("CY", square // W)
        poke("HDIRT", lab.z("HDIRT") | 0x68)        # as a move of the stick does
        st.cursor = square

    lab.frames(200)
    r.append((ram_board() == st.board, "the sample position is in RAM, all 48 squares"))
    r.append((cur() == L.HOME1, f"the cursor starts on player 1's home, A6: square {cur()}"))
    r.append((all(lab.z("colW", i) == L.COLOURS[c] for i, c in enumerate(L.COLOUR_ORDER)),
              "the board's seven colours are on once it is drawn"))
    check("at the start")
    shown = [a for a in range(7) if L.result(st, a) is not None]
    r.append((st.food[0] == 12 and st.gold[0] == 16 and st.left == 40 and shown == [L.END],
              "the bars show 40 turns left, food 12 and gold 16, and on the home the menu has only the end of the turn"))

    seen = set()
    for _ in range(40):
        lab.frame()
        got = lines()
        seen.add("on" if got == L.display_list(st.board, cur()) else "off" if got == L.display_list(st.board) else "wrong")
    r.append((seen == {"on", "off"}, "the cursor's bars are the model's, and blink"))

    move("R", 9)
    move("D", 2)
    lab.frames(10)
    r.append((cur() == N - 1 == st.cursor, f"the right and bottom edges stop the cursor: square {cur()}"))
    move("U", 7)
    move("L", 9)
    lab.frames(10)
    r.append((cur() == 0 == st.cursor, f"and the left and top edges: square {cur()}"))

    # the menu and the price, on every square
    bad = 0
    prices = set()
    menus = set()
    for y in range(H):
        for x in range(W):
            lab.frames(6)
            bad += not state_ok()
            menus.add(tuple(a for a in range(7) if L.result(st, a) is not None))
            for _ in range(7):
                step()
                L.select(st)
                lab.frames(3)
                bad += not state_ok()
                prices.add(L.price(st))
            if x < W - 1:
                move("R" if y % 2 == 0 else "L")
        if y < H - 1:
            move("D")
    r.append((bad == 0, "on every square the menu shows only what can be done there, fire and right stops only on those, "
              "and the marker and price are the model's" + (f"; {bad} are not" if bad else "")))
    move("U")                           # A5, player 1's: several actions can be done
    back = []
    for _ in range(7):
        step("L")
        L.select(st, -1)
        lab.frames(3)
        back.append(state_ok())
    r.append((all(back), "fire held and the stick pushed left walks the menu the other way"))
    lab.press("R", fire=True)           # pushed together, and held: one step, and nothing done
    L.select(st)
    lab.frames(3)
    r.append((state_ok(), "and fire let go after a push does nothing to the square"))
    r.append((len(menus) >= 4 and (0, 2) in prices and (0, 0) in prices,
              f"{len(menus)} different menus and {len(prices)} different prices were seen"))

    go(13)                              # F2, player 2's fort
    force(L.ATTACK)
    lab.frames(8)
    r.append((state_ok() and L.price(st) == (1, 10),
              "an attack on a fort is 10 gold, and the bars show two dashes under gold"))
    go(4)                               # E1, a wood
    lab.frames(8)
    r.append((state_ok() and L.price(st) == (1, 6), "and on a wood 6 gold: a dash and a dot"))

    # fire: every action on every square, both players taking turns
    wrong = done = refused = flashes = 0
    kinds = set()
    for i in range(N):
        go(i)
        lab.frames(3)
        for act in (L.EXPLORE, L.CLAIM, L.FARM, L.ATTACK, L.MINE, L.FORT):
            before = list(st.board)
            if L.result(st, act) is None:
                force(act)
            else:
                choose(act)
            lab.frames(3)
            wrong += not state_ok()
            did = L.fire(st)
            lab.press(fire=True)
            lab.frames(3)
            wrong += not state_ok()
            if did:
                done += 1
                kinds.add(act)
                looks = set()
                for _ in range(L.FLASH + 6):
                    lab.frame()
                    got = strip(lines())
                    hidden = list(st.board)
                    hidden[i] = 0
                    looks.add("lit" if got == strip(L.display_list(st.board))
                              else "dark" if got == strip(L.display_list(hidden)) else "wrong")
                flashes += looks == {"lit", "dark"}
                wrong += not letters_ok()
            else:
                refused += 1
                wrong += st.board != before
        choose(L.END)
        L.fire(st)
        lab.press(fire=True)
        lab.frames(8)
        wrong += not state_ok()
    r.append((wrong == 0, f"fire, six actions on each of 48 squares, the players taking turns: {done} done, "
              f"{refused} refused, and each time the board, the stores and the bars are the model's"
              + (f"; {wrong} are not" if wrong else "")))
    r.append((kinds == set(range(6)), f"all six actions were done somewhere: {sorted(kinds)}"))
    r.append((flashes == done, f"each of the {done} changed squares flashed, dark and lit, and ended lit"
              + ("" if flashes == done else f"; {flashes} did")))

    # the turns run out and start again; the stores stop at 99
    wrong = 0
    lefts = set()
    choose(L.END)
    for _ in range(100):
        L.fire(st)
        lab.press(fire=True)
        lab.frames(8)
        wrong += not state_ok()
        lefts.add(st.left)
    r.append((wrong == 0 and lefts == set(range(1, 41)) and max(st.food + st.gold) == 99,
              "100 ends of turn: the turn bar goes from 40 blocks to 1 and starts again, the colour changes with "
              "the player, and the stores stop at 99"))

    # every picture a square can have, in each of the eight columns
    wrong = 0
    for spot in range(8, 16):
        for v in [0, 0x40, 0x41, 0x42, 0x43] + [0x40 | (o << 4) | (k << 2) | land
                                                 for o in (1, 2) for k in range(4) for land in range(3)]:
            lab.m.e3ram[BANK][BRD + spot] = v
            st.board[spot] = v
            poke("Q", spot)                 # ask for that square to be drawn
            poke("QN", 1)
            lab.frames(2)
            if not letters_ok():
                wrong += 1
    r.append((wrong == 0, "all 29 pictures, in each of the eight columns, are the model's"
              + (f"; {wrong} are not" if wrong else "")))

    lab.press(reset=True)
    lab.frames(200)
    st = L.State()
    check("after RESET")

    # the two switches
    plain = lab.m.set_inputs
    lab.m.set_inputs = lambda *a, **k: plain(*a, **dict(k, bw=True))
    lab.frames(30)
    st.bw = True
    r.append((state_ok() and all(lab.z("colW", i) == L.BW[c] for i, c in enumerate(L.COLOUR_ORDER)),
              "TV type at black and white: the board's and the bars' colours are the model's greys"))
    lab.m.set_inputs = plain
    lab.frames(30)
    st.bw = False
    r.append((state_ok() and all(lab.z("colW", i) == L.COLOURS[c] for i, c in enumerate(L.COLOUR_ORDER)),
              "and at colour, the colours again"))
    lab.m.set_inputs = lambda *a, **k: plain(*a, **dict(k, left_a=True))
    st.filled = True
    seen = []
    for _ in range(60):
        lab.frame()
        seen.append((lab.z("shiftf"), lab.z("hudlow")))
    r.append((state_ok(), "left difficulty at A: the menu's dark lines are lit too"))
    r.append((set(seen) == {(0, L.HB_LOW), (0x80, L.HB_LOW - 1)} and all(a != b for a, b in zip(seen, seen[1:])),
              "and every other frame the board is a line lower, with a dark line fewer under it"))
    move("R")
    step()
    L.select(st)
    lab.frames(20)
    r.append((state_ok(), "and the controls work as before"))
    lab.m.set_inputs = plain
    st.filled = False
    lab.frames(12)
    r.append((state_ok(), "at B the menu is striped again"))
    r.append((set((lab.z("shiftf"), lab.z("hudlow")) for _ in range(4) if lab.frame() is None) == {(0, L.HB_LOW)},
              "and the board is steady"))

    lab.finish(r)
    report(r)


if __name__ == "__main__":
    main()
