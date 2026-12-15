"""Compare a screenshot from the atari-2600 checker with the model.

    python3 tools/shot_check.py build/stakecolour.png

The screenshot is 160 colour clocks by 212 lines, drawn 4 by 2: the opening
position, a few seconds after fire on the title screen. The picture is the
model's 159 lines from the first that has anything on it. Every colour
clock of every line must be lit or dark as the model says (the cursor
blinks, so with it or without), and each of the model's colours that is on
the screen must be one colour there, different from the others.
"""
import sys
from PIL import Image
import screen as S

im = Image.open(sys.argv[1]).convert("RGB")
sx, sy = im.width // 160, im.height // 212
px = [[im.getpixel((x * sx, y * sy)) for x in range(160)] for y in range(212)]
lit = [[sum(p) >= 60 for p in row] for row in px]
first = next(i for i, line in enumerate(S.full_screen(S.gen.new_game(2), S.View())) if line.strip())
top = next(y for y in range(212) if any(lit[y])) - first      # the model's first lines are dark at the start
best = None
for cursor in (True, False):
    want = S.full_screen(S.gen.new_game(2), S.View(), cursor)
    bad, seen, out = 0, {}, []
    for i, line in enumerate(want):
        exp = "".join(c * 4 for c in line)
        got = "".join("#" if b else " " for b in lit[top + i])
        if got != "".join("#" if c != " " else " " for c in exp):
            bad += 1
            if bad <= 6:
                out.append("line %3d\n  got  %s\n  want %s" % (i, got.replace(" ", "."), exp.replace(" ", ".")))
        for x, c in enumerate(exp):
            if c != " " and lit[top + i][x]:
                seen.setdefault(c, set()).add(px[top + i][x])
    if best is None or bad < best[0]:
        best = (bad, seen, out, cursor)
bad, seen, out, cursor = best
print("\n".join(out))
rest = sum(any(row) for row in lit[top + len(want):])
print("the picture starts at line %d, the cursor %s; %d of %d lines differ from the model; %d lit lines after it"
      % (top, "showing" if cursor else "not showing", bad, len(want), rest))
one = all(len(v) == 1 for v in seen.values())
apart = len({next(iter(v)) for v in seen.values()}) == len(seen)
print("colours: %s" % ", ".join("%s #%02x%02x%02x" % ((c,) + next(iter(v))) for c, v in sorted(seen.items())))
if not (one and apart) or rest:
    print("the %d colours are not each its own" % len(seen))
    bad += 1
sys.exit(1 if bad else 0)
