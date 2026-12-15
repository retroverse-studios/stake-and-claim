"""Stake & Claim: the rules.

Two realms on a board of 8 by 6 squares. A turn is a number of actions.
This file holds the rules and nothing else: no screen, no rival.

Every number that is a guess is in RULES, so it can be changed in one place.
"""

import random

W, H = 8, 6

# Land
PLAIN, HILL, WOOD, WATER = 0, 1, 2, 3
LAND_NAMES = ["plain", "hill", "wood", "water"]

# Buildings
NONE, FARM, MINE, FORT = 0, 1, 2, 3
BUILDING_NAMES = ["nothing", "farm", "mine", "fort"]

# Actions. A move is (action, x, y). PASS ignores x and y.
EXPLORE, CLAIM, BUILD_FARM, BUILD_MINE, BUILD_FORT, ATTACK, PASS = range(7)
ACTION_NAMES = ["Explore", "Stake a claim", "Build a farm", "Build a mine",
                "Build a fort", "Attack", "End turn"]
BUILDS = {BUILD_FARM: FARM, BUILD_MINE: MINE, BUILD_FORT: FORT}

RULES = {
    "start_food": 3,
    "start_gold": 0,
    "first_income": False,   # does the realm that moves first get income in
                             # its first turn? No: moving first is worth that much
    "second_gold": 2,        # and the realm that moves second starts with this more
    "home_food": 2,          # the home square gives this each turn
    "home_gold": 2,
    "farm_good": 2,          # a farm on plain
    "farm_poor": 1,          # a farm anywhere else
    "mine_good": 2,          # a mine on hill
    "mine_poor": 1,
    "claim_base": 2,         # food to claim a square
    "size_per": 3,           # every cost rises by 1 for each this-many
                             # squares the realm owns: growth gets dearer
    "farm_cost": 3,          # gold
    "mine_cost": 3,
    "fort_cost": 4,
    "attack_base": 4,        # gold to take a square...
    "attack_wood": 2,        # ...more if it is wood
    "attack_fort": 6,        # ...more if it has a fort
    "fort_guard": 0,         # ...more for each fort its owner holds beside it:
                             # a fort guards the squares round it
    "fort_shield": True,     # a square beside its owner's fort cannot be taken
                             # at all while the fort stands; the fort itself can
    "fort_free": False,      # building a fort does not use up an action
    "explore_free": True,    # exploring does not use up an action, once a turn
    "attack_home": 14,
    "attack_support": 3,     # ...more for each square beside it that its
                             # owner also holds: a line is stronger than a spur        # ...more if it is the home square
    "store_max": 99,         # the most food or gold a realm can hold
    "turns": {1: 40, 2: 32, 4: 24},   # turns each, by actions a turn
}

NEIGHBOURS = ((0, -1), (1, 0), (0, 1), (-1, 0))


def on_board(x, y):
    return 0 <= x < W and 0 <= y < H


def beside(x, y):
    """The squares that share an edge with this one."""
    for dx, dy in NEIGHBOURS:
        if on_board(x + dx, y + dy):
            yield x + dx, y + dy


def around(x, y):
    """The square and the eight round it."""
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if on_board(x + dx, y + dy):
                yield x + dx, y + dy


def square_name(x, y):
    return "ABCDEFGH"[x] + str(y + 1)


