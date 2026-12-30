# How Stake & Claim is being made

*Stake & Claim* is a small turn-based strategy game for the Atari 2600. Two realms start in opposite corners of one screen and grow towards each other. It is not finished. This page tells the story as far as 14 December 2026, and it gets a new entry each time the game changes.

Generative AI models wrote the brief, the code and the tests under my direction. The game did not come from one request. So far it has gone through a conversation about whether to make it at all, a version in Python that I played at the keyboard, hundreds of games between computer players to find rules that hold together, three test cartridges to choose a look, and then a cartridge build that is checked against the Python version move by move.

The models make this possible because I cannot write 6507 assembly, the language the Atari 2600 runs. I still have to decide what the game is, choose between the options, and play it.

[`AI-USE.md`](AI-USE.md) says who did which part.

The git history shows almost none of this. Everything up to 14 December 2026 is in the first commit, because I did not put the folder under git until then. This page was written from the record of the working session, while it was still to hand.

## Should this game exist?

The first thing I asked was not for a game. I asked whether I should make one. I already have a city builder (*Lot & Block*) and five management games (*Keepers*), and I wondered whether a small version of a civilisation-building game would only repeat them.

The answer we reached was that a copy of a famous game was the wrong aim, and that one thing was missing from everything I had made: a rival who plans against you. That became the reason for the game. It takes a kind of game, called "4X" after the four things a player does (explore, expand, exploit, exterminate), and nothing from any one published game.

I also did not know what "4X" meant when it first came up, and asked. The name came from a short list of suggestions. I picked *Stake & Claim* because it says what you do each turn.

## Decisions, and what was turned down

| Question | Turned down | Chosen | Why |
| --- | --- | --- | --- |
| What is it? | A copy of a well-known strategy game | A game of its own in the same genre | Only the rival was new to my games, and a copy is not mine to make |
| Real time or turns? | Everything moving at once | Turns, like a board game | Drawing the picture already brings timing trouble. Turns also give the machine time to think |
| How big is the land? | A scrolling map | One screen, 8 squares by 6 | I wanted to see every move the rival makes |
| What makes it hard? | My first idea: more actions a turn on harder levels | A cleverer rival | The rival gets the same actions as you, so more actions only make the game faster |
| The look | Bands of colour. Colour with chunky pictures | Fine pictures in one colour, with two lines of text | See "Three looks" below |
| Cartridge size | A plain 4K cartridge, which I wanted because it would be cool | A larger cartridge with its own memory. Up to 16K is fine | The fine picture needs memory a 4K cartridge does not have |
| An ARM chip? | Yes | No | The console's own processor does all the work, as in every cartridge here |
| Can the rival cheat? | Seeing the whole land, cheaper prices | It sees only what it has explored and pays what you pay | A rival that cheats is not a rival |

## The game in Python first

Before any cartridge, the rules were written in Python, a language that is quick to change. That version can be played at the keyboard, and it has computer players that can play each other with nobody watching.

The first trials between those players showed the first rules did not make a game. Three rules were added because of what the trials showed.

| What the trial showed | The rule that was added |
| --- | --- |
| Both realms filled their stores to the top and had nothing to weigh | A bigger realm pays more for everything |
| Two rivals took one square from each other for twenty turns | A taken square cannot be taken straight back |
| Nearly every game was a race to the other home, and forts did little | A square costs more to take for each neighbour its owner holds |

Then a tournament: six computer players, three for the game and three only for testing (one careless, one that never attacks, one that only attacks), every pair playing on a hundred lands or more. With one action a turn, the three game rivals ranked in the right order, about six games in ten ended with a home taken, and moving first looked to be worth nothing (the first realm won 51%). A later check showed that figure was wrong; see below.

The tournament also turned down one of my own ideas. I had asked for levels with one, two and four actions a turn. With two or four actions, a realm runs out of food and gold before it runs out of actions, almost every game goes to a count of squares, and the cleverest rival stops being the best. That setting is parked until the rules can support it.

### Is it balanced? A second round of trials

After I had played the cartridge I asked a plain question: is this a balanced game, and can we simulate different strategies to find out? The first trials had only played the computer's own players against each other. This round added players with one idea each (land only, income only, forts only, always attack the cheapest square) and played about 11,000 games.

What held up: no single plan won. Land only, income only and forts only all lost badly, and the players that mix claiming, building and attacking won. A realm that fell behind early still won about a third of the time.

What did not:

