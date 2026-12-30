# The game, on the colour screen

Stake & Claim with the screen of the sixth look test ([`../hud-test/`](../hud-test/)): the board in colour, a picture in every square, and bars under it in place of the two lines of text.

The rules, the computer's player and the 32 lands are the files of the one-colour game in [`../game/`](../game/). They are read from there and not copied, so the two builds play the same game. What is new here is the picture and the controls. Since 2026-12-15 this is the build the web page plays. `../game/` still holds the one-colour build, and the page keeps its ROM as a second download.

![The title screen](shots/title.png)

![A game after one claim each](shots/after-a-claim.png)

## Play it

```
make          build build/stakecolour.bin
make run      play it in Stella
make test     play whole games against the model, side by side (about four minutes)
make shot     save a screenshot and compare it with the model
```

Needs `dasm`, Python 3 and, to play, Stella. In Stella the arrow keys are the stick, the space bar is fire, F2 is RESET, F3 and F4 are the TV type switch and F5 and F6 the left difficulty switch (on a Mac laptop, hold Fn too).

| Control | What it does |
| --- | --- |
| Stick | Moves the cursor from square to square |
| Fire held, stick left or right | Moves the marker along the menu, to the action before or the next that can be done on the cursor's square |
| Fire tapped | Does the action the marker is under, when the button is let go. A low note if the menu does not show that action here |
| Fire tapped on `>`, the end of the turn | Takes two taps. The first makes the marker blink. Moving the cursor or the marker takes it back |
| RESET | Back to the title. From the settings and the pages after a game too |
| Left difficulty | In the game: B striped, A filled (every other frame is drawn a line lower; it shimmers on a TV) |
| TV type | Colour, or greys |

## The title screen and the settings

![The settings](shots/settings.png)

Both pages have a display routine of their own. The name and the settings' heading are playfield blocks, as the board is. The lines under them are small letters drawn with the two player sprites, each shown three times: 48 fine dots in the middle of the screen, the way Last Spur draws its small words. Each line is centred.

**The title.** The name in big blocks, each word shaded from light at the top to dark at the bottom (flat greys in black and white), then START and SETTINGS, and at the bottom one of the game's pictures, in the same blocks the game draws it in, with its word under it in small letters, a new one every two seconds: HOME, EXPLORE, CLAIM, FARM, MINE, FORT, ATTACK, END TURN.

| Control | What it does |
| --- | --- |
| Stick up or down | Chooses START or SETTINGS. The chosen one is white |
| Fire | Starts the game, or opens the settings |
| SELECT | Opens the settings |

**The settings.** Five lines. The chosen line is white and the others dim.

| Line | Choices |
| --- | --- |
| Players | One person, against the computer, or two, with the joystick passed between you |
| Level | EASY, NORMAL or HARD: how well the computer plays. With two people this line is not there |
| Fog | FOG ON: you see only the land your realm has reached. FOG OFF: both sides see the whole land from the start |
| Sound | SOUND ON or SOUND OFF |
| Land | One of 32, by its name |

| Control | What it does |
| --- | --- |
| Stick up or down | Chooses a line |
| Fire held, stick left or right | Changes the chosen line. On the land, held, it goes on. The stick alone does the same |
| Fire tapped, or SELECT | Back to the title |

RESET in the game comes back to the title with the settings as they were.

Striped or filled, and colour or greys, are not on this page. They are the left difficulty and TV type switches, and a setting on the screen could not move a switch. The left difficulty switch does nothing on these two pages: the small letters are not striped.

In the code and the other pages of this repo the three levels are the plain, shrewd and sharp rival.

### The lands

Every land is 48 squares, and each half is the other turned round, so neither side starts better off. The names are after what a land has most of. The numbers are how many squares of each kind it has.

