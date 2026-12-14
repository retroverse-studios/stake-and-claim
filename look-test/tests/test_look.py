"""Check the look test in the kit's cycle-exact 6507, beside the model in
tools/board.py.

    python3 tests/test_look.py        (from look-test/, after make)

The board in RAM must be the sample position. The picture must be the
model's, dot for dot. The cursor must be the model's ring, blink, and stop
at the edges. Fire and SELECT must change the square as the model says, and
not the home squares. Every frame must be 262 lines.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(os.path.dirname(ROOT), "kit")
sys.path.insert(0, os.path.join(KIT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import board                        # noqa: E402

RAM_BOARD = 1


def main():
    lab = Lab(os.path.join(ROOT, "build", "lookboard.bin"), os.path.join(ROOT, "build", "lookboard.sym"))
    r = []
    b = board.sample()
    fog = [True]

    def ram_board():
        return list(lab.m.e3ram[RAM_BOARD][:48])

    def cur():
        return lab.z("CY") * 8 + lab.z("CX")

    def squares():
        """The picture's top 64 rows, less the cursor's square."""
        c = cur()
        x0, y0 = (c % 8) * 12, (c // 8) * 10
        return {p for p in lab.picture() if p[1] < 64
                and not (x0 <= p[0] < x0 + 12 and y0 <= p[1] < y0 + 10)}

    def board_ok(what):
        want = board.render(b, fog[0], skip={cur()})
        got = squares()
        r.append((got == want, f"{what}: the board is the model's, dot for dot"
                  + ("" if got == want else f" ({len(got ^ want)} dots differ)")))

    def line_ok(what):
        want = board.square_text(b[cur()], cur(), fog[0])
        got = lab.text(72, G)
        r.append((got == want, f"{what}: the square's line is {got!r}"
                  + ("" if got == want else f", not {want!r}")))

    def move(stick, n=1):
        for _ in range(n):
            lab.press(stick)

    lab.frames(90)
    r.append((ram_board() == b, "the sample position is in RAM, all 48 squares"))
    r.append((cur() == board.HOME1, f"the cursor starts on your home, A6: square {cur()}"))
    board_ok("at the start")
    r.append((lab.text(64, G) == board.status_text(), f"the top line: {lab.text(64, G)!r}"))
    line_ok("at the start")

    # the cursor: the model's ring turned over the square's picture, and blinking
    here = board.render(b, True) & {(x, y) for x in range(12) for y in range(50, 60)}
    ring = here ^ board.cursor_dots(board.HOME1)
    seen = []
    for _ in range(40):
        lab.frame()
        got = {p for p in lab.picture() if p[0] < 12 and 50 <= p[1] < 60}
        if got not in seen:
            seen.append(got)
    r.append((len(seen) == 2 and here in seen and ring in seen,
              "the cursor is the model's ring, and blinks"))

    move("R", 3)
    lab.frames(10)
    r.append((cur() == board.HOME1 + 3, f"three pushes right: square {cur()}"))
    board_ok("after moving")
    line_ok("after moving")
    move("R", 8)
    move("D", 3)
    lab.frames(10)
    r.append((cur() == 47, f"the right and bottom edges stop the cursor: square {cur()}"))
    move("U", 9)
    move("L", 12)
    lab.frames(10)
    r.append((cur() == 0, f"and the left and top edges: square {cur()}"))
    board_ok("in the top left corner")
    line_ok("on land not yet seen" if not b[0] & 0x40 else "in the corner")

    # every square's line of text
    bad = []
    for y in range(6):
        for x in range(8):
            lab.frames(8)
            want = board.square_text(b[cur()], cur(), True)
            if lab.text(72, G) != want:
                bad.append(cur())
            if x < 7:
                move("R" if y % 2 == 0 else "L")
        if y < 5:
            move("D")
    r.append((not bad, "every square's line of text is the model's" + (f"; not {bad}" if bad else "")))
    board_ok("after walking every square")

    # fire: the next owner
    lab.press(reset=True)
    lab.frames(90)
    r.append((ram_board() == b and cur() == board.HOME1, "RESET lays the sample position out again"))
    lab.press(fire=True)
    lab.frames(10)
    r.append((ram_board() == b, "fire does nothing to a home square"))
    lab.press(select=True)
    lab.frames(10)
    r.append((ram_board() == b, "nor does SELECT"))
    move("U")
    c = cur()
    for step in range(3):
        lab.press(fire=True)
        lab.frames(10)
        owner = ((b[c] >> 4) & 3) + 1
        if owner == 3:
            b[c] &= 0xC3
        else:
            b[c] = (b[c] & 0xCF) | (owner << 4)
        r.append((ram_board() == b, f"fire, push {step + 1}: the square's owner is {(b[c] >> 4) & 3}"))
        line_ok("then")
    move("R")
    board_ok("with the cursor moved off")
    move("L")

    # SELECT: the next thing, eight pushes to come round
    start = b[c]
    names = []
    for step in range(8):
        lab.press(select=True)
        lab.frames(10)
        v = b[c]
        if not v & 0x40:
            v = (v & 0xB0) | 0x40
        elif v & 0x0C == 0x0C:
            v &= 0xB3
        elif v & 0x0C:
            v += 4
        elif v & 3 == 3:
            v = (v & 0xF0) | 4
        else:
            v += 1
        b[c] = v
        names.append(board.square_text(v, c)[4:17].strip())
        if ram_board() != b:
            r.append((False, f"SELECT, push {step + 1}: the square is ${lab.m.e3ram[RAM_BOARD][c]:02X}, not ${v:02X}"))
            break
        if lab.text(72, G) != board.square_text(v, c, True):
            r.append((False, f"SELECT, push {step + 1}: the line is {lab.text(72, G)!r}"))
            break
    else:
        r.append((len(set(names)) == 8, f"SELECT steps through eight things: {', '.join(names)}"))
    move("R")
    lab.frames(10)
    board_ok("after SELECT")

    # the right difficulty switch: A shows everything
    fog[0] = False
    for _ in range(60):
        lines = lab.run.frame(right_a=True)
        lab.n += 1
        if lines != 262:
            lab.bad_frames.append((lab.n, lines))
    board_ok("with the right difficulty switch at A, which shows everything")
    line_ok("and")
    fog[0] = True
    lab.frames(60)
    board_ok("and back at B")

    lab.finish(r)
    report(r)


if __name__ == "__main__":
    main()
