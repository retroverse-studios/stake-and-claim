# The game

Stake & Claim on the lab kit, in the look Michael chose on 2026-12-14: one colour, a detailed picture in every square, and two lines of text under the board.

The whole of the rules runs on the cartridge. You play against the computer at one of three levels, or against a second person with the joystick passed between you.

![The title screen](shots/title.png)

![The menu open on a square](shots/menu.png)

## Play it

```
make          build build/stakeclaim.bin
make run      play it in Stella
make test     play whole games against the model (about ten minutes)
```

Needs `dasm`, Python 3 and, to play, Stella. In Stella the arrow keys are the stick, the space bar is fire and F2 is RESET (on a Mac laptop, hold Fn too).

| Control | What it does |
| --- | --- |
| Stick | Moves the cursor. In the menu, up and down choose and left or right goes back |
| Fire | Opens the menu for the cursor's square. In the menu, does what the bottom line says |
| SELECT | On the title screen, the next player 2 |
| RESET | Back to the title screen, with its choices as they were |
| Left difficulty | B scanlines, A flicker (how the kit draws its picture) |
| TV type | Colour: light on black. Black and white: ink on paper |

## The title screen

The cartridge starts here. Up and down choose a line, left and right change it, and fire starts the game.

| Line | Choices |
| --- | --- |
| PLAYER 2 | PLAIN RIVAL, SHREWD RIVAL, SHARP RIVAL or A PERSON. SELECT steps through them too |
| LAND | 01 to 32. Left from 01 goes round to 32 |

Under the name is a row of the game's own squares: your realm on the left with a solid border, player 2's on the right with a broken one.

## The bar under the board

Between the board and the text is a thin bar. Your squares grow in from the left as a solid line. Player 2's grow in from the right as a dotted line, like the broken border of their squares. Each square is two dots, and the dark between the two lines is land nobody holds. If the game goes to the count, the longer line wins. Both lines are short when a game starts, at one square each.

## A turn

The top line says whose turn it is, that player's food and gold, and the turn's number. The bottom line names the square under the cursor.

Press fire on a square. The menu offers only what you can do there and can pay for, with its price:

| Choice | Where | Costs |
| --- | --- | --- |
| EXPLORE | Land not yet seen, beside land that is | Nothing, and your turn goes on. Once a turn |
| CLAIM | Nobody's land beside yours. Not water | Food |
| FARM, MINE, FORT | A bare square of yours | Gold |
| ATTACK | The other player's square beside yours | Gold |
| END TURN | Anywhere | Nothing |
| BACK | Anywhere | Not a move |

You get one action a turn.

## Player 2

As a game starts the bottom line says who player 2 is and which land this is, for example `RIVAL SHREWD  LAND 07`, until you touch the stick.

| Title screen | Player 2 |
| --- | --- |
| PLAIN RIVAL | The computer at its easiest: more chance in what it picks, and less push towards you |
| SHREWD RIVAL | The computer, middling. This is what the cartridge starts with |
| SHARP RIVAL | The computer at its best. It guards its home's edges, and saves up to take yours |
| A PERSON | A second person. After each turn the cursor goes to the other home and the stick is theirs |

The computer thinks for about two thirds of a second, or a little over a second when it explores first. When it has moved, the bottom line says what it did, until you touch the stick or the button: `P2 CLAIMED  LAND AT F2`, `P2 BUILT    FORT AT G3`, `P2 SEIZED   LAND AT B5`, `P2 EXPLORED` or `P2 WAITED`. If it moved on a square you can see, the cursor jumps there too. If you cannot see the square, the line says what and not where (`P2 CLAIMED  OUT OF SIGHT`), and the cursor stays put. It does not look ahead. It gives every move open to it a score and makes the best. It uses only what its own realm has seen and the two stores, and it pays the same prices you do.

Against the computer each side sees only its own part of the land. With two people both see the same.

When the computer takes one of your squares you hear a low buzz instead of the tap.

## The lands

The cartridge holds 32 lands, chosen by number on the title screen. Each is the model's land for one number, so the bottom half is the top half turned round and neither side starts better off. Land 1 is the one the look tests drew. RESET goes back to the title with the same land and player 2, so you can play a land again or try it against another rival.

