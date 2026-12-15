# The game, on the colour screen

Stake & Claim with the screen of the sixth look test ([`../hud-test/`](../hud-test/)): the board in colour, a picture in every square, and bars under it in place of the two lines of text.

The rules, the computer's player and the 32 lands are the files of the one-colour game in [`../game/`](../game/). They are read from there and not copied, so the two builds play the same game. What is new here is the picture and the controls. `../game/` and the web page still hold the one-colour build.

![The title screen](shots/title.png)

![A game after one claim each](shots/after-a-claim.png)

## Play it

```
make          build build/stakecolour.bin
make run      play it in Stella
make test     play whole games against the model (about ten minutes)
make shot     save a screenshot and compare it with the model
```

Needs `dasm`, Python 3 and, to play, Stella. In Stella the arrow keys are the stick, the space bar is fire, F2 is RESET, F3 and F4 are the TV type switch and F5 and F6 the left difficulty switch (on a Mac laptop, hold Fn too).

| Control | What it does |
| --- | --- |
| Stick | Moves the cursor from square to square |
| Fire held, stick left or right | Moves the marker along the menu, to the action before or the next that can be done on the cursor's square |
| Fire tapped | Does the action the marker is under, when the button is let go. A low note if the menu does not show that action here |
| RESET | Back to the title screen |
| Left difficulty | B striped, A filled (every other frame is drawn a line lower; it shimmers on a TV) |
| TV type | Colour, or greys |

## The title screen

The name in big blocks, a row of the game's own squares, and the two choices a game starts with, in the bars where the game keeps its numbers and its menu. There is no second page: both choices fit on this one.

| Control | What it does |
| --- | --- |
| Stick left or right, or SELECT | Who player 2 is. The blue pictures are a sword and 1, 2, 3 for the plain, shrewd and sharp rival, then two people. A white bar marks the choice |
| Stick up or down | The land, 1 to 32, the green number. Held, it goes on |
| Fire | Starts the game |

RESET in the game comes back here with the choices as they were.

## The screen

From the top:

| Lines | What |
| --- | --- |
| 2 | Who is ahead. A bar from the middle, one block for each square more than the other side holds: leftwards in red for player 1, rightwards in blue for player 2. Nothing when the realms are the same size |
| 1 | The turns left, 40 blocks at the start, in the colour of the player whose turn it is |
| 126 | The board, 8 squares by 6 |
| 10 | Food, green, on the left. Gold, yellow, on the right. Your own only: with two people they change with the turn |
| 2 + 2 | The price of the action the marker is under: a dash for each 5, and under the dashes a dot for each 1 more. Under food if it is paid in food, under gold if in gold |
| 10 | The menu: only the actions that can be done on the cursor's square, and paid for, in the colour of the player whose turn it is |
| 1 | The marker, white |

The menu's pictures, left to right: `?` explore, a flag to claim, a fenced field for a farm, works with a chimney for a mine, a tower for a fort, a sword to take a square, `>` to end the turn. A claimed square shows the flag, and a farm, mine or fort shows the menu's picture of it. Each home is a house.

A square is red if it is player 1's and blue if it is player 2's. Under its picture is a bar for the land: green plain, brown hill, dark green wood, light blue water, each at its own height, so the lands can be told apart in black and white.

Land you have not seen is dark. A square of the rival's that you have not seen is a solid blue block: you can see how big the other realm is, and not what is built there.

A square you change flashes for under a second. While the computer thinks the menu is dark. A square the computer changes flashes for two seconds, if you can see the square or it changed hands.

When the game is over the fog lifts, the turns bar takes the winner's colour (white for a draw), and the two numbers are the squares each side holds, in red and blue.

## What has been checked

`make test` plays whole games on the cartridge in the kit's 6507 and holds it to the Python model move by move, as the one-colour game's test does: the board, the stores, the turn, the menu on a square, and each move of the cartridge's own player against the same player written in Python. In the games that look, after every move the bytes the display routine draws from must be the ones `tools/screen.py` works out from the model: the board's four tables and its colours, and the bars' eight.

`make shot` runs the opening in a second emulator and compares its picture with the model, block by block.

On 2026-12-15 both passed. The test: 33 checks, 35,606 frames, every one 262 lines. The title screen's bytes against the model after each push of the stick, in black and white, and filled. Ten whole games on ten lands, four between two people and six against the cartridge's rival at its three levels; the rival made 243 moves, each the Python player's, and took 0.7 to 2.2 seconds a turn. The screen's bytes were compared 160 times. The games ended in all three ways. The screenshots, of the title and of the opening: 0 of 159 lines differ from the model in each, and the colours on them are each their own. That emulator reports one odd frame at start-up (frame 51, 260 lines), as it does for the look tests.

Not checked by a program: the black and white and filled pictures as a TV shows them (their bytes are checked), and the sounds.

That second emulator found a fault the first cannot see. The bars' bytes are in cartridge RAM, and a store to them crossed a page. The 6507 reads the page before on its way, and on this kind of cartridge a read of an address that RAM is written through writes whatever is on the bus. Most of the board's lines came out one colour. The tables were moved into one page, and the build now stops if they ever leave it.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/stake-and-claim/issues) or send a pull request.

## What is not here yet

- Numbers on the bar that shows who is ahead.
- A word for how the game ended. The one-colour game says it in text; here the colours and the two counts say who won.
