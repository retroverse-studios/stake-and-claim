"""Compare a screenshot from the atari-2600 checker with the model.

    python3 tools/shot_check.py build/hudboard.png

The screenshot is 160 colour clocks by 212 lines, drawn 4 by 2. The picture
is the model's 159 lines from the first that has anything on it. Every
colour clock of every line must be lit or dark as the model says, and each
of the model's nine colours must be one colour on the screen, different from
the others.
"""
import sys
from PIL import Image
import hud as L

im = Image.open(sys.argv[1]).convert("RGB")
sx, sy = im.width // 160, im.height // 212
want = L.full_screen(L.State())
px = [[im.getpixel((x * sx, y * sy)) for x in range(160)] for y in range(212)]
lit = [[sum(p) >= 60 for p in row] for row in px]
top = next(y for y in range(212) if any(lit[y]))
bad = 0
seen = {}
for i, line in enumerate(want):
    exp = "".join(c * 4 for c in line)
    got = "".join("#" if b else " " for b in lit[top + i])
    if got != "".join("#" if c != " " else " " for c in exp):
        bad += 1
        if bad <= 6:
            print("line %3d\n  got  %s\n  want %s" % (i, got.replace(" ", "."), exp.replace(" ", ".")))
    for x, c in enumerate(exp):
        if c != " " and lit[top + i][x]:
            seen.setdefault(c, set()).add(px[top + i][x])
rest = sum(any(row) for row in lit[top + len(want):])
print("the picture starts at line %d; %d of %d lines differ from the model; %d lit lines after it"
      % (top, bad, len(want), rest))
one = all(len(v) == 1 for v in seen.values())
apart = len({next(iter(v)) for v in seen.values()}) == len(seen)
print("colours: %s" % ", ".join("%s #%02x%02x%02x" % ((c,) + next(iter(v))) for c, v in sorted(seen.items())))
if not (one and apart and len(seen) == 9) or rest:
    print("the nine colours are not nine, each its own")
    bad += 1
sys.exit(1 if bad else 0)
