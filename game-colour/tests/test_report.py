"""The report's QR code on the cartridge: strange games, its screen, and its time.

    python3 tests/test_report.py [PART...]      (after make; no PART: every part, side by side)

test_colour.py compares the report of every whole game it plays. Here games
of the model that no one would play (moves by chance, a look whenever there
is one to take, nothing done for forty turns) are put into the cartridge's
RAM as its log would have them, and the link, the message and the squares
must be ../tools/report.py's and ../tools/send.py's.
"ways" is the screen itself: in, and out of it at every moment, the stack,
and what the beam draws. "lazy" is the turns that end with nothing done.
Every part measures the longest that each piece of the work took, against
the time it is given.
"""
import multiprocessing
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_colour as T         # noqa: E402  (puts ../tools and the rest on the path)
import report as R              # noqa: E402
import screen as S              # noqa: E402
import send                     # noqa: E402
import game as M                # noqa: E402

PIECES = {"CdWords": ("SL_CODE", "CdNeed", 0), "CdCopy": ("SL_CODE", "CdNeed", 1), "CdWalk": ("SL_CODE", "CdNeed", 5),
          "MsText": ("SL_MESS", "MsNeed", 0), "PkFix": ("SL_MESS", "MsNeed", 1), "PkStep": ("SL_PACK", "PK_TICKS", None)}


def timed(lab):
    """Measure every piece of work from now on. Returns {piece: the most cycles it took}."""
    m, longest, inside, many = lab.m, {}, [], {}
    for name, (slot, _, _) in PIECES.items():
        many.setdefault(lab.sym[name], {})[lab.sym[slot]] = name
    step = m.step

    def profiled():
        at = many.get(m.pc)
        if at and m.e3bank is None and m.e3slice in at:
            inside.append((at[m.e3slice], m.clk, m.sp))
        step()
        while inside and m.sp > inside[-1][2]:
            name, start, _ = inside.pop()
            longest[name] = max(longest.get(name, 0), m.clk - start)
    m.step = profiled
    return longest


def deepest(lab):
    """The stack's lowest place, from now on. (While the picture is drawn the stack pointer is put to other use.)"""
    m, low = lab.m, [255]
    step = m.step

    def watched():
        step()
        if 0x80 < m.sp < low[0]:
            low[0] = m.sp
    m.step = watched
    return low


def finish(lab, r):
    bad, close = [], (0, "")
    for name, took in sorted(lab.longest.items()):
        slot, table, i = PIECES[name]
        ticks = lab.sym[table] if i is None else lab.rom[lab.sym[slot] * 2048 + (lab.sym[table] & 0x7FF) + i]
        # Each piece is begun with this many whole ticks left, and the loop round it needs some 60 cycles.
        if took > 64 * ticks - 60:
            bad.append(f"{name} {took} cycles of {64 * ticks}")
        close = max(close, (took / (64 * ticks), name))
    r.append((not bad, f"  every piece of the work in its time (the closest, {close[1]}, took {close[0]:.0%} of it) {bad or ''}"))
    r.append((not lab.m.timer_overruns and not lab.bad_frames, f"  {lab.n} frames of 262 lines, and no work past the end of its time {lab.bad_frames[:3] or ''}"))
    return r


def table():
    """A cartridge with a game begun on it, by two people."""
    t = T.Table()
    t.lab.longest = timed(t.lab)
    t.lab.frames(10)
    t.poke("SET", 2)
    t.lab.press(fire=True)
    t.lab.frames(40)
    assert t.z("room") == 1
    return t


def over(t, winner=0x21):
    """The game on the cartridge is over, now."""
    t.poke("WINNER", winner)
    t.poke("MODE", 3)
    t.lab.frames(6)


def to_menu(t):
    t.lab.press(fire=True)
    for _ in range(300):
        if (t.z("room"), t.z("clearing"), t.z("HDIRT"), t.z("CROW"), t.z("DP")) == (0, 0, 0, 0, 16) and t.z("Q", 3) == 4:
            return True
        t.lab.frame()
    return False


def cleared(t):
    """A room takes the first frames to clear its picture, and does not look at the controls till then. -> how many."""
    for n in range(60):
        if not t.z("clearing"):
            return n
        t.lab.frame()
    return 99


# ---------------------------------------------------------------- the parts