| | Name | Plain | Hill | Wood | Water |
| --- | --- | --- | --- | --- | --- |
| 1 | Highlands | 14 | 22 | 8 | 4 |
| 2 | Groves | 26 | 4 | 12 | 6 |
| 3 | Common | 24 | 10 | 8 | 6 |
| 4 | Ridges | 18 | 18 | 8 | 4 |
| 5 | Meadows | 32 | 4 | 10 | 2 |
| 6 | Fens | 30 | 6 | 4 | 8 |
| 7 | Deepwood | 18 | 8 | 22 | 0 |
| 8 | Prairie | 32 | 6 | 4 | 6 |
| 9 | Downs | 30 | 8 | 4 | 6 |
| 10 | Foothills | 22 | 14 | 8 | 4 |
| 11 | Wildwood | 18 | 10 | 14 | 6 |
| 12 | Ironhills | 18 | 16 | 8 | 6 |
| 13 | Drywood | 28 | 6 | 14 | 0 |
| 14 | Forest | 24 | 4 | 18 | 2 |
| 15 | Thicket | 24 | 4 | 16 | 4 |
| 16 | Lakeland | 24 | 4 | 6 | 14 |
| 17 | Farmland | 30 | 6 | 10 | 2 |
| 18 | Pines | 20 | 6 | 16 | 6 |
| 19 | Timber | 22 | 8 | 14 | 4 |
| 20 | Steppe | 30 | 8 | 8 | 2 |
| 21 | Rivers | 24 | 8 | 6 | 10 |
| 22 | Heartland | 24 | 10 | 10 | 4 |
| 23 | Marshes | 22 | 6 | 8 | 12 |
| 24 | Crags | 22 | 12 | 8 | 6 |
| 25 | Bayou | 20 | 2 | 16 | 10 |
| 26 | Frontier | 22 | 10 | 10 | 6 |
| 27 | Wilds | 16 | 8 | 14 | 10 |
| 28 | Mire | 16 | 8 | 14 | 10 |
| 29 | Pastures | 32 | 6 | 6 | 4 |
| 30 | Fields | 32 | 8 | 6 | 2 |
| 31 | Delta | 22 | 8 | 8 | 10 |
| 32 | Lowlands | 36 | 2 | 6 | 4 |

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

When the game is over the fog lifts, the turns bar takes the winner's colour (white for a draw), and the two numbers are the squares each side holds, in red and blue. A tune plays: four rising notes for the winner, three falling if the computer won, one held note for a draw. Fire brings a menu.

## After a game

| Line | What it does |
| --- | --- |
| REPORT CARD | What each realm did, and one thing to try next time |
| QR CODE | Draws a code for a phone, which opens the whole game on the report page |
| NEW GAME | The title |

Up and down choose a line, and fire does it. Fire on the card or the code comes back to the menu. SELECT or RESET goes to the title.

## The report card

REPORT CARD on the menu shows it, on the title's screen under the name. Each realm has two pages. A push of the stick goes to the next: red's two, then blue's. Fire goes back to the menu.

```
RED LOST          HOME TAKEN
LOOKED 11/15      SQUARES   12
IDLE       0      LOST       3
RICH    2/3       FOOD 47  +7
BUILD FORTS       GOLD  4  +2
```

| Line | What it counts |
| --- | --- |
| LOOKED | Turns with a look round, of the turns that still had something to find |
| IDLE | Turns ended with nothing done, when there was something to do and the store could pay for it |
| RICH | Farms on plain and mines on hill, of all the farms and mines built |
| SQUARES | The squares held at the end |
| LOST | Squares the other realm took by force |
| FOOD, GOLD | What was left in store, and what came in each turn at the end |

The yellow line is one thing to try next time, the first of these that fits:

| It says | When |
| --- | --- |
| NEVER IDLE | You ended 3 or more turns with nothing done, though there was something to do and the store to pay for it |
| LOOK AROUND | You skipped 5 or more looks, and more than you took |
| BUILD FORTS | You lost 3 or more squares over the number you took |
| FARM PLAINS | 3 or more of your farms are off the plain |
| MINE HILLS | 3 or more of your mines are off the hill |
| SPEND GOLD | 20 or more gold was left in your store |
| MORE MINES | 40 or more food was left. Food only pays for claims, so that much means too many farms |
| WELL PLAYED, or TRY AGAIN | None of those |

