"""Screenshots of the report card, from the skill's emulator.

    python3 tools/card_shot.py build/stakecolour.bin shots/card.png

Plays a game in which red ends nearly every turn with nothing done, so the
computer wins in a few minutes of play, then saves the card's two pages side
by side. It runs the emulator twice: once to find the frame the game ends
in, and once to stop there and take the pictures.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from PIL import Image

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
        taps += ["--tap", "right@%d-%d" % (end + 100, end + 104)]
        text = run(rom, end + 200, taps, ["--shots", str(end + 90)])
        print([line for line in text.splitlines() if "TIMING" in line][0])
        a = Image.open(rom[:-4] + "-f%d.png" % (end + 90))
        b = Image.open(rom[:-4] + ".png")
        sheet = Image.new("RGB", (a.width * 2 + 16, a.height), (0, 0, 0))
        sheet.paste(a, (0, 0))
        sheet.paste(b, (a.width + 16, 0))
        sheet.save(out)
        print("saved %s: the game ended at frame %d" % (out, end))


main()
