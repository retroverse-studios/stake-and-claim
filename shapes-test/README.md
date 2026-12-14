# The shapes look test

The third ROM. It shows the same position as the other two look tests, in colour and with a blocky picture in every square. Michael asked for it on 2026-12-14: the colour test's bands of colour felt too abstract, and he did not want a picture that flickers.

It has a display routine of its own, on an 8K cartridge with a Superchip, the cartridge memory the Keepers games use. It does not use the lab kit, and nothing on the screen flickers.

![The board in colour, with pictures](shots/board-shapes.png)

Nothing here is the game: no turns, no prices, no rival, and no text.

## Play it

```
make          build build/shapesboard.bin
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

- **The top and bottom edges say who owns it.** Blue is yours. Red is the rival's. On land nobody owns they are the land's colour.
- **The colour between says what land it is.** Green is plain, brown is hill, dark green is wood, light blue is water. A home is white.
- **The white picture says what is there.** It is drawn in the black lines between the lines of colour, so every picture looks striped.

| Picture | What |
| --- | --- |
| Two specks | Plain |
| A slope | Hill |
| A tree | Wood |
| Ripples | Water |
| Three bars | A farm |
| An arch | A mine |
| Two towers on a wall | A fort |
| A solid block | A home |
| Nothing, on near-black | Land not yet seen |

A built square keeps its land's colour: a farm on a hill is three bars on brown. The one-colour test could not show that.

The cursor is a box round the square. It is white, then black, so it shows on any colour.

## What to look at

1. **Do the pictures read?** Each is 4 blocks across and 5 down. Can you tell a mine from a fort from a hill without the table?
2. **The stripes.** Half of each square's lines are black. Does it look like a picture on coloured land, or like a blind?
3. **Whose square is it?** The owner's colour is three lines at the top and three at the bottom. Is that enough?
4. **The land's colour.** It shows in four thin bands. Is plain still plainly green and water plainly blue?
5. **Water and your blue.** If they are too close, one of them moves: every colour is in `tools/shapes.py`.
6. **The three tests side by side.** One colour with fine detail, colour in bands, colour with blocky pictures. Which would you rather play for twenty minutes?

## Why it is striped

A line of the 2600 has time to give eight squares a colour each, or to draw shapes, and not both (`../colour-test/README.md` has the sums). So the lines take turns. Lines of colour show the land and the owner. Lines of picture are white blocks on black, drawn with the playfield, which is 40 blocks across: 5 a square, 4 of picture and 1 of grid.

It does not flicker, because every line is drawn on every frame.

## What it means for the game

- **The cartridge.** 8K with a Superchip (F8SC). No ARM chip. This test fits one of the two 4K banks, with 1,278 bytes of it free, and the cartridge is that bank twice. The game would have the second bank for its rules and its rival.
- **Memory.** The console's 128 bytes hold the board (48) and what the display needs (46). The Superchip's 128 hold the pictures' playfield bytes. About 20 bytes are free in the console and none in the Superchip, so the game's own numbers need care, or a bigger kind of cartridge memory.
- **There is no text here.** The game would show numbers and a few symbols, as cartridges of the time did. That is not built.
- **Running on your cartridges.** The Keepers games are built for a Superchip too, so the Harmony, the UnoCart and the Wi-Fi cartridge meet the same kind of cartridge there. This ROM has not been tried on any of them.

## How it is made

| File | What |
| --- | --- |
| `tools/shapes.py` | Every colour and picture, and the model the test compares with. `--show` prints the pictures. The sample position comes from `../look-test/tools/board.py` |
| `src/shapes.asm` | The whole cartridge: the display routine, the cursor, the controls |
| `tests/test_shapes.py` | Runs the controls in the kit's cycle-exact 6507, and compares the checker's screenshots with the model |

A row of squares is 30 TV lines: 6 black lines, when the row's colours are looked up and the cursor is found, and 24 lines counted cycle by cycle with no waiting for the line's end. Six rows are 180 lines of the picture's 192.

The playfield bytes for the pictures take too long to work out while a line is drawn. They are worked out while the picture is off, one row of squares each frame, and kept: 150 bytes, 120 in the Superchip and 30 in the console. A square that changes shows its new picture within a tenth of a second.

## What has been checked

`make test` passes, 20 checks:

- The controls, in the kit's cycle-exact 6507: 412 frames, every one 262 lines, with no stray reads or writes; the bytes kept in the Superchip are the model's, at the start and after every change.
- The picture, in the atari-2600 checker's emulator: every dot of every line of all 48 squares and the grid is the model's; the cursor's box is whole and sits on its square in all eight columns; it blinks; a square changed with fire shows its new owner.

Nobody has looked at it in Stella, in the browser or on a console. The display is timed to the cycle, and one emulator agreeing does not prove a real console will: that needs the Harmony cartridge.