| Fault | What the trials showed |
| --- | --- |
| Moving first is worth too much | The same player wins over 60% of games from the first seat. The first trials had said 51%, but that figure mixed strong players against weak ones, which hides the seat |
| Forts were not worth building | The rivals built one in 1% of their moves or fewer |
| Explore is rarely the best move | Claiming a square already shows the squares beside it |

I chose forts first. The plain fixes were tried in the model and none moved the numbers: a cheaper fort, a stronger fort, a fort that makes the squares beside it dearer to take. The real price of a fort is the turn spent building it, and a dearer attack does not buy that turn back. What worked was a new rule: **a square beside its owner's fort cannot be taken while the fort stands.** One fort beside a home now keeps the home safe until the fort falls. A rival that builds that one fort went from winning 38% against one that does not to about 46%: no longer a mistake, and not a winning trick either. Forting every border square still loses, so a fort is a choice for one place.

The rule went into the cartridge, and the sharp rival now builds a fort beside its home when I come within three steps. A check was added that lays out a fort on the cartridge and tries to attack past it.

Then the first move. A few more food or gold for the second realm changed little (61% fell to about 57%), and two actions in its first turn swung things too far the other way. What worked was plainer: the realm that moves first gets no income in its first turn, and the second realm starts with 2 gold. With the same player in both seats the first seat now wins between 45% and 54%.

Then Explore. I asked whether it was worth keeping, and suggested "explore plus another action". The model tried exactly that: one explore a turn is free and the turn goes on. A player with the free explore won 54% to 66% against the same player without it, so seeing the land is worth something once it stops costing a turn. That went in, and the computer's players now look before they act.

The whole trial was run again with all three changes. The result I care about most: the rival that keeps one fort by its home now wins 78% of its games over all, and one-idea plans still lose.

I played most of a game of the Python version at the keyboard and it felt good, which is what the numbers cannot say.

<!-- TODO Michael: one thing you noticed in that first game, if you remember one. -->

## Three looks

The first look test was a cartridge that only drew the board: fine pictures in one colour, using a display routine several of my games share. I said I was getting tired of one colour and asked what else was possible.

So a second test was built, with bands of colour and its own display routine on a plain 4K cartridge. I found it too abstract. One of the options offered next would have used flicker, drawing some things on alternate frames. I turned that down because flicker that looks solid in an emulator may not on a real television.

A third test put a chunky white picture in every coloured square, on an 8K cartridge. With the three side by side I chose the first. Its pictures are the least abstract, and it has two lines of text under the board for the game's numbers. Colour lost to being able to read the game.

Later, with the game playing in one colour, I asked to try colour once more: a single letter in each square and one colour for each player. I said I liked the game as it was and only wanted to see it. That fourth test is the third one with letters for pictures and the whole square in its owner's colour. The letters came out striped and hard to read. I remembered that the colour test for another game of mine, County Seat, read better, and asked for a fifth test drawn that way: red letters for one player and blue for the other on black, with the land as a small coloured bar under each letter.

That board read well, but it sat over the two lines of fine text and the two did not look like one screen. County Seat had dropped its text for bars made of the board's own blocks. I asked for a sixth test that does the same here, and added three ideas: chunky numbers are fine, a price can be dots and dashes, and a rival's move should flash on the board, since finding "D4" on the board from a line of text is work the eye should not have to do.

The sixth test went through several rounds in a day, each after I had looked at it:

- **Letters became pictures.** I read the menu's M as an H, and said that if shapes were coming they should be the same on the board and in the menu. A claimed square is now a flag, a farm a fenced field, a mine a works with a chimney, a fort a tower and the home a house. The last three are County Seat's.
- **The menu shows only what can be done.** I suggested that an action you cannot do on a square should be missing or broken. Now each action keeps its place and the ones you cannot do, or cannot pay for, are dark. A white line under one marks the choice; the line that was also above it went.
- **The menu moved onto the joystick.** Stepping through it with the console's SELECT switch felt clumsy. Now you hold the button and push left or right to choose, let go, and tap the button to do it.
- **The menu took the player's colour**, so a fort in the menu is the colour of the fort it puts on the board.
- **Striped or filled.** The board's pictures are lit on every other TV line. On my monitor the flickering kind of picture looks solid, so I asked for that choice here too, and then for the menu and the numbers to be striped the same way as the board.
- **Black and white.** I asked whether it worked. It did not; now the TV type switch gives greys.

Two things went wrong along the way and were found by the test, not by me. One frame in about 15,000 came out too long, because working out the new menu and redrawing it took more time than one slice of a frame has; the work was split in two. And the first frame after switching on could hang, because a new variable was read before it was set.

The numbers show only the stores of the player whose turn it is, and the words for a square's land are gone.

