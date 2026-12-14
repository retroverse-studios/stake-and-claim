"""Check the letters look test beside the model in tools/letters.py.

    python3 tests/test_letters.py        (from letters-test/, after make)

Two tools. The lab kit's cycle-exact 6507 (../kit/tools/vcs.py) runs the
controls, counts every frame's lines, and holds the playfield bytes kept in
the Superchip to the model's. It draws nothing. The atari-2600 checker's
emulator draws the picture, and its screenshots are compared with the
model: every dot of every line of every square, the black grid, and the
cursor's box.
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import vcs                          # noqa: E402
import letters as S                 # noqa: E402
from PIL import Image               # noqa: E402

ROM = os.path.join(ROOT, "build", "lettersboard.bin")
SYM = os.path.join(ROOT, "build", "lettersboard.sym")
CHECK = os.path.expanduser("~/.claude/skills/atari-2600/scripts/check.mjs")

ROW_LINES = 30                      # a row of squares and the black lines round it
SQUARE_LINES = 24
BLACK = (0, 0, 0)


def line_kind(n):
    """What line n of a square's 24 is: ('top',), ('body',) or ('pic', row)."""
    if n < 3 or n >= 21:
        return ("top",)
    g, part = divmod(n - 3, 4)
    return ("pic", g) if part < 2 else ("body",)


def shots(taps, frames, at):
    """Run the ROM in the checker with these presses. -> (timing ok, {frame: picture})."""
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


