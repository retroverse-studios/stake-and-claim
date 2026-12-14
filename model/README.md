# The model

Stake & Claim's rules in Python, with the computer's players, so the game can be played and its numbers tried before any cartridge exists. Every number here is a first guess.

## Play it

```
python3 play.py                    you against the shrewd rival
python3 play.py --rival sharp      plain, shrewd or sharp
python3 play.py --actions 2        1, 2 or 4 actions a turn
python3 play.py --two              two people, one keyboard
python3 play.py --seed 7           the land numbered 7
```

Run it in a terminal window of at least 80 by 30 characters. It needs Python 3 and nothing else.

| Key | What it does |
| --- | --- |
| Arrow keys | Move the cursor |
| Space or Enter | The fire button. Opens a list of what can be done on the square, with the price of each |
| Up, down, then Space | Choose from the list. Any other key closes it |
| Q | Leave |

You are `[ ]`, in the bottom left. The rival is `: :`, in the top right. `····` is land you have not seen.

## The rules as they stand

**The land.** 8 squares by 6. Plain, hill, wood and water. It is drawn from a number, and the bottom half is the top half turned round, so both realms start with the same land. Each realm starts with its home square and sees the squares beside it.

**A turn.** Food and gold come in first: 2 of each from the home, 1 food from a farm (2 on plain), 1 gold from a mine (2 on hill). Then you take your actions. A realm holds at most 99 of each.

**The start.** Each realm starts with 3 food. The realm that moves first gets no income in its first turn, and the realm that moves second starts with 2 gold. Without this the first seat won over 60% of games between equal players (see "Is it balanced?").

| Action | Where | Price |
| --- | --- | --- |
| Explore | An unseen square beside a seen one. Shows it and the eight squares round it | Free, and it does not use up the turn. Once a turn |
| Stake a claim | A seen, empty square beside one of yours. Not water. Shows the squares beside it | 2 food |
| Build a farm or mine | A square of yours with nothing on it | 3 gold |
| Build a fort | The same | 4 gold |
| Attack | A rival square beside one of yours | 4 gold, and more as below |
| End turn | | Free |

**A bigger realm pays more.** Every price rises by 1 for each three squares the realm owns. This was added after the first trial, where both realms filled their stores to 99 and had nothing to weigh.

**What makes a square dear to take.** Wood, 2 more. A fort, 6 more. Each square beside it that its owner also holds, 3 more. The home square, 14 more. So a line of squares is stronger than a single one pushed forward.

**A fort shields the squares beside it.** A square with its owner's fort beside it cannot be taken at all while the fort stands. The fort itself can be taken, at its price. So one fort beside a home keeps the home safe until the fort falls. This was added on 2026-12-14, after the balance trials below showed forts were not worth building.

**A taken square.** What stood on it is lost. It cannot be taken back in the other realm's next turn. This was added after the first trial, where two rivals took one square from each other for twenty turns.

**The end.** Take the rival's home and you win. If nobody has when the turns run out (40 each at one action a turn, 32 at two, 24 at four), the realm with more squares wins.

## The computer's players

All of them give each open move a score and take the best. None looks ahead, and none uses land its realm has not seen (`test_model.py` checks that).

| Player | What it is |
| --- | --- |
| plain | Scores moves, with a lot of chance added. For the game |
| shrewd | Takes the best-scoring move. For the game |
| sharp | Presses harder towards your home, guards the edges of its own, forts a square you can afford to take, and saves for your home when it stands beside it. For the game. The cartridge's sharp rival (`../game/tools/rival.py`) also builds one fort beside its home when you come within three steps |
| careless | Any legal move. A test player |
| turtle | Builds and never attacks. A test player |
| rusher | Heads for the enemy and attacks. A test player |

## What the tournament says

`python3 tourney.py` plays every pair on 200 lands, each side once. `--games 100` gave these on 2026-12-14.

**One action a turn.** Games won, as a percentage; the row beat the column.

| | careless | plain | shrewd | sharp | turtle | rusher |
| --- | --- | --- | --- | --- | --- | --- |
| plain | 100 | | 20 | 15 | 99 | 38 |
| shrewd | 100 | 80 | | 36 | 92 | 62 |
| sharp | 100 | 85 | 64 | | 100 | 61 |

- The three rivals are in the right order, and sharp beats the rusher.
- 61% of games end with a home taken and the rest go to the count. The average game is 30 turns of the 40.
- Across all pairings the first realm wins 51%, but see "Is it balanced?" below: with the same player in both seats it wins over 60%.

**Two and four actions a turn do not work yet.**

| | 2 actions: plain | shrewd | sharp | 4 actions: plain | shrewd | sharp |
| --- | --- | --- | --- | --- | --- | --- |
| plain | | 46 | 60 | | 34 | 52 |
| shrewd | 54 | | 73 | 66 | | 66 |
| sharp | 40 | 27 | | 48 | 34 | |