def make_land(seed):
    """Land drawn from a number. The top half is drawn and the bottom half
    is the same land turned round, so neither realm starts better off."""
    rng = random.Random(seed)
    homes = {1: (0, H - 1), 2: (W - 1, 0)}
    while True:
        land = [[PLAIN] * W for _ in range(H)]
        for i in range(W * H // 2):
            x, y = i % W, i // W
            t = rng.choices((PLAIN, HILL, WOOD, WATER), (45, 20, 20, 15))[0]
            land[y][x] = t
            land[H - 1 - y][W - 1 - x] = t
        for hx, hy in homes.values():
            land[hy][hx] = PLAIN
            for x, y in beside(hx, hy):
                if land[y][x] == WATER:
                    land[y][x] = PLAIN
        if _joined(land, homes[1], homes[2]):
            return land


def _joined(land, a, b):
    """Is there a way from a to b that does not cross water?"""
    seen, todo = {a}, [a]
    while todo:
        x, y = todo.pop()
        if (x, y) == b:
            return True
        for n in beside(x, y):
            if n not in seen and land[n[1]][n[0]] != WATER:
                seen.add(n)
                todo.append(n)
    return False


class Game:
    def __init__(self, seed=1, actions=1, shared_sight=False, rules=None):
        self.rules = dict(RULES if rules is None else rules)
        self.seed = seed
        self.actions = actions
        self.turn_limit = self.rules["turns"][actions]
        self.land = make_land(seed)
        self.owner = [[0] * W for _ in range(H)]
        self.building = [[NONE] * W for _ in range(H)]
        self.homes = {1: (0, H - 1), 2: (W - 1, 0)}
        one = [[False] * W for _ in range(H)]
        # With two people at one screen, what one realm finds both see.
        two = one if shared_sight else [[False] * W for _ in range(H)]
        self.seen = {1: one, 2: two}
        self.food = {1: self.rules["start_food"], 2: self.rules["start_food"]}
        self.gold = {1: self.rules["start_gold"],
                     2: self.rules["start_gold"] + self.rules["second_gold"]}
        for p, (x, y) in self.homes.items():
            self._take(p, x, y)
        # Squares a realm took by force in its last turn. They cannot be
        # taken back in the enemy's next turn, so a square is not swapped
        # to and fro for ever.
        self.fresh = {1: set(), 2: set()}
        self.turn = 1                 # counts from 1 to turn_limit
        self.player = 1
        self.actions_left = actions
        self.winner = None            # 1, 2, or 0 for a draw
        self.how = ""                 # how the game ended
        self.log = []                 # (turn, player, move) for every move
        self.explored = False         # has the player explored yet this turn?
        # What each realm did, for the report card at the end. See report().
        self.stats = {p: dict.fromkeys(STATS, 0) for p in (1, 2)}
        if self.rules["first_income"]:
            self._income(1)

    # ---- looking at the board

    def is_home(self, x, y):
        return (x, y) in self.homes.values()

    def count(self, p):
        return sum(row.count(p) for row in self.owner)

    def owned(self, p):
        return [(x, y) for y in range(H) for x in range(W)
                if self.owner[y][x] == p]

    def touches(self, p, x, y):
        """Does this square share an edge with one of p's?"""
        return any(self.owner[ny][nx] == p for nx, ny in beside(x, y))

    def income(self, p):
        r = self.rules
        food, gold = r["home_food"], r["home_gold"]
        for x, y in self.owned(p):
            b, t = self.building[y][x], self.land[y][x]
            if b == FARM:
                food += r["farm_good"] if t == PLAIN else r["farm_poor"]
            elif b == MINE:
                gold += r["mine_good"] if t == HILL else r["mine_poor"]
        return food, gold

    def size_tax(self, p):
        """A bigger realm pays more for everything."""
        return self.count(p) // self.rules["size_per"]

    def claim_cost(self, p):
        return self.rules["claim_base"] + self.size_tax(p)

    def build_cost(self, p, action):
        key = ("farm_cost", "mine_cost", "fort_cost")[action - BUILD_FARM]
        return self.rules[key] + self.size_tax(p)

    def attack_cost(self, p, x, y):
        r = self.rules
        cost = r["attack_base"] + self.size_tax(p)
        if self.land[y][x] == WOOD:
            cost += r["attack_wood"]
        if self.building[y][x] == FORT:
            cost += r["attack_fort"]
        if self.is_home(x, y):
            cost += r["attack_home"]
        owner = self.owner[y][x]
        cost += r["attack_support"] * sum(
            1 for nx, ny in beside(x, y) if self.owner[ny][nx] == owner)
        cost += r["fort_guard"] * sum(
            1 for nx, ny in beside(x, y)
            if self.owner[ny][nx] == owner and self.building[ny][nx] == FORT)
        return cost

    def shielded(self, x, y):
        """Is this square kept safe by a fort of its owner's beside it?"""
        if not self.rules["fort_shield"] or self.building[y][x] == FORT:
            return False
        owner = self.owner[y][x]
        return any(self.owner[ny][nx] == owner and self.building[ny][nx] == FORT
                   for nx, ny in beside(x, y))

    def cost(self, p, move):
        """(food, gold) the move costs."""
        action, x, y = move
        if action == CLAIM:
            return self.claim_cost(p), 0
        if action in BUILDS:
            return 0, self.build_cost(p, action)
        if action == ATTACK:
            return 0, self.attack_cost(p, x, y)
        return 0, 0

    def moves_at(self, p, x, y):
        """The moves p can make on this square now, and can pay for."""
        out = []
        seen = self.seen[p][y][x]
        owner = self.owner[y][x]
        if not seen:
            used = self.rules["explore_free"] and self.explored and p == self.player
            if not used and any(self.seen[p][ny][nx] for nx, ny in beside(x, y)):
                out.append((EXPLORE, x, y))
            return out
        if owner == 0:
            if (self.land[y][x] != WATER and self.touches(p, x, y)
                    and self.food[p] >= self.claim_cost(p)):
                out.append((CLAIM, x, y))
        elif owner == p:
            if self.building[y][x] == NONE and not self.is_home(x, y):
                for action in (BUILD_FARM, BUILD_MINE, BUILD_FORT):
                    if self.gold[p] >= self.build_cost(p, action):
                        out.append((action, x, y))
        else:
            if (self.touches(p, x, y) and (x, y) not in self.fresh[owner]
                    and not self.shielded(x, y)
                    and self.gold[p] >= self.attack_cost(p, x, y)):
                out.append((ATTACK, x, y))
        return out

    def moves(self, p=None):
        """Every move open to the player whose turn it is. PASS is last."""
        p = self.player if p is None else p
        out = []
        for y in range(H):
            for x in range(W):
                out.extend(self.moves_at(p, x, y))
        out.append((PASS, 0, 0))
        return out

    # ---- changing the board

    def _take(self, p, x, y):
        self.owner[y][x] = p
        self.seen[p][y][x] = True
        for nx, ny in beside(x, y):
            self.seen[p][ny][nx] = True

    def _income(self, p):
        food, gold = self.income(p)
        top = self.rules["store_max"]
        self.food[p] = min(top, self.food[p] + food)
        self.gold[p] = min(top, self.gold[p] + gold)

    def play(self, move):
        """Make a move for the player whose turn it is."""
        if self.winner is not None:
            raise ValueError("the game is over")
        p = self.player
        action, x, y = move
        if action != PASS and move not in self.moves_at(p, x, y):
            raise ValueError("not a legal move: %r" % (move,))
        self.log.append((self.turn, p, move))
        food, gold = self.cost(p, move)
        self.food[p] -= food
        self.gold[p] -= gold

        st = self.stats[p]
        if action == PASS and (self.food[p] >= self.claim_cost(p)
                               or self.gold[p] >= self.build_cost(p, BUILD_FARM)):
            st["idle"] += 1           # the store could have paid for a claim or a farm
        elif action == BUILD_FARM:
            st["farm"] += 1
            st["farm_rich"] += self.land[y][x] == PLAIN
        elif action == BUILD_MINE:
            st["mine"] += 1
            st["mine_rich"] += self.land[y][x] == HILL
        elif action == ATTACK:
            st["took"] += 1

        if action == EXPLORE:
            for nx, ny in around(x, y):
                self.seen[p][ny][nx] = True
        elif action == CLAIM:
            self._take(p, x, y)
        elif action in BUILDS:
            self.building[y][x] = BUILDS[action]
        elif action == ATTACK:
            if self.is_home(x, y):
                self.owner[y][x] = p
                self.winner, self.how = p, "home taken"
                return
            self.building[y][x] = NONE          # what stood on it is lost
            self._take(p, x, y)
            self.fresh[p].add((x, y))

        if action == PASS:
            self.actions_left = 0
        elif action == EXPLORE and self.rules["explore_free"]:
            self.explored = True
        elif not (action == BUILD_FORT and self.rules["fort_free"]):
            self.actions_left -= 1
        if self.actions_left == 0:
            self._next_player()

    def _next_player(self):
        # The turn that is ending: was there a look round, or one left untaken?
        p = self.player
        if self.explored:
            self.stats[p]["look"] += 1
        elif not all(all(row) for row in self.seen[p]):
            self.stats[p]["miss"] += 1
        if self.player == 2:
            if self.turn == self.turn_limit:
                self._count_up()
                return
            self.turn += 1
        self.player = 3 - self.player
        self.actions_left = self.actions
        self.fresh[self.player] = set()
        self.explored = False
        self._income(self.player)

    def _count_up(self):
        a, b = self.count(1), self.count(2)
        self.how = "squares counted"
        if a == b:
            a, b = self.food[1] + self.gold[1], self.food[2] + self.gold[2]
            self.how = "stores counted"
        self.winner = 1 if a > b else 2 if b > a else 0


# ---- the report card

STATS = ["look", "miss", "idle", "took", "farm", "farm_rich", "mine", "mine_rich"]
TIPS = ["WELL PLAYED", "TRY AGAIN", "NEVER IDLE", "LOOK AROUND", "BUILD FORTS", "FARM PLAINS",
        "MINE HILLS", "SPEND GOLD", "MORE MINES"]
TIP_IDLE = 3            # turns thrown away
TIP_MISS = 5            # looks not taken, when they are more than the looks taken
TIP_LOST = 3            # squares lost by force, over those taken
TIP_POOR = 3            # farms off the plain, or mines off the hill
TIP_HOARD = 20          # gold left in store
TIP_GLUT = 40           # food left in store: too many farms


def report(game, p):
    """A realm's report card when the game is over: what it did, and one
    thing to try next time, the first of these that fits. The cartridge
    shows the same."""
    st = game.stats[p]
    lost = game.stats[3 - p]["took"]
    food, gold = game.income(p)
    if st["idle"] >= TIP_IDLE:
        tip = "NEVER IDLE"
    elif st["miss"] >= TIP_MISS and st["miss"] > st["look"]:
        tip = "LOOK AROUND"
    elif lost >= st["took"] + TIP_LOST:
        tip = "BUILD FORTS"
    elif st["farm"] - st["farm_rich"] >= TIP_POOR:
        tip = "FARM PLAINS"
    elif st["mine"] - st["mine_rich"] >= TIP_POOR:
        tip = "MINE HILLS"
    elif game.gold[p] >= TIP_HOARD:
        tip = "SPEND GOLD"
    elif game.food[p] >= TIP_GLUT:
        tip = "MORE MINES"
    else:
        tip = "WELL PLAYED" if game.winner == p else "TRY AGAIN"
    return dict(won=game.winner == p, draw=game.winner == 0, how=game.how,
                looked=st["look"], chances=st["look"] + st["miss"], idle=st["idle"],
                rich=st["farm_rich"] + st["mine_rich"], sites=st["farm"] + st["mine"],
                squares=game.count(p), lost=lost, food=game.food[p], gold=game.gold[p],
                food_in=food, gold_in=gold, tip=tip)


# ---- a picture in text, for watching games

LAND_CHARS = ".^*~"
BUILDING_CHARS = " FMX"


def cell_text(game, x, y, viewer=None):
    """Four characters for a square. viewer=None shows everything."""
    if viewer and not game.seen[viewer][y][x]:
        return "····"
    owner = game.owner[y][x]
    left, right = {0: "  ", 1: "[]", 2: "::"}[owner]
    inside = "H" if game.is_home(x, y) else BUILDING_CHARS[game.building[y][x]]
    return left + LAND_CHARS[game.land[y][x]] + inside + right


def board_text(game, viewer=None):
    lines = ["   " + "".join("  %s  " % c for c in "ABCDEFGH")]
    for y in range(H):
        lines.append(" %d " % (y + 1) + " ".join(cell_text(game, x, y, viewer)
                                                for x in range(W)))
    lines.append("")
    for p, name in ((1, "[] you  "), (2, ":: rival")):
        f, g = game.income(p)
        lines.append(" %s  squares %2d  food %2d (+%d)  gold %2d (+%d)" % (
            name, game.count(p), game.food[p], f, game.gold[p], g))
    return "\n".join(lines)


def move_text(game, move):
    action, x, y = move
    if action == PASS:
        return "ended the turn"
    words = ["explored round", "staked a claim on", "built a farm on",
             "built a mine on", "built a fort on", "attacked"][action]
    return "%s %s" % (words, square_name(x, y))
