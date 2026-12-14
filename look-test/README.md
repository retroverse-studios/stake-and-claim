# The look test

The first ROM. It is here to be looked at, and it answers one question from the brief: can the two realms, the land and the buildings be told apart at a glance on a 2600?

It draws the whole board, 8 squares across and 6 down, each square a picture of 12 dots by 10, in one colour. The position is from a game the model played, at turn 16, with a fort added to each realm so that one can be seen. There is a cursor and two lines of text. Nothing here is the game: no turns, no prices, no rival.

![The board, with scanlines](shots/board-scanlines.png)

## Play it

```
make          build build/lookboard.bin
make run      play it in Stella
make test     check it against the model
make shot     save a screenshot beside the ROM
```

Needs `dasm`, Python 3 and, to play, Stella. In Stella, F2 is RESET and F1 is SELECT (on a Mac laptop, hold Fn too). The arrow keys are the stick and the space bar is fire. The difficulty switches are in Stella's menu (Tab, then Options, Game Properties, Console).

| Control | What it does |
| --- | --- |
| Stick | Moves the cursor a square at a time. Hold it to keep moving |
| Fire | Gives the square to the next owner: nobody, you, the rival |
| SELECT | Puts the next thing on the square: plain, hill, wood, water, a farm, a mine, a fort, not yet seen |
| RESET | Puts the sample position back |
| TV type switch | Colour: yellow on black. Black and white: ink on paper |
| Left difficulty switch | B: scanlines. A: flicker |
| Right difficulty switch | B: land you have not seen is hidden. A: everything is shown |

Fire and SELECT are only here so every picture can be tried on any square. The home squares, A6 and H1, do not change.

The top line is the food, gold and turn of the sample game. The bottom line says what is under the cursor.

## What to look at

1. **Whose square is it?** Yours has a solid border and the rival's a broken one. Can you tell them apart without thinking, and from across the room? If not, the choices are a second colour for the rival, or a heavier difference in shape.
2. **The pictures.** Can you tell plain, hill, wood and water apart, and a farm, a mine, a fort and a home? Each is 8 dots by 6, which is small.
3. **Land not yet seen.** It is a field of dots. Does it read as unknown, or as a kind of land?
4. **The cursor.** A ring inside the square's border, blinking. Is it easy to find?
5. **Scanlines or flicker.** As in Lot & Block: scanlines is steady with a dark line under every row of dots, and flicker is solid and flickers.
6. **The size of the board.** 48 squares fill the picture. Is that enough land for a game, and is a square big enough?
7. **A built square hides its land.** A farm on plain and a farm on hill look the same; only the bottom line tells them apart. In the game the land decides what a farm gives. Does that matter?
8. **Two lines of text.** The game has to show food, gold, the turn, the square, and a list of actions with prices in these two lines. Is 24 characters a line going to be enough?

## What changed from the brief

The brief proposed squares of 12 dots by 12. They are 12 by 10. A dot on a television is taller than it is wide, so 12 by 10 comes out square, and six rows of 10 leave the kit's two lines of text where they are.

## How it is made

It is built on the lab kit, copied into [`../kit/`](../kit/). The kit gives the picture of 96 by 80 dots, the text, the frame and the 3E cartridge. This folder adds:

| File | What |
| --- | --- |
| `tools/board.py` | The squares' pictures as text drawings, the sample position (played by `../model/`), and the model the test compares with. `--show` prints every picture, `--board` the board |
| `src/rooms/board.inc` | The room: the cursor, fire and SELECT, drawing squares, the text |
| `src/cart_fixed.inc` | Three small routines that read and write the board and the picture in cartridge RAM |
| `tests/test_look.py` | Walks every square, changes one, and compares the picture and the text with the model |

Twelve dots are a byte and a half of the picture, so squares are drawn two at a time: a pair is three whole bytes. Drawing a pair takes 34 timer ticks at most, so one pair is drawn in each of a frame's two spells with the picture off, and the whole board appears in about a fifth of a second.

A square is one byte, laid out as the game will keep it: the land, what is built, the owner, and whether each realm has seen it. The board is 48 bytes in a RAM bank of the cartridge.

The cartridge is 32K of ROM in the 3E format, with 2K of its RAM in use: 1K for the picture and 48 bytes of another for the board.

## What has been checked

`make test` passes: 33 checks, 1,494 frames, every one 262 lines. One screenshot was taken in the atari-2600 checker's emulator, with scanlines. Nobody has looked at it in Stella, in the browser or on a console.
