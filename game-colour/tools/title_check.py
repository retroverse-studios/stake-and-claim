"""Compare a screenshot of one of the title's pages with the model, dot by dot.

    python3 tools/title_check.py build/title.png            the title
    python3 tools/title_check.py --settings build/settings.png

The screenshot is 160 colour clocks by 212 lines, drawn 4 by 2. Every
colour clock of the model's 157 lines must be lit or dark as the model
says, and each colour of the model's (and each shade of the name's) must be one colour on the screen,
different from the others.
"""
import sys
from PIL import Image
import screen as S

name = [a for a in sys.argv[1:] if not a.startswith("--")][0]
t = S.Title(page=1 if "--settings" in sys.argv else 0)
im = Image.open(name).convert("RGB")
sx, sy = im.width // 160, im.height // 212
px = [[im.getpixel((x * sx, y * sy)) for x in range(160)] for y in range(212)]
lit = [[sum(p) >= 60 for p in row] for row in px]
want = S.title_screen(t)
first = next(i for i, line in enumerate(want) if line.strip())
top = next(y for y in range(212) if any(lit[y])) - first
bad, seen = 0, {}
shade = [""] * S.T_TOP + ["%X" % s if s else "" for s in S.title_line_shades(t.page)] + [""] * len(want)
for i, line in enumerate(want):
    got = "".join("#" if b else " " for b in lit[top + i])
    if got != "".join("#" if c != " " else " " for c in line):
        bad += 1
        if bad <= 5:
            print("line %3d\n  got  %s\n  want %s" % (i, got.replace(" ", "."), line.replace(" ", ".")))
    for x, c in enumerate(line):
        if c != " " and lit[top + i][x]:
            v = S.COLOURS[c] & 0xF0 | int(shade[i], 16) if shade[i] else S.COLOURS[c]
            seen.setdefault("$%02X" % v, set()).add(px[top + i][x])
rest = sum(any(row) for row in lit[top + len(want):])
print("%s: the picture starts at line %d; %d of %d lines differ from the model; %d lit lines after it"
      % ("the settings" if t.page else "the title", top, bad, len(want), rest))
one = all(len(v) == 1 for v in seen.values())
apart = len({next(iter(v)) for v in seen.values()}) == len(seen)
print("colours: %s" % ", ".join("%s #%02x%02x%02x" % ((c,) + next(iter(v))) for c, v in sorted(seen.items())))
if not (one and apart) or rest:
    print("the %d colours are not each its own" % len(seen))
    bad += 1
sys.exit(1 if bad else 0)
