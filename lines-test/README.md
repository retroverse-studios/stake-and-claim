# The lines look test

The fifth ROM. Michael asked for it on 2026-12-14: one more try at colour with letters, drawn the way County Seat's colour test draws, which he found easier to read than the letters test (`../letters-test/`). The game itself stays as it is, in one colour. This only draws the board.

![The board in colour, with letters](shots/board-lines.png)

```
make          build build/linesboard.bin
make run      play it in Stella
make test     check it against the model
make shot     save a screenshot and compare it with the model
```

Needs `dasm`, Python 3 and, to play, Stella. `make shot` also needs Node and Python's Pillow. In Stella the arrow keys are the stick, the space bar is fire, F1 is SELECT and F2 is RESET (on a Mac laptop, hold Fn too).

| Control | What it does |
| --- | --- |
| Stick | Moves the cursor a square at a time. Hold it to keep moving |
| Fire | Gives the square to the next owner: nobody, player 1, player 2 |
| SELECT | On a square somebody owns: bare, farm, mine, fort. On nobody's: the next land, then not yet seen |
| RESET | Puts the sample position back |

## How to read a square

- **Whose it is.** Player 1 is red and player 2 is blue. Land nobody owns has no letter.
- **What stands on it.** A frame is a bare square that has been claimed. F is a farm, M is a mine, X is a fort. A solid block is a home.
- **What land it is.** The bar under the letter: green is plain, brown is hill, dark green is wood, light blue is water. Each kind of land has its bar at its own height. An owned and built square still shows its land, which the letters test could not do.
- **Land not yet seen.** Nothing at all.
- **The cursor.** A white bar above the square and another below, blinking.

`python3 tools/lines.py --board` prints the sample board as text.

## Why the letters are striped

The 2600's playfield, the blocks the letters are made of, has one colour on a TV line. Red and blue squares sit side by side on the same line. So the lines take turns: one draws player 1's letters in red and the next draws player 2's in blue. Each letter is lit on every other line, on black. Nothing flickers.

The land's four colours get the same treatment: two lines for plain, two for hill, two for wood, two for water. A square lights only the pair that is its own.

## What to look at

1. **Red against blue.** Can you see at a glance where each realm ends?
2. **The letters.** They are 3 blocks by 5. Do F, M and X read? Is the frame right for "claimed, nothing built"?
3. **The land bars.** Can you tell plain from wood, and water from player 2's blue? Every colour is in one table in `tools/lines.py`.
4. **Land nobody owns** is only a bar. Is that enough to plan a claim by?
5. **Against the game as it is.** This keeps the two lines of text under the board, as the game has. It loses the fine pictures.

## How it is made

It is built on the lab kit in [`../kit/`](../kit/), which gives the frame, the controls and the two lines of text. The board's 128 TV lines are drawn by a routine of this cartridge's own, `ColKernel` in `src/cart_fixed.inc`. The cartridge is the game's kind, 3E, with no ARM chip.

The playfield is mirrored and its outer four blocks are left empty, so a line is 32 blocks in the middle of the screen: 4 a square, 3 of letter and 1 dark. Each line stores two playfield bytes for the left half and two for the right. The right half's first store has to land as the left half ends, so it is timed to the cycle. All four bytes come from a table in cartridge RAM: 512 bytes, for 2 players, 4 bytes and 64 rows. When a square changes, the room rewrites that square's 4 bits in 16 of them.

The way of drawing is County Seat's colour test's, which has ten lots across the full width and stores six bytes a line.

## What has been checked

`make test` passes, 20 checks, in the kit's cycle-exact 6507: the 512 bytes the display routine reads are the model's at the start, after walking every square, after fire and SELECT on every square, and with every picture in every column. The text is the model's, and all 5,170 frames are 262 lines.

The kit's 6507 draws no picture. So `make shot` plays the ROM in the atari-2600 checker's emulator and compares one frame with the model: all 126 lines of the board match, colour clock for colour clock, and the seven colours are seven. The same comparison passed with the cursor on each of the two middle columns, where the timed store matters. That emulator reports a single frame of the wrong length at start-up, which the kit's own does not.

The timing of that store was found by trying it in the checker's emulator. It has not been run in Stella or on a console, where a store one cycle out would show as a wrong block in the middle of the board, at the left of column E.
