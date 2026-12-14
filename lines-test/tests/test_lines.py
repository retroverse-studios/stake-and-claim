"""Check the lines look test in the kit's cycle-exact 6507, beside the
model in tools/lines.py.

    python3 tests/test_lines.py      (from lines-test/, after make)

The kit's 6507 draws no picture. So this compares what the display routine
reads, 512 bytes of cartridge RAM, with the model's, and counts the lines of
every frame. `make shot` compares a real picture with the model.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(os.path.dirname(ROOT), "kit")
sys.path.insert(0, os.path.join(KIT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import lines as L                   # noqa: E402

BANK = 1
W, H, N = L.W, L.H, L.N


def main():
    lab = Lab(os.path.join(ROOT, "build", "linesboard.bin"), os.path.join(ROOT, "build", "linesboard.sym"))
    r = []
    b = L.sample()

    def ram_board():
        return list(lab.m.e3ram[BANK][0x300:0x300 + N])

    def lines():
        return list(lab.m.e3ram[BANK][:512])

    def letters_ok():
        """The lines without the cursor's bars, which this test moves by writing memory."""
        strip = lambda dl: [0 if i % 8 == 7 else v for i, v in enumerate(dl)]
        return strip(lines()) == strip(L.display_list(b))

    def cur():
        return lab.z("CY") * W + lab.z("CX")

    def board_ok(what):
        ok = lines() in (L.display_list(b, cur()), L.display_list(b))
        r.append((ok, f"{what}: the lines are the model's, 512 bytes"))

    def line_ok(what):
        want = L.square_text(b[cur()], cur())
        got = lab.text(72, G)
        r.append((got == want, f"{what}: the square's line is {got!r}" + ("" if got == want else f", not {want!r}")))

    def cursor_ok(what):
        seen = set()
        for _ in range(40):
            lab.frame()
            got = lines()
            seen.add("on" if got == L.display_list(b, cur()) else "off" if got == L.display_list(b) else "wrong")
        r.append((seen == {"on", "off"}, f"{what}: the cursor's bars are the model's, and blink"))

    def move(stick, n=1):
        for _ in range(n):
            lab.press(stick)

    lab.frames(200)
    r.append((ram_board() == b, "the sample position is in RAM, all 48 squares"))
    r.append((cur() == L.HOME1, f"the cursor starts on player 1's home, A6: square {cur()}"))
    r.append((all(lab.z("colW", i) == L.COLOURS[c] for i, c in enumerate(L.COLOUR_ORDER)),
              "the seven colours are on once the board is drawn"))
    board_ok("at the start")
    r.append((lab.text(64, G) == L.status_text(), f"the top line: {lab.text(64, G)!r}"))
    line_ok("at the start")
    cursor_ok("at the start")

    move("R", 9)
    move("D", 2)
    lab.frames(10)
    r.append((cur() == N - 1, f"the right and bottom edges stop the cursor: square {cur()}"))
    cursor_ok("in the far corner")
    move("U", 7)
    move("L", 9)
    lab.frames(10)
    r.append((cur() == 0, f"and the left and top edges: square {cur()}"))

    bad = []
    for y in range(H):
        for x in range(W):
            lab.frames(8)
            if lab.text(72, G) != L.square_text(b[cur()], cur()):
                bad.append(cur())
            if x < W - 1:
                move("R" if y % 2 == 0 else "L")
        if y < H - 1:
            move("D")
    r.append((not bad, "every square's line of text is the model's" + (f"; not {bad}" if bad else "")))
    board_ok("after walking every square")

    # fire and SELECT on every square, three times round
    wrong = 0
    for i in range(N):
        lab.m.ram[lab.sym["CX"] & 0x7F] = i % W
        lab.m.ram[lab.sym["CY"] & 0x7F] = i // W
        for step in range(7):
            fire = step % 2 == 0
            lab.press(fire=fire, select=not fire)
            lab.frames(4)
            b[i] = L.next_owner(b[i], i) if fire else L.next_thing(b[i], i)
            if ram_board() != b or not letters_ok():
                wrong += 1
    r.append((wrong == 0, "fire and SELECT on every square, seven presses each: the board and the lines are the model's"
              + (f"; {wrong} are not" if wrong else "")))
    lab.frames(12)
    line_ok("after them")

    # every picture a square can have, in each of the eight columns
    wrong = 0
    for spot in range(8, 16):
        for v in [0, 0x40, 0x41, 0x42, 0x43] + [0x40 | (o << 4) | (k << 2) | land
                                                 for o in (1, 2) for k in range(4) for land in range(3)]:
            lab.m.e3ram[BANK][0x300 + spot] = v
            b[spot] = v
            lab.m.ram[lab.sym["Q"] & 0x7F] = spot       # ask for that square to be drawn
            lab.m.ram[lab.sym["QN"] & 0x7F] = 1
            lab.frames(2)
            if not letters_ok():
                wrong += 1
    r.append((wrong == 0, "all 29 pictures, in each of the eight columns, are the model's"
              + (f"; {wrong} are not" if wrong else "")))

    lab.press(reset=True)
    lab.frames(200)
    b = L.sample()
    r.append((ram_board() == b and cur() == L.HOME1, "RESET lays the sample position out again"))
    board_ok("after RESET")

    lab.finish(r)
    report(r)


if __name__ == "__main__":
    main()