I said to move the game onto this screen. Before it started I was asked five things, and answered them:

- You see your own food and gold only. With two people the numbers change with the turn.
- The rival's move flashes on the board for a couple of seconds, and the menu is dark while it thinks.
- The score is one bar at the top that grows from the middle, left for one side and right for the other, by how far ahead that side is. I did not think it needed numbers.
- A price is dashes worth five each, with dots under them for what is left over.
- Land I have not seen stays dark, but a square the rival holds there shows as a plain block in its colour. I can see how big the other realm is, and not what is in it.

The new build is in `game-colour/`. It uses the first build's rules, rival and lands as they are, so the two cannot drift apart, and the first build stays until I have played this one. A check in a second emulator found a fault the build's own test could not: most of the board came out in one colour, because of the way the cartridge's extra memory behaves when the processor reads from the half that is meant for writing. The first emulator does not copy that behaviour, so every check there passed.

The look test also changed the design: squares went from 12 dots by 12 to 12 by 10, so the board leaves room for the text.

### Why not fine detail and colour together?

When the title's small words turned out so fine, I asked why the whole board could not be drawn the same way, with sprites and no blocks. The answer, as it was explained to me, is that the first build already does that, and it is the reason that build has one colour.

The 2600 has two sprites, each 8 dots wide. Showing each one three times, and changing its picture between the copies, gives 48 dots: under a third of the screen's width. The shared display routine reaches 96 dots by drawing half the columns on one line and the other half on the next, which is why the first build's board is striped. The processor has 76 steps for each line of the picture and feeding the sprites takes most of them, so there is little time left to change colours. A sprite is also one colour across a line, so a red square beside a blue one cannot both be right.

The playfield is the opposite trade. It is 40 wide blocks across the whole screen, cheap to draw, with time left over to change colour. So the choice was fine pictures in one colour or chunky pictures in colour. The title's small letters can be fine because they sit in the middle 48 dots and each line of them is one colour.

## The cartridge, held to the Python version

The cartridge build has every rule written twice: once in assembly and once in Python. A test plays whole games on the cartridge, in an emulator with no window, and after every move compares the board, the stores and the menus with the Python version. Each frame must also be exactly 262 television lines, or a real set would roll.

It has gone in five steps so far. Each started with me reading what the last one had done, or playing it, and saying to go on.

1. **Two people passing one joystick.** All the rules, and no rival.
2. **The computer rival at three levels.** On the cartridge it gives each possible move a score and takes the best, one square of thinking at a time, and answers in under a second. It has a Python twin, down to the dice, and the test checks that the two choose the same move every time. Trials between the cartridge's rivals and the first Python ones showed the three levels still rank in order.
3. **32 lands and a warning sound.** A low buzz plays when the rival takes one of your squares.
4. **A score bar and the rival's line**, after I played it. See "Playing it" below.
5. **A title screen.** The name in big letters over a row of the game's own squares. It chooses the rival and the land by number, and RESET comes back to it.

The test has 42 checks today. In its last run the computer made 327 moves, each one its twin's, across 85,585 frames, all the right length.

Some of what the building and testing turned up:

- When the rival moved, the cursor jumped to its square, even on land you had not explored. That gave away where it was. The cursor now jumps only to squares you have seen.
- The cartridge started the rival with sight of land it should not have had. The test caught the difference from the Python version.
- Adding the lands made one part of the cartridge 71 bytes too big. The code that lays out a land moved to a part with room.
- One of the two emulators used for checking reports a single short frame at start-up. It comes from the shared display routine. It is written down and not yet fixed.

## Playing it

I check the work by playing it. I do not review the code line by line; the automated checks above do that job.

I played the Python version first, and compared the three look tests.

Then I played the first cartridge build. It worked, and I said it was hard to tell how the game was going. Two things were added for that:

- **A bar under the board.** My squares grow in from the left as a solid line and the rival's from the right as a dotted one. It is the score, readable at a glance.
- **A line that says what the rival did.** After its move the bottom line reads, for example, `P2 CLAIMED  LAND AT F2`. If the move was on land I have not explored, it says what and not where: `P2 CLAIMED  OUT OF SIGHT`.

Running it from a cartridge on a real Atari 2600 is still to come.

## What is still open

Open questions include whether fights should have chance in them, whether hidden land earns its place and whether the land is called Marchland. Every price in the game is a first guess until more games have been played by a person.

## Log

New entries go here, newest last. Each says what changed and why.

