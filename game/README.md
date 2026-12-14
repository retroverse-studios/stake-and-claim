# The game

Stake & Claim on the lab kit, in the look Michael chose on 2026-12-14: one colour, a detailed picture in every square, and two lines of text under the board.

The whole of the rules runs on the cartridge. You play against the computer at one of three levels, or against a second person with the joystick passed between you.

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
| SELECT | Changes who player 2 is, and starts again on the same land |
| RESET | A new game on another land |
| Left difficulty | B scanlines, A flicker (how the kit draws its picture) |
| TV type | Colour: light on black. Black and white: ink on paper |

## A turn

The top line says whose turn it is, that player's food and gold, and the turn's number. The bottom line names the square under the cursor.

Press fire on a square. The menu offers only what you can do there and can pay for, with its price:

| Choice | Where | Costs |
| --- | --- | --- |
| EXPLORE | Land not yet seen, beside land that is | Nothing |
| CLAIM | Nobody's land beside yours. Not water | Food |
| FARM, MINE, FORT | A bare square of yours | Gold |
| ATTACK | The other player's square beside yours | Gold |
| END TURN | Anywhere | Nothing |
| BACK | Anywhere | Not a move |

You get one action a turn.

## Player 2

As a game starts the bottom line says who player 2 is and which land this is, for example `RIVAL SHREWD  LAND 07`. SELECT steps through:

| Bottom line | Player 2 |
| --- | --- |
| RIVAL SHREWD | The computer, middling. This is what the cartridge starts with |
| RIVAL SHARP | The computer at its best. It guards its home's edges, and saves up to take yours |
| TWO PLAYERS | A second person. After each turn the cursor goes to the other home and the stick is theirs |
| RIVAL PLAIN | The computer at its easiest: more chance in what it picks, and less push towards you |

The computer thinks for about two thirds of a second. If it moved on a square you can see, the cursor jumps there to show you. If you cannot see the square, the cursor stays put and gives nothing away. It does not look ahead. It gives every move open to it a score and makes the best. It uses only what its own realm has seen and the two stores, and it pays the same prices you do.

Against the computer each side sees only its own part of the land. With two people both see the same.

When the computer takes one of your squares you hear a low buzz instead of the tap.

## The lands

The cartridge holds 32 lands. Each is the model's land for one number, so the bottom half is the top half turned round and neither side starts better off. The cartridge starts on land 1, the one the look tests drew. RESET moves on by 1 to 16 lands, by the moment you press it. SELECT keeps the land, so you can try the same one against another rival.

Everything costs more as a realm grows. A square is dearer to take if it is wood, has a fort, is the home, or has its owner's squares beside it. A square taken by force cannot be taken straight back. `../model/README.md` has every number.

Take the other home and you win at once. Otherwise the game ends after 40 turns each: more squares wins, and if those are level, more in store.

## What is not here yet

- **A title screen.** The setting is one line at the bottom of the board for now.
- **Anything to show what the computer just did** beyond the cursor's jump.
- **More than one action a turn.** The model showed two and four actions do not play well yet.
- **A way to choose a land** by its number.
- **Sound** beyond a tap and a buzz, and anything to mark the end of the game but the words.

## How it is made

| File | What |
| --- | --- |
| `src/main.asm` | The cartridge's layout and variables |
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

`make test` passes, 33 checks, in the kit's cycle-exact 6507. Every move is made on the cartridge with the stick and the button, and each game is on the land RESET chose.

- **Two people.** Five whole games, 344 moves, chosen for both sides by the model's players. After every move the cartridge's board, both stores, the turn and the player are the model's.
- **Against the computer.** Eight whole games at the three levels, with the model's players as player 1. The computer made 221 moves, and each was the move `tools/rival.py` makes with the same dice. It took 41 or 42 frames over each, 0.7 seconds.
- **The menu.** 1,352 menus opened in the two-player games alone. Each offered what the model allows on that square and nothing else.
- **Picture and text.** In one game of each kind the picture is the model's dot for dot after every move, and so are both lines of text and every price.
- **The lands.** All 32 are laid out as the model draws them. The games were played on 11 different ones.
- The games ended all three ways: a home taken, squares counted, stores counted.
- 52,147 frames, every one 262 lines, with no stray reads or writes.

The buzz when the computer takes a square is not checked by any test.

`python3 tools/rival.py` plays the Python twin against the model's own players on 60 lands each. Its shrewd and sharp levels do about as well as the model's (55% and 57% against their namesakes). Its plain level is weaker than the model's plain (37%), because it leaves more to chance.

The atari-2600 checker's emulator ran it too, through turns against the computer and a RESET onto another land. It counts one frame of 260 lines as the cartridge starts (frame 51), and counts the same frame for the look test, so that comes from the kit's start and not from the game.

Playing this build against the computer, in Stella and in the browser, is the next step. A run from a cartridge on a real console comes after that.