def strange(rnd, level, land, fog_off, kind):
    """A game of the model by a player of no sense, and how the cartridge would log it: the two tables, and the last turn."""
    g = R.start(level, land, fog_off)
    looks, moves, last, fresh = [0] * 80, [0] * 80, 0, True
    while g.winner is None:
        p, at = g.player, 2 * g.turn + g.player - 3
        ms = g.moves(p)
        explores = [m for m in ms if m[0] == M.EXPLORE]
        others = [m for m in ms if m[0] not in (M.EXPLORE, M.PASS)]
        if fresh:
            looks[at] = 0x80 if all(all(row) for row in g.seen[p]) else 0x40
        if explores and fresh and (kind == "looks" or rnd.random() < .5):
            m = min(explores, key=lambda m: (sum(not g.seen[p][y][x] for y in range(max(0, m[2] - 1), min(M.H, m[2] + 2))
                                                 for x in range(max(0, m[1] - 1), min(M.W, m[1] + 2))), rnd.random()))
            looks[at] = 8 * m[2] + m[1]
        elif kind == "idle" or not others or rnd.random() < .1:
            m = next(m for m in ms if m[0] == M.PASS)
        else:
            quiet = [m for m in others if m[0] != M.ATTACK] or others
            m = rnd.choice(quiet if kind == "looks" else others)
        if m[0] != M.EXPLORE:
            moves[at] = 0 if m[0] == M.PASS else 1 + 48 * (m[0] - M.CLAIM) + 8 * m[2] + m[1]
            last = at + 3
        fresh = m[0] != M.EXPLORE
        g.play(m)
    return g, looks, moves, last


def made(which):
    rnd, t, bads, sizes, ways = random.Random(which), table(), [], [], set()
    lab, ram, at = t.lab, t.lab.m.e3ram[T.RAM_BOARD], t.lab.sym
    for k in range(9):
        level, land, fog_off = rnd.randrange(4), rnd.randrange(32), k == 7
        g, looks, moves, last = strange(rnd, level, land, fog_off, ("looks", "any", "idle")[k % 3])
        want = R.pack(level, land, fog_off, g.log)
        over(t)
        if not to_menu(t):
            bads.append((k, "the menu did not come"))
        ram[at["L_LOOK"]:at["L_LOOK"] + 80] = bytes(looks)
        ram[at["L_MOVE"]:at["L_MOVE"] + 80] = bytes(moves)
        ram[at["V_LAST"]] = last
        t.poke("SET", (level - 2) & 3 | land << 2 | fog_off << 7)
        lab.press("D")
        lab.press(fire=True)
        bad = T.code_wrong(lab, want)
        if bad:
            bads.append((k, level, land, bad))
        sizes.append(len(want) - 1)
        ways.add(g.how)
        lab.press(fire=True)
        lab.frames(30)
        lab.press(reset=True)
        lab.frames(30)
        t.poke("SET", 2)
        lab.press(fire=True)
        lab.frames(40)
    return finish(lab, [(not bads, f"9 games made up here ({which}): each link and code is the one the Python makes, of {min(sizes)} to {max(sizes)} letters {bads[:3] or ''}")])


