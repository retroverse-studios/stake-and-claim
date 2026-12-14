# Stake & Claim, a brief

A turn-based strategy game for the Atari 2600. Two realms start in opposite corners of one small land and grow towards each other. You explore, stake claims, build and fight, one square at a time, against a rival run by the computer or by a second player. The whole land is on one screen, so you see every move the rival makes. A game takes about 20 minutes.

**Status, 2026-12-14:** this brief and the rules in Python (`model/`), which can be played at the keyboard against three rivals or by two people. The game with one action a turn holds together in trials between the computer's players; with two or four actions it does not yet. Michael played most of a game on 2026-12-14 and said it felt good. There are three look tests, ROMs that draw the board and nothing more: `look-test/`, fine detail in one colour on the lab kit, and `colour-test/`, bands of colour with a display routine of its own on plain 4K. Michael asked for the second on 2026-12-14: he is tiring of one colour, which the lab kit has given many of his games. He found the bands of colour too abstract and did not want flicker, so there is a third, `shapes-test/`: colour with a blocky white picture in every square, striped, on an 8K cartridge with a Superchip. He has said 8K is fine. On 2026-12-14 he chose the first, `look-test/`: its pictures are the least abstract, and it has lines of text under the board for the game's numbers. The game's first build is in `game/`, on the lab kit in that look: the whole of the rules for two people passing one stick, held to the model move by move by its test. It also has the computer rival at three levels (plain, shrewd, sharp), chosen with SELECT, and held to a Python twin move by move. It holds 32 of the model's lands. A title screen chooses the rival and the land by number, and RESET goes back to it. It plays in the browser on the web page (`site/`). Michael played it on 2026-12-14: it worked, and it was hard to tell how the game was going. A bar under the board now shows each side's squares, and the bottom line says what the computer did after each of its moves. He has said a 16K cartridge is fine if it is needed; about 6K is used. There is no spec.

The name is Stake & Claim, chosen 2026-12-13. The land may be called Marchland (a "march" is an old word for a border country); Michael called that name strong, and it is not yet settled.

## What kind of game

It is a small "4X" game. The name is the genre's label for the four things a player does:

| The four | In this game |
| --- | --- |
| Explore | Reveal a hidden square next to one of yours. Free, once a turn, and the turn goes on (2026-12-14) |
| Expand | Stake a claim on a revealed empty square. Costs food |
| Exploit | Build a farm, a mine or a fort on a square you own. Costs gold |
| Exterminate | Attack a rival square next to one of yours. A fort makes it harder, and keeps the squares beside it safe while it stands |

It plays like a board game. You take your turn, then the rival takes theirs. Nothing moves while you think.

## What is settled

Michael settled these on 2026-12-13.

| Choice | Reason |
| --- | --- |
| A game of its own | Lot & Block and the Keepers are about managing. This one is about a rival who plans against you, which none of the others has |
| The name Stake & Claim | It says what you do each turn. Searches on 2026-12-14 found no other game with the name; `PRIOR-ART.md` has the search and the near ones |
| Turn-based, like a board game | Drawing the picture already brings enough timing trouble. Turns also give the machine time to work out the rival's move |
| The whole land on one screen, with no scrolling | So all the action can be seen at once |
| A rival run by the computer | The new thing in this game |
| A second player in place of the computer, if it fits | He asked for it as an option |
| Levels | He asked for easy, normal and hard |
| A game of about 20 minutes | He likes that length |
| No ARM chip | The rule for every cartridge here |
| It is not a copy of any one strategy game | See below |

## The board

Proposed: 8 squares across and 6 down, 48 squares in all. Each square is one piece of land.