def first_line(im):
    """The first TV line of the picture that is not all black."""
    for line in range(im.size[1] // 2):
        if any(dot(im, x, line) != BLACK for x in range(160)):
            return line
    return None


def compare(im, tiles, cursor, palette, first):
    """Every square against the model. -> a list of what is wrong.
    palette: {the 2600's colour number: the picture's colour}, filled as it goes."""
    wrong = []

    def want(number, got, where):
        if palette.setdefault(number, got) != got:
            wrong.append(where)

    for i, tile in enumerate(tiles):
        cx, cy = i % 8, i // 8
        top = first + cy * ROW_LINES
        rows = S.picture_rows(S.PICTURE_ORDER[S.picture_of(tile)])
        for n in range(SQUARE_LINES):
            kind = line_kind(n)
            line = top + n
            for x in range(cx * 20, cx * 20 + 16):
                if i == cursor and (x - cx * 20 < 2 or x - cx * 20 >= 14):
                    continue                        # the cursor's sides
                got = dot(im, x, line)
                where = "square %d line %d clock %d" % (i, n, x)
                if kind[0] == "top":
                    want(S.top_colour(tile), got, where)
                elif kind[0] == "body":
                    want(S.body_colour(tile), got, where)
                elif rows[kind[1]][(x - cx * 20) // 4]:
                    want(S.INK, got, where)
                elif got != BLACK:
                    wrong.append(where)
            for x in range(cx * 20 + 16, cx * 20 + 20):         # the grid
                if dot(im, x, line) != BLACK:
                    wrong.append("grid after square %d, line %d clock %d" % (i, n, x))
        for line in range(top + SQUARE_LINES, top + ROW_LINES):  # the black lines under it
            for x in range(cx * 20, cx * 20 + 20):
                if i + 8 == cursor and line == top + ROW_LINES - 1 or i == cursor and line == top + SQUARE_LINES:
                    continue                                     # the cursor's bars
                if dot(im, x, line) != BLACK:
                    wrong.append("under square %d, line %d clock %d" % (i, line, x))
    return wrong


def cursor_box(im, square, first):
    """The colours of the cursor's box round a square: (top, sides, bottom) as sets."""
    cx, cy = square % 8, square // 8
    top = first + cy * ROW_LINES
    xs = range(cx * 20, cx * 20 + 16)
    t = {dot(im, x, top - 1) for x in xs}
    b = {dot(im, x, top + SQUARE_LINES) for x in xs}
    s = {dot(im, x, line) for line in range(top, top + SQUARE_LINES)
         for x in (cx * 20, cx * 20 + 1, cx * 20 + 14, cx * 20 + 15)}
    return t, s, b


def main():
    r = []
    tiles = S.sample()
    palette = {}

    # ---- the controls, the frame and the Superchip, in the cycle-exact 6507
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

    def kept():
        """The playfield bytes the cartridge keeps, as the model lays them out."""
        a = sym["P0"] & 0x7F
        sc = run.m.sc
        return [(run.m.ram[a + i], sc[i], sc[30 + i], sc[60 + i], sc[90 + i]) for i in range(30)]

    def model_kept(t):
        return [S.pf_line(t[row * 8:row * 8 + 8], g) for row in range(6) for g in range(5)]

    def cur():
        return run.ram("CY") * 8 + run.ram("CX")

    for _ in range(10):
        frame()
    r.append((board() == tiles, "the sample position is in memory, all 48 squares"))
    r.append((kept() == model_kept(tiles), "the playfield bytes in the Superchip are the model's, all 150"))
    r.append((cur() == S.HOME1, f"the cursor starts on your home, A6: square {cur()}"))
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
    press(fire=True)
    if tiles[0] == S.HIDDEN:
        r.append((board() == tiles, "fire does nothing to land not yet seen"))
    else:                       # the sample position shows A1 now: fire changes its owner
        after1 = list(tiles)
        after1[0] = S.next_owner(after1[0])
        r.append((board() == after1, "fire on A1 gives it to the next owner"))
        press(fire=True)        # and round to where it was
        press(fire=True)
    press(reset=True)
    for _ in range(5):
        press(stick="D")
    press(stick="U")                        # A5
    c = cur()
    t = list(tiles)
    owners = []
    for _ in range(3):
        press(fire=True)
        t[c] = S.next_owner(t[c])
        owners.append(board() == t)
    r.append((c == S.HOME1 - 8 and all(owners) and t == tiles, "fire on A5, three pushes: each owner in turn, and round"))
    things, names = [], []
    for _ in range(8):
        press(select=True)
        t[c] = S.next_thing(t[c])
        things.append(board() == t)
        names.append(S.PICTURE_ORDER[S.picture_of(t[c])])
        for _ in range(8):
            frame()
        things.append(kept() == model_kept(t))
    r.append((all(things), f"SELECT, eight pushes, with the Superchip's bytes following: {', '.join(names)}"))
    press(reset=True)
    for _ in range(8):
        frame()
    r.append((board() == tiles and kept() == model_kept(tiles), "RESET lays the sample position out again"))
    r.append((not bad, f"{count[0]} frames in the 6507, all 262 lines" + (f"; NOT: {bad[:5]}" if bad else "")))
    # A store to the Superchip through an index touches the byte once before
    # it writes it. The write that follows makes it right, so those are let go.
    reads = [x for x in run.m.bad_reads if not 0x1000 <= x[1] <= 0x107F]
    r.append((not reads and not run.m.bad_writes,
              f"reads and writes in bounds ({len(reads)} bad reads, {len(run.m.bad_writes)} bad writes)"))
    end = sym["ZPEND"]
    r.append((run.m.sp_low + 1 >= end,
              f"the stack's lowest byte ${run.m.sp_low + 1:02X}, the variables end below ${end:02X}"))

    # ---- the picture, in the checker's emulator
    ok, pics = shots([], 60, [10, 26])
    first = first_line(pics[10])
    r.append((ok, "60 frames in the checker's emulator, all 262 lines"))
    r.append((first is not None, f"the board's first line is TV line {first} of the checker's picture"))
    wrong = compare(pics[10], tiles, S.HOME1, palette, first)
    r.append((not wrong, "at the start: every square's colours, picture and grid are the model's, dot for dot"
              + (f"; NOT: {len(wrong)}, first {wrong[:3]}" if wrong else "")))
    t_, s_, b_ = cursor_box(pics[10], S.HOME1, first)
    r.append((t_ == s_ == b_ and len(t_) == 1 and t_ != {BLACK},
              f"the cursor's box is whole round A6, in one colour: {sorted(t_ | s_ | b_)}"))
    t2, s2, b2 = cursor_box(pics[26], S.HOME1, first)
    r.append((BLACK in s2 and s_ != s2, "and it is black 16 frames later: it blinks"))

    taps = ["up@10-12"] + ["right@%d-%d" % (30 + 20 * k, 32 + 20 * k) for k in range(7)]
    at = [20 + 20 * k for k in range(8)]
    ok, pics = shots(taps, 180, at)
    bad_cols = []
    for k, f in enumerate(at):
        sq = S.HOME1 - 8 + k
        w = compare(pics[f], tiles, sq, palette, first)
        t_, s_, b_ = cursor_box(pics[f], sq, first)
        if w or not (t_ == b_ and len(t_) == 1 and t_ <= s_):
            bad_cols.append((k, sorted(t_), w[:2]))
    r.append((ok and not bad_cols, "the cursor's box sits on its square in all eight columns, and the board round it is right"
              + (f"; NOT: {bad_cols[:3]}" if bad_cols else "")))

    # The checker has no SELECT to press; the 6507 run above covers it.
    ok, pics = shots(["up@10-12", "fire@30-32", "right@50-52"], 90, [80])
    after = list(tiles)
    a5 = S.HOME1 - 8
    after[a5] = S.next_owner(after[a5])
    wrong = compare(pics[80], after, a5 + 1, palette, first)
    r.append((ok and not wrong, "after fire on A5 the picture shows the new owner"
              + (f"; NOT: {len(wrong)}, first {wrong[:3]}" if wrong else "")))
    r.append((len(set(palette.values())) >= 6, f"{len(set(palette.values()))} different colours on screen"))

    good = True
    for ok, text in r:
        print(("  ok    " if ok else "  FAIL  ") + text)
        good &= ok
    print("ALL PASS" if good else "SOMETHING FAILED")
    sys.exit(0 if good else 1)


if __name__ == "__main__":
    main()