def ways():
    r, bad, t, most = [], [], table(), 0
    lab, low = t.lab, deepest(t.lab)
    over(t)
    to_menu(t)
    lab.press("D")
    for wait in (0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144):
        for how in (dict(fire=True), dict(stick="L")):
            lab.press(fire=True)
            most = max(most, 6 + cleared(t))
            lab.frames(wait)
            if t.z("room") != 2:
                bad.append((wait, "not the code's screen"))
            lab.press(**how)
            t.page("the menu", S.Title(page=4, opt=1), 1)
            if t.z("WINNER") != 0x21:
                bad.append((wait, how, "the winner was lost"))
    lab.press(fire=True)
    lab.press(fire=True)
    lab.frames(40)
    r.append((t.z("room") == 2 and most < 30, f"the screen clears in {most} frames, and a second tap before that is no harm"))
    lab.press(fire=True)
    t.page("the menu", S.Title(page=4, opt=1), 1)
    r.append((not bad and not t.wrong, f"fire, or the stick to the left, after twelve different waits: the menu each time, with QR CODE still chosen {bad[:3] or ''} {t.wrong[:2] or ''}"))
    for how in ("select", "reset"):
        for wait in (1, 9, 200):
            lab.press(fire=True)
            cleared(t)
            lab.frames(wait)
            lab.press(**{how: True})
            lab.frames(60)
            if (t.z("room"), t.z("Q", 3), t.z("WINNER")) != (0, 0, 0x21):
                bad.append((how, wait, t.z("room"), t.z("Q", 3)))
            lab.press(fire=True)            # another game
            lab.frames(40)
            if t.z("room") != 1 or t.z("WINNER") or t.z("TURN") != 1:
                bad.append((how, wait, "no new game", t.z("room"), t.z("WINNER"), t.z("TURN")))
            over(t)
            to_menu(t)
            lab.press("D")
    r.append((not bad, f"SELECT or RESET there: the title, and START a new game {bad[:3] or ''}"))
    lab.press(select=True)
    lab.frames(60)
    ok = (t.z("room"), t.z("Q", 3)) == (0, 0)
    for page in (1, 0):                 # (SELECT goes on to the settings, and RESET stays on the title)
        lab.press(select=True)
        ok &= t.z("Q", 3) == 1
        for _ in range(2):
            lab.press(reset=True)
            ok &= (t.z("room"), t.z("Q", 3), t.z("MSEL")) == (0, 0, 0)
    lab.press(fire=True)
    lab.frames(40)
    over(t)
    to_menu(t)
    lab.press(reset=True)
    ok &= (t.z("room"), t.z("Q", 3), t.z("MSEL")) == (0, 0, 0)
    r.append((ok, "SELECT on the menu: the title. RESET on the menu or the settings: the title too"))
    lab.press(fire=True)
    lab.frames(40)
    over(t)
    to_menu(t)
    lab.press("D")
    lab.press(fire=True)
    for _ in range(900):
        if t.z("room") == 2 and t.z("QST") == lab.sym["QS_DONE"]:
            break
        lab.frame()
    lab.frames(2)
    end = max(lab.sym["BOARDZP_END"], lab.sym["CODEZP_END"]) & 0xFF
    r.append((low[0] + 1 >= end, f"the stack goes down to ${low[0] + 1:02X}, and the variables end before ${end:02X}"))
    writes = {}
    lab.m.on_tia = lambda line, landing, reg, v, pc: writes.setdefault(line, []).append((landing, reg, v)) if reg in (0x1B, 0x1C) else None
    lab.frame()
    lab.m.on_tia = None
    rows = [w for _, w in sorted(writes.items()) if len(w) == 7]        # (the seventh only lets the sixth show)
    want = send.strips(send.squares(T.letters(lab)))
    drawn = [[v for _, _, v in w[:6]] for w in rows]
    code = [[s[y] for s in want] for y in reversed(range(send.N)) for _ in (0, 1)]
    at = next((i for i in range(len(drawn) - len(code) + 1) if drawn[i:i + len(code)] == code), None)
    lands = {tuple(x for x, _, _ in w) for w in rows[at:at + len(code)]} if at is not None else set()
    r.append((at is not None and len(lands) == 1, f"the beam is given the code's 45 rows, two lines each, every store at one time in its line {sorted(lands)[:2]}"))
    return finish(lab, r)


def lazy():
    """Turns ended with nothing done, in games of all kinds: counted when there was something to do, and only then."""
    r = []
    for seed, land in ((1, 0), (2, 9)):
        t, rnd = T.Table(land), random.Random(seed)
        t.lab.longest = timed(t.lab)
        early = [0, 0]

        def pick(g):
            """Now and then nothing, and else a move by chance; but what leaves nothing in the store when there is one."""
            ms = g.moves(g.player)
            others = [m for m in ms if m[0] not in (M.EXPLORE, M.PASS)]
            forts = [m for m in others if m[0] == M.BUILD_FORT]
            if forts:
                others = forts
            if not others or rnd.random() < .15:
                early[bool(others)] += 1
                return next(m for m in ms if m[0] == M.PASS)
            return rnd.choice(others)
        t.level, t.land = 0, land
        t.start(0, land)
        t.new()
        n = 0
        while t.g.winner is None and n < 60 and not t.wrong:
            t.play(pick(t.g))
            n += 1
            kept, want = list(t.lab.m.e3ram[T.RAM_BOARD][64:80]), [t.g.stats[p][k] for p in (1, 2) for k in M.STATS]
            if kept != want:
                t.say(f"the counts are {kept}, not {want}")
        r.append((not t.wrong and all(early), f"land {land + 1}: {early[1]} turns ended with nothing done that count as idle, and {early[0]} with nothing to do that do not {t.wrong[:3] or ''}"))
        r += finish(t.lab, []) if t.lab.longest else [(not t.lab.m.timer_overruns and not t.lab.bad_frames, f"  {t.lab.n} frames of 262 lines, and no work past the end of its time")]
    return r


PARTS = {**{f"made{n}": (made, n) for n in range(1, 5)}, "ways": (ways,), "lazy": (lazy,)}


def part(name):
    os.nice(10)
    return PARTS[name][0](*PARTS[name][1:])


def main():
    names = sys.argv[1:] or list(PARTS)
    r = []
    with multiprocessing.Pool(min(len(names), int(os.environ.get("WORKERS", 5)))) as pool:
        for x in pool.imap(part, names, 1):
            r += x
            for ok, words in x:
                print("ok  " if ok else "FAIL", words, flush=True)
    bad = sum(not ok for ok, _ in r)
    print(f"{len(r) - bad} of {len(r)} right")
    sys.exit(bad > 0)


if __name__ == "__main__":
    main()
