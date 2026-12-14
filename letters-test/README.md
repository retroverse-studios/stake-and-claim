# The letters look test

The fourth ROM. Michael asked for it on 2026-12-14: colour again, with a single letter in each square and one colour for each player. The game itself stays as it is, in one colour. This only draws the board.

![The board in colour, with letters](shots/board-letters.png)

It is the shapes look test (`../shapes-test/`) with two things changed: the pictures are letters, and the whole square is its owner's colour. The display routine, the cartridge (8K with a Superchip, no ARM chip) and the controls are the same. Nothing flickers.

```
make          build build/lettersboard.bin
make run      play it in Stella
make test     check it against the model
make shot     save a screenshot beside the ROM
```

In Stella the arrow keys are the stick, the space bar is fire, F1 is SELECT and F2 is RESET (on a Mac laptop, hold Fn too). Fire gives the square to the next owner. SELECT puts the next thing on it.

## How to read a square

- **The colour says whose it is.** Blue is yours. Red is the rival's. Land nobody owns is the land's own colour: green plain, brown hill, dark green wood, light blue water.
- **The letter says what is there.**

| Letter | What |
| --- | --- |
| None | Plain |
| H | Hill |
| T | Wood (trees) |
| Ripples | Water |
| F | A farm |
| M | A mine |
| X | A fort |
| A solid block | A home |

## What to look at

1. **Do the letters read?** Each is 4 blocks across and 5 down, and every other line of the square is the letter's, so a letter is striped. The display has time on a line for eight colours or for shapes, and not both (`../colour-test/README.md` has the sums).
2. **Whose square is it?** The whole square is the owner's colour now. Is that plainer than the edges of the shapes test?
3. **What is lost.** A square you own no longer shows its land by colour. A bare square shows it by letter. A built square does not show it at all, and wood under a fort still costs more to take.
4. **Beside the game as it is.** The game has two lines of text under the board. This display has none.

## How it is checked

`make test` plays it in a cycle-exact 6507 and in the atari-2600 checker's emulator: every square's colours, letter and grid are the model's dot for dot, the cursor and both buttons work, and every frame is 262 lines. It passes.

The sample position comes from the game's model, which changed on 2026-12-14 (the free explore). No square in it is unseen now, so the test does not show land not yet seen at the start. Use SELECT to see it.
