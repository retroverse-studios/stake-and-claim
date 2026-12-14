# The colour look test

The second ROM. It shows the same position as the one-colour look test (`../look-test/`), in colour, so the two can be put side by side. It answers one question: is colour with little detail better for this game than detail in one colour?

It does not use the lab kit. It has a display routine of its own, on a plain 4K cartridge with the console's 128 bytes of memory. The board runs the full width of the screen.

![The board in colour](shots/board-colour.png)

Nothing here is the game: no turns, no prices, no rival, and no text.

## Play it

```
make          build build/colourboard.bin
make run      play it in Stella
make test     check it against the model
make shot     save a screenshot beside the ROM
```

Needs `dasm`, Python 3 with Pillow and, to play, Stella. In Stella, F2 is RESET and F1 is SELECT (on a Mac laptop, hold Fn too). The arrow keys are the stick and the space bar is fire.

| Control | What it does |
| --- | --- |
| Stick | Moves the cursor a square at a time. Hold it to keep moving |
| Fire | Gives the square to the next owner: nobody, you, the rival |
| SELECT | Puts the next thing on the square: plain, hill, wood, water, a farm, a mine, a fort, not yet seen |
| RESET | Puts the sample position back |

Fire and SELECT are only here so every picture can be tried on any square. The home squares, A6 and H1, do not change, and fire does nothing to land not yet seen.

## How to read a square

A square is six bands of colour, one above the other.

- **The top and bottom bands say who owns it.** Blue is yours. Red is the rival's. On land nobody owns, they are the land's own colour, so the square is one block.
- **The four bands between say what it is.**

| Thing | Colours |
| --- | --- |
| Plain | Green |
| Hill | Brown, light at the top and dark at the foot |
| Wood | Dark green, in rows |
| Water | Light blue, with waves |
| Farm | Yellow furrows on green |
| Mine | A seam of gold in dark rock |
| Fort | Grey stone |
| Home | White, with the owner's colour above and below |
| Not yet seen | Black, with thin dark grey lines |

The cursor is a box round the square. It is white, then black, so it shows on any colour.

## What to look at

1. **Whose square is it?** Blue above and below, or red. Is that plain at a glance, and from across the room? This was the weak point of the one-colour test.
2. **The land.** Can you tell plain, hill, wood and water apart?
3. **The buildings.** A farm, a mine, a fort and a home are bands of colour, with no shape. Do you know which is which without being told? If not, that is the price of this way of drawing.
4. **Water and your blue.** Water is a light blue and your colour is a darker one. If they are too close, one of them moves: every colour is in one table in `tools/colour.py`.
5. **Land not yet seen.** Nearly black. Does it read as unknown?
6. **The cursor.** Is the box easy to find on every colour?
7. **The left edge.** Column A starts at the very edge of the picture. Some televisions hide the first few dots there.
8. **The two tests side by side.** Which would you rather play for twenty minutes?

## Why bands, and no shapes

The 2600 has one background colour. To give eight squares their own colours, the program changes that colour eight times while the beam crosses the screen, once a square. A line lasts 76 processor cycles, and those eight changes take 52 of them. The 24 left are spent looking up two of the next band's eight colours. Nothing is left to draw a shape as well.

So colour and detail cannot both be had on the same line, by this routine. Three ways round it, none tried:

- Thin lines of white shapes between the bands of colour, as Collateral's chart does. It gives a striped look.
- Shapes drawn with the two player objects, which flicker when a row holds more than a few.
- Fewer, wider squares.

Each change of colour is hidden under a black grid line, which is the playfield drawn in black. The grid is why the changes can be 6 or 7 cycles apart when a square is 6.67 cycles wide: each has a window of 4 dots to land in.

## What it means for the game

- **4K is possible.** This ROM uses 2,013 of its 4,096 bytes. The display routine is about 1,200 of them, because its 25 lines a row are written out one by one. That leaves under 3K for the rules, the rival and everything else.
- **Memory is the tight part.** The board is 48 of the console's 128 bytes and the two bands' colours are 16. The game has about 50 left.
- **There is no text here.** The kit gave two lines of 24 characters. A 4K game would show numbers and a few symbols, as cartridges of the time did: six digits for food, gold and the turn, and a symbol for the action chosen. That is not built.

## How it is made

| File | What |
| --- | --- |
| `tools/colour.py` | Every colour, in one table, and the model the test compares with. The sample position comes from `../look-test/tools/board.py` |
| `src/colour.asm` | The whole cartridge: the display routine, the cursor, the controls |
| `tests/test_colour.py` | Runs the controls in the kit's cycle-exact 6507, and compares the checker's screenshots with the model |

A row of squares is 29 TV lines: 3 black lines, when the first band's colours are looked up and the cursor is found, then 25 lines of colour counted cycle by cycle with no waiting for the line's end, then 1 black line. Six rows are 174 lines of the picture's 192.

## What has been checked

`make test` passes, 20 checks:

- The controls, in the kit's cycle-exact 6507: 428 frames, every one 262 lines, with no stray reads or writes.
- The picture, in the atari-2600 checker's emulator: every dot of every band of all 48 squares and the grid is the model's; the cursor's box is whole and sits on its square in all eight columns; it blinks; a square changed with fire shows its new owner.

Nobody has looked at it in Stella, in the browser or on a console. The colour changes are timed to the cycle, and one emulator agreeing does not prove a real console will: that needs the Harmony cartridge.
