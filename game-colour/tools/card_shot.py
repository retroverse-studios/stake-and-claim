"""Screenshots of the report card, from the skill's emulator.

    python3 tools/card_shot.py build/stakecolour.bin shots/card.png

Plays a game in which red ends nearly every turn with nothing done, so the
computer wins in a few minutes of play, then saves the card's two pages side
by side, the menu that leads to them, and the QR code, which it reads.
It runs the emulator twice: once to find the frame the game ends in, and once to stop there and take the pictures. The code's screen must be the same in two
frames running, and the words under the code are read from the picture.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from PIL import Image, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "tools"))
import report       # noqa: E402
import send         # noqa: E402
from make_font import G as FONT       # noqa: E402

CHECK = os.path.expanduser("~/.claude/skills/atari-2600/scripts/check.mjs")


def turns(until):
    """Fire held and the stick right puts the marker on the end of the turn; two taps end it."""
    out = []
    for f in range(80, until, 40):
        out += ["--tap", "fire@%d-%d" % (f, f + 12), "--tap", "right@%d-%d" % (f + 4, f + 7),
                "--tap", "fire@%d-%d" % (f + 16, f + 20), "--tap", "fire@%d-%d" % (f + 26, f + 30)]
    return out


def run(rom, frames, taps, more=()):
    cmd = ["node", CHECK, rom, "--cart", "3E", "--frames", str(frames)] + taps + list(more)
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def read(shot, left=128, top=296):
    """The two lines of words under the code, read from the picture dot by dot: a dot is 4 across and 4 down."""
    grey, out = shot.convert("L"), []
    key = {tuple(rows): c for c, rows in FONT.items()}
    for line in range(2):
        words = ""
        for col in range(24):
            box = lambda i, j: (left + 16 * col + 4 * i, top + 24 * line + 4 * j)       # noqa: E731
            words += key.get(tuple("".join("#" if max(grey.crop((*box(i, j), box(i, j)[0] + 4, box(i, j)[1] + 4)).getdata()) > 99 else "."
                                           for i in range(3)) for j in range(5)), "?")
        out.append(words)
    return tuple(out)


def main():
    rom, out = os.path.abspath(sys.argv[1]), sys.argv[2]
    with tempfile.TemporaryDirectory(dir=os.path.dirname(rom)) as d:
        for ext in (".bin", ".sym"):
            shutil.copy(rom[:-4] + ext, d)
        rom = os.path.join(d, os.path.basename(rom))
        text = run(rom, 14000, turns(14000), ["--watch", "room"])
        left = [int(n) for n in re.findall(r"frame (\d+): room 1 -> 0", text)]
        if not left:
            sys.exit("the game did not end in 14000 frames")
        end = left[0]                           # the frame fire showed the card
        f = 80 + (end - 80) // 40 * 40          # the turn that was being ended then
        taps = turns(f) + ["--tap", "fire@%d-%d" % (f, f + 12), "--tap", "right@%d-%d" % (f + 4, f + 7)]
        if end > f + 14:
            taps += ["--tap", "fire@%d-%d" % (f + 16, f + 20)]
        if end > f + 24:
            sys.exit("the card was reached by a tap this script does not stop at")
        # From the menu: the card (its second page by the stick), back, and the QR code.
        at = lambda n, what: ["--tap", "%s@%d-%d" % (what, end + n, end + n + 4)]           # noqa: E731
        taps += at(80, "fire") + at(180, "right") + at(280, "fire") + at(360, "down") + at(380, "fire")
        text = run(rom, end + 1100, taps, ["--shots", "%d,%d,%d,%d" % (end + 70, end + 170, end + 270, end + 1099)])
        print([line for line in text.splitlines() if "TIMING" in line][0])
        shots = [Image.open(rom[:-4] + "-f%d.png" % (end + n)) for n in (70, 170, 270)]
        a, b = shots[1:3]
        sheet = Image.new("RGB", (a.width * 2 + 16, a.height), (0, 0, 0))
        sheet.paste(a, (0, 0))
        sheet.paste(b, (a.width + 16, 0))
        sheet.save(out)
        shots[0].save(out[:-4] + "-menu.png")
        one, two = (Image.open(rom[:-4] + e).convert("RGB") for e in ("-f%d.png" % (end + 1099), ".png"))
        if ImageChops.difference(one, two).getbbox():
            sys.exit("the code's screen is not the same in two frames running")
        if read(two) != send.WORDS:
            sys.exit(f"the words under the code are {read(two)}")
        two.save(out[:-4] + "-code.png")
        print("saved %s, and -menu and -code beside it: the game ended at frame %d" % (out, end))
        if shutil.which("zbarimg"):         # a QR code reader, if there is one
            link = subprocess.run(["zbarimg", "-q", "--raw", out[:-4] + "-code.png"], capture_output=True, text=True).stdout.strip()
            g, _, land, _ = report.unpack(link.split("#")[-1].split("/")[-1])
            print("the code read: %s\n  a game of %d turns on land %d, %s" % (link, g.turn, land + 1, g.how))
            assert len(g.log) and g.winner == 2

main()
