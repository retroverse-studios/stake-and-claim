"""Check the colour look test beside the model in tools/colour.py.

    python3 tests/test_colour.py        (from colour-test/, after make)

Two tools. The lab kit's cycle-exact 6507 (../kit/tools/vcs.py) runs the
controls and counts every frame's lines; it draws nothing. The atari-2600
checker's emulator draws the picture, and its screenshots are compared with
the model: every dot of every band of every square, the black grid, and the
cursor's box.
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import vcs                          # noqa: E402
import colour as C                  # noqa: E402
from PIL import Image               # noqa: E402

ROM = os.path.join(ROOT, "build", "colourboard.bin")
SYM = os.path.join(ROOT, "build", "colourboard.sym")
CHECK = os.path.expanduser("~/.claude/skills/atari-2600/scripts/check.mjs")

FIRST_LINE = 10                     # the top band's first line in the checker's picture
ROW_LINES = 29                      # a row of squares and the black lines round it
BAND_LINES = [(0, 5), (5, 4), (9, 4), (13, 4), (17, 4), (21, 4)]
BLACK = (0, 0, 0)


def shots(taps, frames, at):
    """Run the ROM in the checker with these presses. -> {frame: picture}."""
    out = os.path.join(ROOT, "build", "test.png")
    cmd = ["node", CHECK, ROM, "--frames", str(frames), "--png", out,
           "--shots", ",".join(str(f) for f in at)]
    for t in taps:
        cmd += ["--tap", t]
    res = subprocess.run(cmd, capture_output=True, text=True)
    ok = "TIMING OK: every frame was exactly 262 lines" in res.stdout
    pics = {f: Image.open(os.path.join(ROOT, "build", "test-f%d.png" % f)).convert("RGB") for f in at}
    return ok, pics


def dot(im, x, line):
    """The colour of colour clock x on TV line `line` of a checker picture."""
    return im.getpixel((x * 4 + 1, line * 2))


def compare(im, tiles, cursor, palette):
    """Every square against the model. -> a list of what is wrong.
    palette: {the 2600's colour number: the picture's colour}, filled as it goes."""
    wrong = []
    for i, tile in enumerate(tiles):
        cx, cy = i % 8, i // 8
        top = FIRST_LINE + cy * ROW_LINES
        for band, (off, n) in enumerate(BAND_LINES):
            want = C.bands(tile)[band]
            for line in range(top + off, top + off + n):
                for x in range(cx * 20, cx * 20 + 16):
                    if i == cursor and (x - cx * 20 < 2 or x - cx * 20 >= 14):
                        continue                    # the cursor's sides
                    got = dot(im, x, line)
                    if palette.setdefault(want, got) != got:
                        wrong.append("square %d band %d clock %d line %d" % (i, band, x, line))
                for x in range(cx * 20 + 16, cx * 20 + 20):     # the grid
                    if dot(im, x, line) != BLACK:
                        wrong.append("grid after square %d, clock %d line %d" % (i, x, line))
        for line in range(top + 25, top + 29):                  # the black lines under it
            for x in range(cx * 20, cx * 20 + 20):
                if i + 8 == cursor and line == top + 28 or i == cursor and line == top + 25:
                    continue                                    # the cursor's bars
                if dot(im, x, line) != BLACK:
                    wrong.append("under square %d, clock %d line %d" % (i, x, line))
    seen = {}
    for number, rgb in palette.items():                         # two colours must not look the same
        if rgb in seen and seen[rgb] >> 1 != number >> 1:
            wrong.append("colours $%02X and $%02X look the same" % (seen[rgb], number))
        seen[rgb] = number
    return wrong


def cursor_box(im, square):
    """The colours of the cursor's box round a square: (top, sides, bottom) as sets."""
    cx, cy = square % 8, square // 8
    top = FIRST_LINE + cy * ROW_LINES
    xs = range(cx * 20, cx * 20 + 16)
    t = {dot(im, x, top - 1) for x in xs}
    b = {dot(im, x, top + 25) for x in xs}
    s = {dot(im, x, line) for line in range(top, top + 25)
         for x in (cx * 20, cx * 20 + 1, cx * 20 + 14, cx * 20 + 15)}
    return t, s, b


