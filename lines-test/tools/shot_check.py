"""Compare a screenshot from the atari-2600 checker with the model.

    python3 tools/shot_check.py build/linesboard.png [cursor square, or -1]

The screenshot is 160 colour clocks by 212 lines, drawn 4 by 2. The board
is the first 126 lines from the first that has anything on it. Every colour
clock of every line must be lit or dark as the model says, and each of the
model's seven colours must be one colour on the screen, different from the
other six.
"""
import sys
from PIL import Image
import lines as L

im = Image.open(sys.argv[1]).convert("RGB")
cursor = int(sys.argv[2]) if len(sys.argv) > 2 else L.HOME1
cursor = None if cursor < 0 else cursor
sx, sy = im.width // 160, im.height // 212
want = L.screen(L.sample(), cursor)
px = [[im.getpixel((x * sx, y * sy)) for x in range(160)] for y in range(212)]
lit = [[sum(p) >= 60 for p in row] for row in px]
top = next(y for y in range(212) if any(lit[y]))
top -= next(i for i, line in enumerate(want) if line.strip())
bad = 0
seen = {}
for i, line in enumerate(want):
    exp = " " * 16 + "".join(c * 4 for c in line) + " " * 16
    got = "".join("#" if b else " " for b in lit[top + i])
    if got != "".join("#" if c != " " else " " for c in exp):
        bad += 1
        if bad <= 6:
            print("line %3d\n  got  %s\n  want %s" % (i, got.replace(" ", "."), exp.replace(" ", ".")))
    for x, c in enumerate(exp):
        if c != " " and lit[top + i][x]:
            seen.setdefault(c, set()).add(px[top + i][x])
print("the board starts at line %d; %d of %d lines differ from the model" % (top, bad, len(want)))
one = all(len(v) == 1 for v in seen.values())
apart = len({next(iter(v)) for v in seen.values()}) == len(seen)
print("colours: %s" % ", ".join("%s #%02x%02x%02x" % ((c,) + next(iter(v))) for c, v in sorted(seen.items())))
if not (one and apart and len(seen) == 7):
    print("the seven colours are not seven, each its own")
    bad += 1
sys.exit(1 if bad else 0)