- At the start most of the land is hidden. Each realm holds its home square, in opposite corners, and sees the squares beside it.
- A square is hidden, empty, yours or the rival's.
- A square you own can carry one building: a farm (food each turn), a mine (gold each turn) or a fort (harder to take, and the owner's squares beside it cannot be taken while it stands).
- The land under a square matters: proposed are plain, hill, wood and water. A farm does best on plain and a mine on hill. Water cannot be claimed.
- A strip at the bottom shows food, gold, the turn number and whose turn it is.

## A turn

1. Food and gold come in from your farms and mines. This costs no action.
2. You move the cursor to a square and press fire. The game offers the actions that are possible there.
3. When your actions are used up, the rival plays the same way, by the same rules.

Proposed endings: you win by taking the rival's home square. If nobody has done that when the turn counter runs out, the realm with more squares wins. About 40 turns each should give 20 minutes; a person has to play it to find the real number.

## What the model changed

The first trials of the model, on 2026-12-14, added three rules. The full rules and prices are in [`model/README.md`](model/README.md).

| Rule | Why |
| --- | --- |
| A bigger realm pays more for everything | Without it both realms filled their stores and had nothing to weigh |
| A taken square cannot be taken straight back, and what stood on it is lost | Without it two rivals swapped one square for twenty turns |
| A square is dearer to take for each square beside it that its owner holds | Without it nearly every game was a race to the home square, and forts did little |
| One explore a turn is free and does not end the turn (2026-12-14) | Explore was 0% to 5% of moves: a claim already shows the squares beside it. Michael's idea; a player with it won 54% to 66% against one without |
| The first realm gets no income in its first turn, and the second starts with 2 gold (2026-12-14) | Between equal players the first seat won over 60%. Now 45% to 54% |
| A square beside its owner's fort cannot be taken while the fort stands (2026-12-14) | Balance trials showed a fort was not worth the turn it took. Cheaper or stronger forts changed nothing; this did |

## Levels and settings

Michael's first idea was easy with one action a turn, normal with two, hard with four.

A point to weigh: the rival gets the same number of actions as you, so more actions do not make the game harder. They make it faster and give more to think about each turn. So the brief proposes two settings in place of one:

| Setting | Values | What it changes |
| --- | --- | --- |
| Actions a turn | 1, 2 or 4 | The pace. One reads like draughts. Four is a full turn of a big strategy game |
| Rival | Plain, shrewd, sharp | How well the computer plays. This is what makes the game hard |
| Players | One, or two | Computer rival, or a second person |

On the 2600 these can be set the old way, with SELECT and the difficulty switches, which costs almost no cartridge space.

**What the model found (2026-12-14).** One action a turn works: the three rivals rank in the right order, about six games in ten end with a home taken, and the rest go to the count. Two and four actions do not work yet. A realm runs out of food and gold before it runs out of actions, so the spare actions change little, nearly every game goes to the count, and the sharp rival is no better than the plain one. More actions need more income, or a use for an action that costs nothing, before they can be a setting.

## The rival

A rival that looks many moves ahead is too much work for the 6507. What it can do well is rules of thumb: for every move open to it, add up a score (is this square next to the enemy, is it good farm land, is my home in danger, can I afford it) and take the best. There are at most 48 squares and four actions, so the sum is small. Worked out one square a frame, the rival answers in under a second.

- **Plain:** picks among its fair moves with some chance in it. It makes mistakes.
- **Shrewd:** always takes the best-scoring move.
- **Sharp:** the same, and also watches what you are building towards: it forts the border you threaten, builds a fort beside its home when you come within three steps of it, and saves gold for an attack.

The rival does not cheat. It sees only what its own realm has explored and pays what you pay. The same rule is in Collateral.

The Python model will pit the three rivals against each other and against careless and careful test players, so the levels can be set by numbers before any cartridge exists.

## Two players

This is the cheapest thing on the list. A second player uses the code the first player uses, with the other joystick or the same one passed across. It needs no rival code at all.

One thing changes: both players look at the same screen, so hidden land cannot be hidden from only one of them. With two players, a square revealed by either realm is seen by both.

## How it looks

Michael's taste here is fine detail in one colour, as in Keepers: Arcade and Keepers: Island, in place of a few large blocks in many colours.

The 2600 has no high-resolution mode. The fine picture in Lot & Block comes from the lab kit, which draws 96 by 80 dots in one colour from a picture kept in cartridge RAM. Proposed for this game:

- Each square is 12 dots by 10. Eight across and six down is 96 by 60 dots, which fits the kit's picture and leaves its two lines of text. A dot on a television is taller than it is wide, so 12 by 10 looks square. (The first proposal was 12 by 12; the look test changed it.)
- One colour, light on black.
- Who owns a square is shown by its border, since there is one colour: yours has a solid border, the rival's a broken one, empty land has none, and hidden land is a field of dots.
- What is on a square is drawn inside it: the land, and the farm, mine or fort.

Whether the kit can give each row of squares its own colour, or the two realms a colour each, is to be looked at. Shape must carry the meaning either way, for black-and-white sets and for players who cannot tell the colours apart.

## Machine: 4K or more

Michael would like a plain 4K cartridge, because it would be cool, and it is not a requirement.

| Part | Plain 4K, with the console's 128 bytes | 3E cartridge on the lab kit |
| --- | --- | --- |
| The board in memory | Fits. 48 squares at a byte each is 48 of the 128 bytes | Fits easily |
| The rules | Should fit | Fits |
| The rival | Should fit. Three levels of it will press | Fits |
| Two players | Fits. It is nearly free | Fits |
| The fine one-colour picture | Does not fit. The kit's picture needs 1K of cartridge RAM. A 4K game needs a display routine of its own, drawing coarser squares straight from the 48 bytes | Fits. The kit does it today |
| Title, settings, sound | Tight | Fits |

Proposed order:

1. **The rules in Python.** The board, the turn, the three rivals, played at the keyboard and by test players. This settles the numbers and shows whether the game is fun. It needs no decision about the cartridge.
2. **A look test on the lab kit.** One screen of 48 squares with a cursor. This is the quickest way to see it on a 2600, since Lot & Block has done the same work.
3. **The game on the kit**, held to the Python model by `make test`, as Still Life and Collateral are.
4. **A 4K edition, as a challenge**, once the rules are fixed and their size is known. It would have a plainer picture.

The other order, 4K first, is possible. It means writing a new display routine before anything can be seen, and it gives up the detailed look.

## How it differs from the games already here

| Game | What it shares | What is different |
| --- | --- | --- |
| Lot & Block | A cursor on a grid, building on squares | No rival. A town of 64 screens, with no end |
| Keepers | Managing food and money | No rival. A keeper who walks |
| Collateral | Turn-based, a small map, a rival who plays by your rules | One ship that trades. Nothing is owned or fought over |

## It is not someone else's game

Stake & Claim takes a kind of game, the 4X strategy game, and nothing from any one published game: no name, map, picture, sound, text or rule table. [`PRIOR-ART.md`](PRIOR-ART.md) names the games it learns from and their makers.

## Parked ideas

- A tech ladder: three or four things to learn, each opening a building.
- Land drawn fresh from a number each game, as Lot & Block's RANDOM does.
- A third realm.
- A printed map sheet and counters in the box.

## Open questions

1. Is the board 8 by 6? A smaller one is a shorter game.
2. One setting or two: do actions a turn and the rival's skill stay apart, as proposed, or join into easy, normal and hard? The model says more than one action a turn needs rule changes first.
3. Kit first with a 4K edition later, or 4K first?
4. Is the land called Marchland? When and where is it?
5. How is a fight decided: by plain sums or with chance in it? The model uses plain sums: an attack you can pay for always succeeds.
6. Is hidden land wanted at all? Without it, Explore goes and the game is three actions.
7. ~~Does another game already have the name Stake & Claim?~~ Searched 2026-12-14: none found. See `PRIOR-ART.md`.
8. With two players, one joystick passed across or two?

## Next step

Michael plays again and says whether the bar and the rival's line make the game easier to follow, and how the rival feels at each level. Then the open questions above.
