# The HUD look test

The sixth ROM. Michael asked for it on 2026-12-15. It began with letters, as the fifth test has, and Michael asked for pictures, the same on the board and in the menu. The fifth test (`../lines-test/`) drew a chunky colour board over the kit's two lines of fine text, and the two did not sit well together. County Seat's colour test had met the same thing and replaced its text with bars made of the same blocks as its board ([its notes](https://github.com/retroverse-studios/county-seat/blob/main/colour-test/TECHNIQUE.md)). This test does that for Stake & Claim, with three ideas of Michael's: chunky numbers are fine, a price can be dots and dashes, and a change on the board should flash where it happened, not be named in words. The game itself stays as it is, in one colour.

![The board in colour, with bars in place of text](shots/board-hud.png)

```
make          build build/hudboard.bin
make run      play it in Stella
make test     check it against the model
make shot     save a screenshot and compare it with the model
```

Needs `dasm`, Python 3 and, to play, Stella. `make shot` also needs Node and Python's Pillow. In Stella the arrow keys are the stick, the space bar is fire and F2 is RESET (on a Mac laptop, hold Fn too). SELECT is not used: everything is on the joystick.

| Control | What it does |
| --- | --- |
| Stick | Moves the cursor a square at a time. Hold it to keep moving |
| Fire held, and the stick left or right | Chooses the action before or the next one in the menu. It skips the ones that cannot be done on this square. Let go: nothing is done |
| Fire, tapped | Does the chosen action to the square under the cursor, if it is allowed and the player can pay. A low note means no |
| RESET | Starts again |
| Left difficulty | B: striped, steady. A: filled, which flickers on a TV and looks solid on many monitors. In Stella F5 is A and F6 is B |
| TV type | Colour, or black and white. In Stella F3 is colour and F4 is black and white |

This is not the game. It has enough of the rules to make the numbers move: two players take turns, each turn brings 2 food and 2 gold, and the six actions cost what they cost in the game before the game's extras for size and neighbours. There is no rival and nobody wins.

## How to read the screen

- **The bar along the top** is the turns left, 40 blocks at the start and one fewer each turn. It is red on player 1's turn and blue on player 2's.
- **The board** is the fifth test's. Red pictures are player 1's and blue are player 2's: a small flag for a bare claimed square, a fenced field for a farm, works with a chimney for a mine, a tower for a fort, a house for a home. The house, the works and the tower are County Seat's. The bar under a letter is the land: green plain, brown hill, dark green wood, light blue water.
- **The green number** on the left is the food of the player whose turn it is. **The yellow number** on the right is their gold. Both are lit on every other line, as the board's pictures are.
- **The dots under a number** are the price of the chosen action on the square under the cursor. A dot is 1 and a long dash is 5. They sit under food if the action is paid in food and under gold if in gold, in that number's colour. No dots: it is free.
- **The bottom row** is the menu, in the colour of the player whose turn it is and lit on every other line, as the board's pictures are: claim, farm, mine and fort as the same pictures the board uses for them, then attack (a sword), explore (?) and end the turn (>). A white bar under one of them marks the chosen action. An action that cannot be done on the square under the cursor, or that the player cannot pay for, is left out, so on your own home only > shows.
- **A square that has just changed** flashes three times.

## Striped or filled, colour or black and white

The board's lines take turns between the players, so a picture is lit on every other line: striped. With the left difficulty switch at A, every other frame is drawn one line lower, which lights the lines between. On a TV that shimmers. On a monitor that blends frames it looks solid. The dark lines of the menu and the numbers are lit too, steadily.

![Filled: two frames blended](shots/board-hud-filled.png)

With the TV type switch at black and white, player 1 is bright and player 2 is dim. The lands are four greys, and still told apart by the height of their bars. Food and gold are the same grey, told apart by side.

![Black and white](shots/board-hud-bw.png)

`python3 tools/hud.py --board` prints the sample screen as text.

| Action | Price | Allowed on |
| --- | --- | --- |
| Claim | 2 food | Land that is seen and nobody's |
| Farm, mine | 3 gold | Your own square, not the home |
| Fort | 4 gold | The same |
| Attack | 4 gold, 2 more into a wood, 6 more against a fort | The other player's square, not the home |
| Explore | Free | Land not yet seen |
| End the turn | Free | |

## What to look at

1. **Do the bars and the board look like one screen now?** That is what the test is for.
2. **The numbers.** They are 3 blocks by 5, the size of the board's pictures. Can you read them from where you sit?
3. **Green for food, yellow for gold.** There is no word or picture to say which is which. Is the colour, with the price appearing under the one you pay from, enough?
4. **Dots and dashes.** Choose attack and move the cursor onto a fort, E2 or F2 in the sample: the price is 10, two dashes. On a wood it is 6, a dash and a dot. Is that quicker to read than a number?
5. **The flash.** Is it enough to show where a rival moved, with no line of text?
6. **The menu with gaps.** Each action keeps its place and the ones you cannot do go dark. Is that clearer than a menu that always shows all seven?
7. **What is lost.** Only the stores of the player whose turn it is are shown. The square's name and the words for its land are gone.

## How it is made

It is built on the lab kit in [`../kit/`](../kit/), which gives the frame, the controls and the timing. The kit's own picture and text are not used: `ColKernel` in `src/cart_fixed.inc` draws all 160 lines. The cartridge is the game's kind, 3E, with no ARM chip.

The board is drawn as in the fifth test. The bars are drawn in bands. A band is six playfield bytes, 40 blocks across the whole screen, shown for one to three TV lines. A row of the menu's or the numbers' blocks is two bands of a line: one lit, and one that is dark unless the picture is filled. The playfield is in score mode there, which gives the left half of a line one colour and the right half another for no work, so a band has a colour for each half. That is how food can be green and gold yellow on the same lines. The bands' bytes, line counts and colours are 252 bytes of cartridge RAM beside the board's, and the room rewrites the few that change when a number does.

Score mode's two colours belong to the halves of the screen. So nothing on those lines can cross the middle and keep its colour, and the menu, which does cross it, has the same colour in both halves.

## What has been checked

`make test` passes, 30 checks, in the kit's cycle-exact 6507. The bytes the display routine reads, 512 for the board and 252 for the bars, are the model's at the start; on each of the 48 squares, with the menu stepped seven times there; after fire with each of six actions on every square, the two players taking turns; through 100 ends of turn; and with each of the two switches moved and put back. Every changed square flashed and ended lit. All 17,407 frames are 262 lines.

The kit's 6507 draws no picture. So `make shot` plays the ROM in the atari-2600 checker's emulator and compares one frame with the model: all 159 lines match, colour clock for colour clock, and the nine colours are nine. That emulator reports a single frame of the wrong length at start-up, which the kit's own does not.

The two pictures above come from builds with a switch fixed in place, because that emulator has no switches to move; the filled one is two frames laid over each other. Neither is compared with the model.

The timing of the display routine was worked out on paper and checked in that emulator only. It has not been run in Stella or on a console. The board has one store timed to the cycle, as in the fifth test: a store one cycle out would show as a wrong block at the left of column E.