def main():
    r = []
    tiles = C.sample()
    palette = {}

    # ---- the controls and the frame, in the cycle-exact 6507
    sym = vcs.symbols(SYM)
    run = vcs.Run(open(ROM, "rb").read(), sym)
    bad = []
    count = [0]

    def frame(**inputs):
        lines = run.frame(**inputs)
        count[0] += 1
        if lines != 262:
            bad.append((count[0], lines))

    def press(**inputs):
        for _ in range(3):
            frame(**inputs)
        for _ in range(3):
            frame()

    def board():
        a = sym["board"] & 0x7F
        return list(run.m.ram[a:a + 48])

    def cur():
        return run.ram("CY") * 8 + run.ram("CX")

    for _ in range(10):
        frame()
    r.append((board() == tiles, "the sample position is in RAM, all 48 squares"))
    r.append((cur() == C.HOME1, f"the cursor starts on your home, A6: square {cur()}"))
    press(fire=True)
    press(select=True)
    r.append((board() == tiles, "fire and SELECT do nothing to a home square"))
    for _ in range(9):
        press(stick="R")
    for _ in range(3):
        press(stick="D")
    r.append((cur() == 47, f"the right and bottom edges stop the cursor: square {cur()}"))
    for _ in range(9):
        press(stick="U")
    for _ in range(12):
        press(stick="L")
    r.append((cur() == 0, f"and the left and top edges: square {cur()}"))
    for _ in range(40):
        frame(stick="R")
    r.append((cur() == 7 or cur() > 2, f"a held stick keeps moving: square {cur()}"))

    press(reset=True)
    for _ in range(4):
        press(stick="U" if cur() >= 8 else "")
    for _ in range(8):
        press(stick="L")
    press(stick="D")                        # A2
    c = cur()
    start = tiles[c]
    press(fire=True)
    r.append((board()[c] == start, "fire does nothing to land not yet seen") if start == C.HIDDEN
             else (board()[c] == C.next_owner(start), "fire gives the square to the next owner"))
    press(reset=True)
    r.append((board() == tiles, "RESET lays the sample position out again"))
    press(stick="U")                        # from A6 to A5
    c = cur()
    t = tiles[c]
    owners = []
    for _ in range(3):
        press(fire=True)
        t = C.next_owner(t)
        owners.append(board()[c] == t)
    r.append((all(owners) and t == tiles[c], "fire, three pushes: each owner in turn, and round"))
    things = []
    for _ in range(8):
        press(select=True)
        t = C.next_thing(t)
        things.append(board()[c] == t)
    r.append((all(things), "SELECT, eight pushes: each thing in turn, and land not yet seen"))
    r.append((not bad, f"{count[0]} frames in the 6507, all 262 lines" + (f"; NOT: {bad[:5]}" if bad else "")))
    r.append((not run.m.bad_reads and not run.m.bad_writes,
              f"reads and writes in bounds ({len(run.m.bad_reads)} bad reads, {len(run.m.bad_writes)} bad writes)"))
    end = sym["ZPEND"]
    r.append((run.m.sp_low + 1 >= end,
              f"the stack's lowest byte ${run.m.sp_low + 1:02X}, the variables end below ${end:02X}"))

    # ---- the picture, in the checker's emulator
    ok, pics = shots([], 60, [8, 24])
    r.append((ok, "60 frames in the checker's emulator, all 262 lines"))
    wrong = compare(pics[8], tiles, C.HOME1, palette)
    r.append((not wrong, "at the start: every square, band and grid line is the model's, dot for dot"
              + (f"; NOT: {len(wrong)}, first {wrong[:3]}" if wrong else "")))
    white = palette.get(0x0E)
    t, s, b = cursor_box(pics[8], C.HOME1)
    r.append((t == s == b and len(t) == 1 and t != {BLACK},
              f"the cursor's box is whole round A6, in one colour: {sorted(t | s | b)}"))
    t2, s2, b2 = cursor_box(pics[24], C.HOME1)
    r.append((s2 == {BLACK} and s != s2, "and it is black 16 frames later: it blinks"))

    # every column: the cursor's box sits on its square
    taps = ["up@10-12"] + ["right@%d-%d" % (30 + 20 * k, 32 + 20 * k) for k in range(7)]
    at = [20 + 20 * k for k in range(8)]
    ok, pics = shots(taps, 180, at)
    bad_cols = []
    for k, f in enumerate(at):
        sq = C.HOME1 - 8 + k
        t, s, b = cursor_box(pics[f], sq)
        w = compare(pics[f], tiles, sq, palette)
        if not (t == s == b and len(t) == 1) or w:
            bad_cols.append((k, sorted(t), sorted(s), w[:2]))
    r.append((ok and not bad_cols, "the cursor's box sits on its square in all eight columns, and the board round it is right"
              + (f"; NOT: {bad_cols[:3]}" if bad_cols else "")))

    # a change shows: up to A5, fire
    ok, pics = shots(["up@10-12", "fire@30-32", "right@50-52"], 80, [70])
    after = list(tiles)
    after[C.HOME1 - 8] = C.next_owner(after[C.HOME1 - 8])
    wrong = compare(pics[70], after, C.HOME1 - 7, palette)
    r.append((ok and not wrong, "after fire on A5 the picture shows the new owner"
              + (f"; NOT: {len(wrong)}, first {wrong[:3]}" if wrong else "")))
    r.append((len(set(palette.values())) >= 16, f"{len(set(palette.values()))} different colours on screen"))

    good = True
    for ok, text in r:
        print(("  ok    " if ok else "  FAIL  ") + text)
        good &= ok
    print("ALL PASS" if good else "SOMETHING FAILED")
    sys.exit(0 if good else 1)


if __name__ == "__main__":
    main()