| Date | What happened |
| --- | --- |
| 13 Dec 2026 | Asked whether to make the game at all. Chose a game of its own, turn-based, one screen. Named it. Brief written |
| 14 Dec 2026 | Python version and tournament. Three rules added. Two and four actions a turn parked. I played most of a game |
| 14 Dec 2026 | Three look tests. Chose fine detail in one colour with text lines |
| 14 Dec 2026 | Cartridge build: two players, then the rival at three levels, then 32 lands and a buzz. 33 checks pass |
| 14 Dec 2026 | This page started. The folder put under git, and the web page published with the build playing in the browser |
| 14 Dec 2026 | I played the first build: it worked, and it was hard to tell how the game was going. A score bar under the board and a line saying what the rival did were added |
| 14 Dec 2026 | A title screen, which chooses the rival and the land |
| 14 Dec 2026 | I asked whether the rules are balanced. About 11,000 simulated games between nine plans: no one plan wins, but moving first is worth too much, and forts and Explore are little used |
| 14 Dec 2026 | Forts: cheaper and stronger forts changed nothing in trials. New rule: a fort shields the squares beside it. The sharp rival guards its home with one |
| 14 Dec 2026 | The first move evened out (no income in the first realm's first turn, 2 gold for the second). Explore made free once a turn, my suggestion, after trials showed it helped |
| 14 Dec 2026 | Colour tried again: a fourth look test with a letter in each square, then a fifth drawn the way County Seat's colour test is |
| 15 Dec 2026 | A sixth look test: the fifth's board with chunky numbers, price dots and a menu in place of the text. Letters became pictures. Striped or filled, and black and white, on the console's switches |
| 15 Dec 2026 | I said to move the game onto the sixth test's screen. A second build, `game-colour/`, with the first build's rules under it: a bar for who is ahead, prices in dashes and dots, the rival's squares in the fog as plain blocks |
| 15 Dec 2026 | A title screen for the colour build: the name in big blocks, and the rival and the land chosen in the bars under it |
| 15 Dec 2026 | I asked for words on the title: a picture and its word in turn, the players and the rival in words, the 32 lands given names after what they are made of, and one choice to a line, chosen with up and down |
| 15 Dec 2026 | I asked for a settings page: people for the players, EASY, NORMAL and HARD for the rival, the fog and the sound on or off. The title keeps the name, START, SETTINGS and the pictures with their words |
| 15 Dec 2026 | The title felt different from Last Spur's. Its small words became fine sprite letters, drawn the way Last Spur draws its own; the name stays in blocks, and so does the picture that shows with its word, as the game draws it |
| 15 Dec 2026 | I kept ending my turn by mistake while looking round the board for something to do. Ending the turn now takes two taps, and moving the cursor takes the first one back |
| 15 Dec 2026 | I had played the colour build and said to put it on the page in place of the one-colour build. The page and How to play now describe it; the first build's ROM stays as a second download |
| 15 Dec 2026 | I asked which of the game's things would make good 3D prints, and it grew into a tabletop set: the five pieces in blocks straight from the screen, a board, the 32 lands and counters to print, and a rule book. A program draws all of it from the game's tables |
| 15 Dec 2026 | I asked what else would be worth downloading and said yes to all of it: a manual, a quick reference card, an atlas of the 32 lands, a cartridge label and box front, and a way to play the board game alone against a rival run by a die. The die rival was weak when a program first tried it, so it got three levels |
| 15 Dec 2026 | I asked whether the game was complete. The ending was the barest part, so I asked for one a player could learn from: a report card. A tune plays, and fire shows what each realm did (looks taken, idle turns, farms and mines on the right land, squares lost, what was left in store) and one thing to try next time |
| 29 Dec 2026 | A report of each game, to analyse afterwards, on the studio's reports page. A link holds every move, so the page plays the game again. Simulated games first: the cartridge does not make the code yet. That story is in the [`reports` journal](https://github.com/retroverse-studios/reports/blob/main/JOURNAL.md) |
| 29 Dec 2026 | The page looked great to me, so the cartridge now makes the code. After a game there is a menu: report card, QR code, new game. The NEVER IDLE tip had been scolding players who had nothing they could do, and it now asks first |
| 30 Dec 2026 | I was happy with the book, *Eight Realms*, and the cartridge, so both go on the page. A picture taken for the page showed that the words under the code were garbled, though the code was right: half of each word was drawn on top of the other half. That is mended, and a check now reads the words from the picture |

The people who worked out how to make this console do these things are the experts here. I am a long-time watcher who makes things with AI. More of that work is at [2600.retroverse.studio](https://2600.retroverse.studio/), and the method is the subject of the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).