- Almost every game goes to the count: a home is taken in 9% of games at two actions and 2% at four.
- Sharp is the weakest of the three, and plain is nearly as good as shrewd.
- The reason: with several actions, a realm runs out of food and gold before it runs out of actions. The spare actions change little, and nobody saves the gold a home costs. So the extra actions are not yet a real choice.

## Is it balanced?

`python3 balance.py` plays nine players against each other on 150 lands, each from both seats: the five above that score moves, and four with one idea each (grabber: land only; banker: income first; raider: takes the cheapest enemy square; waller: a fort on every border square). About 11,000 games on 2026-12-14 found this.

**What holds up.**

- No one-idea plan wins. Land only wins 7% of its games, income only 16%, forts only 25%, never attacking 32%. The players that mix claiming, building and attacking win 63% to 86%.
- The three rivals rank in order, and the sharp one loses to nobody.
- A realm that is behind can come back: the one behind after turn 10 still wins 32% of games, and after turn 20, 22%.
- Games end both ways: 45% with a home taken, 55% at the count.

**What does not.**

| Problem | The numbers | What it means |
| --- | --- | --- |
| Moving first is worth a lot | With the same player in both seats, the first wins 61% to 65% | Against the computer the person moves first, so this makes the game easier. Between two people it is unfair. It comes from the race for the homes: the first realm takes a home twice as often |
| Forts are hardly worth building | The rivals build a fort in 1% of moves or fewer. The waller, which forts every border square, wins 25% | Defence is weak next to attack. One action of four is close to dead |
| Explore is hardly used | 0% to 5% of moves | A claim already shows the squares beside it, so there is little left to explore |
| Games that go to the count are often not close | Decided by 13 squares at the middle; 23% by 2 or fewer | This is across all nine players. It is closer between equals |

An earlier line in this file said moving first was worth nothing (51%). That figure mixed every pairing together, and strong against weak hides the seat. The fair measure is the same player in both seats.

A tenth player, guard, was added to `balance.py` after these runs, for the fort trials below.

**Tried, for forts, and one thing changed.** Making a fort cheaper (3 gold), stronger (10 more to take), or dearer to attack beside (2 to 4 more for each fort next to a square) changed nothing: a rival that forted its border still won about 30% against the sharp rival. The price of a fort is the turn it takes, and a dearer attack does not buy that back. What worked was the shield rule above. With it, a sharp rival that builds one fort beside its home when the enemy comes near wins 45% to 48% against the plain sharp rival, where before it won 38%, and 57% against the rusher, where before it won 53%. Forting every border square still loses (about 30%), so the fort is a choice for one place and not a plan by itself. The shield rule is now in the rules, and the cartridge's sharp rival guards its home this way.

**Tried, for the first move.** A few more food or gold for the second realm changes little (61% falls to about 57%). Giving the second realm two actions in its first turn brings the four players to 53%, 46%, 43% and 40% for the first seat: closer, and a little too far the other way. Neither was kept.

**What was changed, for the first move.** The first realm gets no income in its first turn, and the second starts with 2 gold. With the same player in both seats the first seat now wins 45% (plain), 47% (shrewd), 49% (sharp) and 54% (rusher).

**What was changed, for Explore.** Michael's idea: explore and still take an action. One explore a turn is free and does not end the turn. In trials a player with the free explore won 54% to 66% against the same player without it, so sight of the land is worth having when it does not cost the turn. The computer's players now explore first each turn when there is something to see, and Explore is about a fifth to a quarter of their moves.

**The whole trial again, with the three changes** (fort's shield, the start, free explore), 150 lands, ten players. The sharp rival still loses to nobody and wins 81% over all. The guard, which is the sharp rival with one fort beside its home, wins 78% and loses only to sharp (42%). One-idea plans still lose: land only 6%, income only 11%, forts everywhere 27%, never attacking 30%. Half the games end with a home taken. The realm behind after turn 10 comes back in 32% of games.

## What this cannot say

- Whether the game is fun. Only a person playing can.
- How long a game takes a person. It counts turns, not minutes.
- How hard each rival is for a person. They are ranked against each other only.

## Files

| File | What |
| --- | --- |
| `game.py` | The rules. Every number is in `RULES` at the top |
| `rivals.py` | The six players. Their weights are in `STYLES` |
| `play.py` | Play at the keyboard |
| `balance.py` | Nine players, and the questions a designer asks: the first move, one plan beating all, unused actions, coming back |
| `tourney.py` | The tournament. `--show sharp shrewd --seed 7` prints one game |
| `test_model.py` | 21 checks. `python3 -m pytest -q` |