Everything costs more as a realm grows. A square is dearer to take if it is wood, has a fort, is the home, or has its owner's squares beside it. A square with its owner's fort beside it cannot be taken at all while the fort stands, so take the fort first; ATTACK is not offered on such a square. A square taken by force cannot be taken straight back. `../model/README.md` has every number.

Take the other home and you win at once. Otherwise the game ends after 40 turns each: more squares wins, and if those are level, more in store.

## What is not here yet

- **More than one action a turn.** The model showed two and four actions do not play well yet.
- **Sound** beyond a tap and a buzz, and anything to mark the end of the game but the words.

## How it is made

| File | What |
| --- | --- |
| `src/main.asm` | The cartridge's layout and variables |
| `src/rooms/title.inc` | The title screen |
| `src/rooms/board.inc` | The picture, the cursor, the stick and the menu |
| `src/rooms/rules.inc` | The rules: what the menu may offer, and what each choice does |
| `src/rooms/rival.inc` | The computer's player |
| `tools/rival.py` | The same player in Python, sum for sum, for the test to compare with. Run it for a trial against the model's own players |
| `src/rooms/text.inc` | The two lines of text |
| `src/cart_fixed.inc` | Reading the board, which is in cartridge RAM |
| `tools/gen.py` | Writes the lands, the opening position and every price from the model, so the two cannot drift apart |
| `tests/test_game.py` | Plays the model's games on the cartridge |

The cartridge is 32K of the kit's kind (3E) for now, and most of that is empty: about 6K is used. It would fit 16K with room to grow, which Michael has said is fine. Building it at that size has not been tried.

## What has been checked

`make test` passes, 42 checks, in the kit's cycle-exact 6507. Every move is made on the cartridge with the stick and the button.

- **The title screen.** Its picture is the model's dot for dot. SELECT and the stick step through every choice, and the land goes round from 32 to 01. Fire starts the game that was chosen. RESET in a game comes back with the choices as they were.
- **Two people.** Seven whole games, 571 moves, chosen for both sides by the model's players. Two of them have a player that forts every border square. After every move the cartridge's board, both stores, the turn, the player and each side's count of squares are the model's.
- **Against the computer.** Eight whole games at the three levels, with the model's players as player 1. The computer took 253 turns and made 327 moves, its free explores among them, and each was the move `tools/rival.py` makes with the same dice. A turn took it 42 to 70 frames, 0.8 seconds on average.
- **What the computer did.** After each of its moves the cartridge kept the right note of it, 246 times. The bottom line's words were read after every move of one game and every fifth move of the rest, and were the model's each time.
- **The menu.** 3,163 menus opened in the two-player games alone. Each offered what the model allows on that square and nothing else.
- **The fort's shield.** A position laid out by hand: with 60 gold, ATTACK is not offered on a square beside its owner's fort; the fort is taken; then the square can be.
- **Picture and text.** In one game of each kind the picture is the model's dot for dot after every move, the bar under the board included, and so are both lines of text and every price.
- **The lands.** All 32 are laid out as the model draws them. The games were played on 15 different ones.
- The games ended two ways: a home taken, and squares counted. No game in this run was level on squares, so the count of stores was not reached. Earlier runs on 2026-12-14 reached it (one a draw), and that code has not changed since. A game that ends that way should be put back in the test.
- 85,585 frames, every one 262 lines, with no stray reads or writes.

The buzz when the computer takes a square is not checked by any test.

`python3 tools/rival.py` plays the Python twin against the model's own players on 60 lands each. Its shrewd level does about as well as the model's (55% against its namesake). Its sharp level wins 45% against the model's sharp: the fort it builds beside its home costs it a turn, and against a computer that turn is worth a little more than the fort (with 300 games, 46% against itself without the guard). Its plain level is weaker than the model's plain (37%), because it leaves more to chance.

The atari-2600 checker's emulator ran it too, from the title through turns against the computer. It counts one frame of 260 lines as the cartridge starts (frame 51), and counts the same frame for the look test, so that comes from the kit's start and not from the game.

Michael played the first build on 2026-12-14. It worked, and he found it hard to tell how the game was going. The bar under the board and the line that says what the computer did were added for that. A run from a cartridge on a real console is still to come.