The rules for the card are in the model, `report()` in [`../model/game.py`](../model/game.py), and the cartridge's card is held to it. The numbers in the "when" column are first guesses, set by looking at what the model's players get. The board keeps eight counts for each realm as the game goes (`BoardStat` in `src/rooms/board.inc`). The card is a third page of the title's room, and its lines are made in a slice of their own (`src/rooms/card.inc`), from letters four dots wide.

There is no way back from the card to the finished board.

## The QR code

The code holds a link to [reports.retroverse.studio](https://reports.retroverse.studio/stake-and-claim/samples.html) and every move of the game: for each turn, the square looked at, and what was done to which square. [`tools/report.py`](tools/report.py) says how. The page plays the game again from the moves, so nothing is left out. The longest game there can be takes 176 letters, and the code has room for 183.

The console works it all out: the letters (`src/rooms/pack.inc`), the message and what corrects it if part of the code cannot be read (`message.inc`), and the 45 by 45 squares (`code.inc`). That takes about five seconds, and the code can be seen to settle. The method is *County Seat*'s, and *Please Go On*'s before it. The link is the only place the game is kept: the cartridge sends nothing anywhere.

## What has been checked

`make test` plays whole games on the cartridge in the kit's 6507 and holds it to the Python model move by move, as the one-colour game's test does: the board, the stores, the turn, the menu on a square, and each move of the cartridge's own player against the same player written in Python. In the games that look, after every move the bytes the display routine draws from must be the ones `tools/screen.py` works out from the model: the board's four tables and its colours, and the bars' eight.

`make shot` runs the opening in a second emulator and compares its picture with the model, block by block.

`tests/test_report.py`, which `make test` runs too, puts 36 games that no one would play into the cartridge (moves by chance, forty turns of nothing) and compares the link, the message and every square of the code with the Python's. It leaves the code's screen at many moments, times each piece of the work, and checks what the beam is sent. `make shot` reads a code from the second emulator's picture with a QR code reader and unpacks the game from it. It also reads the words under the code, dot by dot, and stops if they are not the right ones.

On 2026-12-30 all three passed, with the menu and the code. `test_colour.py`: 46 checks, eleven whole games on eleven lands and one with the stick, and after each the menu, the card's four pages and the code were the model's.

What follows is the run of 2026-12-15, before those were added. 45 checks, 48,318 frames, every one 262 lines. Both pages of the title against the model: each of the eight pictures and words as it comes round, every setting changed with the stick, all 32 names, and black and white. A game started with no fog and no sound: every square seen by both sides, and nothing sent to the sound chip. Twelve whole games on twelve lands, four between two people and eight against the cartridge's rival at its three levels, two of those with no fog; the rival made 304 moves, each the Python player's, and took 0.8 to 2.1 seconds a turn. The screen's bytes were compared 200 times. After each of the twelve games the report card's sixteen counts, the notes of the tune and every byte of the card's four pages were the model's: 60 pages in all, which gave eight of the nine tips (FARM PLAINS did not come up) and two of the three tunes (no game was a draw). The games ended in all three ways. The screenshots, of the title, the settings and the opening: no line differs from the model in any of them, dot for dot on the title's two pages, and the colours on them are each their own. That emulator reports one odd frame at start-up (frame 51, 260 lines), as it does for the look tests.

`make shot` also plays a game through to its end in the second emulator and saves the card's two pages, [`shots/card.png`](shots/card.png), to look at. That picture is not compared with anything.

Not checked by a program: the black and white and filled pictures as a TV shows them (their bytes are checked), and how the sounds and the tune sound (the notes sent to the sound chip are checked).

That second emulator found a fault the first cannot see. The bars' bytes are in cartridge RAM, and a store to them crossed a page. The 6507 reads the page before on its way, and on this kind of cartridge a read of an address that RAM is written through writes whatever is on the bus. Most of the board's lines came out one colour. The tables were moved into one page, and the build now stops if they ever leave it.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/stake-and-claim/issues) or send a pull request.

## What is not here yet

- Numbers on the bar that shows who is ahead.
- A way back from the report card to the finished board.
- Music beyond the tune at the end.
