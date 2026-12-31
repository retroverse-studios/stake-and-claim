# How AI was used to make Stake & Claim

Some people in the Atari 2600 scene would rather not play or support games made with AI. This page is here so they can decide with the facts in front of them. It will be updated as the game is built.

## Where the project is

*Stake & Claim* is a brief, the rules written in Python, three look tests, a first build of the game, a second build on a colour screen, a web page where the colour build plays in the browser, and one painting. The build has all the rules, a computer rival at three levels, a second-player option and 32 lands. It has a title screen, where the rival and the land are chosen. The second build, in [`game-colour/`](game-colour/), puts the same rules on a colour screen, with a settings page. The page's How to play is the manual so far.

## What generative AI models did

- **Design.** Drafted the brief ([`BRIEF.md`](BRIEF.md)), the prior-art list, the README and the making-of page. Suggested the name from a short list. Proposed the size of the board, the four actions, every price, and the three rules that were added after the first trials.
- **The rules in Python.** Wrote the model in [`model/`](model/): the rules, a way to play at the keyboard, six computer players, and a tournament that plays them against each other.
- **Code.** Wrote the 6507 assembly of the three look tests and of the game in [`game/`](game/) and [`game-colour/`](game-colour/), and the Python tools that turn the model's lands, prices and pictures into tables for the cartridge.
- **The rival.** Proposed how the computer's player chooses a move, wrote it in assembly, and wrote a second copy in Python for the test to compare with.
- **Tests.** Wrote the tests that play whole games on the cartridge and compare it with the model after every move. Ran the ROMs in two emulators with no window.
- **Pictures in the game.** The pictures in the squares (hill, wood, water, farm, mine, fort, home) were drawn as text by a model.
- **Pictures.** The painting at the top of the web page was made by a generative image model. [`art/README.md`](art/README.md) has the prompt.
- **Sound.** Chose the numbers of the sounds: a tap, a buzz when the rival takes a square, and the three short tunes at the end of a game.
- **The report of a game.** Worked out how to put every move of a game in one link, in [`game-colour/tools/report.py`](game-colour/tools/report.py). The page that opens it is in the [reports](https://github.com/retroverse-studios/reports) repo. Wrote the cartridge's part too: it keeps every move and draws the QR code, with code from this studio's *County Seat*.
- **The report card.** Proposed what the card at the end of a game counts and the one tip it gives, wrote its rules in the Python model, and set the numbers at which each tip appears by looking at what the model's players get.
- **The tabletop set.** Wrote the program ([`tabletop/make.py`](tabletop/make.py)) that draws the board-game version from the game's own tables: the 3D files of the five pieces, a land tile and the board, the printable board, lands and counters, and the rule book, whose text the models also wrote.

- **The printed extras.** Wrote the program ([`extras/make.py`](extras/make.py)) that draws the manual, the quick reference card, the atlas of the 32 lands, the cartridge label and the box front, and wrote their text. The label and box front use the painting. The models also devised the solo rival of the tabletop set, a rule one person follows with a die, and the program that tried it ([`tabletop/solo.py`](tabletop/solo.py)).

- **Site.** Built the web page in [`site/`](site/), and set up its browser player from the one this studio's other games use. The "Open my report" button in the browser player, which takes the same letters from the cartridge's memory, was written with generative AI models too. Its code is in the [reports](https://github.com/retroverse-studios/reports/tree/main/button) repo.
- **The study book.** Wrote [*Eight Realms*](https://stake-and-claim.retroverse.studio/eight-realms.html) and the programs that measure what it says, in the [reports](https://github.com/retroverse-studios/reports) repo. Michael asked for it, and looked at it before it was published.

More than one model may be used as the work goes on.

## What I did

I asked whether the game should be made at all, since I already have a city builder and a set of management games. I chose that it is a game of its own, turn-based, with the whole land on one screen and a rival run by the computer. I chose the name. I asked for levels, for a second player as an option, and for a game of about 20 minutes. I asked for colour to be tried, looked at the three look tests, and chose the one-colour look with text under the board. I said how big the cartridge may be.

I am a long-time watcher of the 2600 scene who makes things with AI. I am not an expert on this machine. The people credited in [`PRIOR-ART.md`](PRIOR-ART.md) are.

## The song

*Stake Beside Stake*, the song on the game's page, is not in the cartridge. Generative AI models wrote its words, from the game's rules and its how-to-play page, and made its music and singing. Michael Borck picked it by ear from three takes. [How the song was made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## The trailer

The trailer at the top of the game's page was made with [Trailerwright](https://github.com/retroverse-studios/trailerwright). The gameplay in it is recorded from the cartridge, played by a program. Generative AI models wrote the narration and made the paintings, the music and the voice. Michael Borck chose the style, watched the first versions of the studio's trailers and asked for changes. [How the trailers are made](https://trailerwright.retroverse.studio/making-trailers.html).

## What AI did not make

The image model and the programs that run it, which other people made. The lab kit under the game is this studio's own, made the same way as this game; its fine picture comes from B3/S23, and both stand on methods the 2600 scene's programmers worked out. The tools the game is built and run with: the [dasm](https://dasm-assembler.github.io/) assembler and the [Stella](https://stella-emu.github.io/) emulator. The emulator that plays the game on the web page, [6502.ts](https://github.com/6502ts/6502.ts) by Christian Speckner. The games this one learns from, credited with their makers in [`PRIOR-ART.md`](PRIOR-ART.md). No code, text, names, maps or artwork is taken from any of them.

## How the work is checked

- I play the builds: in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, early in the build and again when it is finished. I also have an UnoCart and a Wi-Fi cartridge and plan to test on those. So far, I played most of a game of the Python version at the keyboard on 2026-12-14 and it felt good, and I looked at the three look tests and chose between them. I played the first cartridge build the same day. It worked, and I found it hard to tell how the game was going, so a score bar under the board and a line that says what the rival did were added.
- I check the work by playing it. I do not review the code line by line; the automated checks below do that job.
- The Python model has 21 checks of its own, among them that no computer player uses land its realm has not seen. A tournament plays every pair of computer players on a hundred lands or more, and its results changed the rules three times.
- The game is run in a cycle-exact model of the 6507 with a script at the joystick, beside the same rules in Python. Whole games are played, with two people and against the computer at each level. After every move the cartridge must agree with the model on the board, both stores, the turn and the menu. Every move the computer makes must be the move its Python copy makes with the same dice. All 32 lands must be laid out as the model draws them. The title screen's picture and choices, the score bar, and the line that says what the computer did are checked against the model too. Every frame must be 262 TV lines, and no read or write may stray. A fort laid out by hand must keep the square beside it from being taken. There are 42 checks.
- After every game in the colour build's test, the report card's counts, the tune's notes and each of the card's four pages must be the ones the model works out. The card's two pages were also saved as a picture from a second emulator and looked at by the model that wrote them.
- The QR code after each of those games is compared with the one the Python makes: every letter of the link, every byte of the message and every square. So are 36 made-up games no one would play. A QR code reader read one from the second emulator's picture, and the game unpacked from it was the one played.
- The numbers in *Eight Realms* come from more than 100,000 simulated games. The program that makes the book checks what each chapter says against the games, and stops if something is not so.
- The colour build is held to the same model in the same way, and after each move in some of its games the bytes its picture is drawn from are compared with a Python model of the screen. Its opening picture is also compared with that model in a second emulator, which found a fault in how the build wrote to the cartridge's memory that the first emulator cannot show.
- The tabletop set's 3D files are checked by the program that makes them: each must be a closed surface, the right way out. Its prices are read from the model's rules. Pictures of the 3D files and of the PDF pages were looked at by the model that made them. How the pieces fit off a printer is not yet known.
- The printed extras take their pictures, lands and prices from the game's tables, and the prices on the manual's three example boards are worked out by the model's own rules. Pictures of every page were looked at by the model that made them. The label's sizes are those homebrew makers give for a standard cartridge shell; the sheet has not been tried on a shell.
- The solo rival was played by a program against four of the model's players on all 32 lands, 320 games for each pairing at each of three levels. The solo sheet prints the results.
- Each look test has a test of its own that compares its picture with a model.
- The web page was opened in Chrome with no window by a script ([`tools/check_page.py`](tools/check_page.py)), which switched the game on and saved a picture. The picture showed the colour build's title screen running in the page. Nothing was pressed in that check.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/stake-and-claim/issues) or send a pull request.

## The project history

The first commit holds all the work up to 14 December 2026, because the folder was not put under git until then. [`MAKING-OF.md`](MAKING-OF.md) tells what happened before it. The commits carry a co-author line that names the model which helped. Treat the whole of *Stake & Claim* as made with AI help.

More of this kind of work is at [2600.retroverse.studio](https://2600.retroverse.studio/) and [worlds.retroverse.studio](https://worlds.retroverse.studio/), and the way of working is the subject of the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).
