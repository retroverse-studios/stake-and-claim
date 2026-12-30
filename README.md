# Stake & Claim

A small turn-based strategy game for the **Atari 2600**. Two realms start in opposite corners of one land and grow towards each other. You explore, stake claims, build and fight, one square at a time, against a rival run by the computer or by a second person. The whole land is on one screen. No ARM chip in the cartridge.

**The page:** https://stake-and-claim.retroverse.studio/

**Status, 2026-12-14:** a brief, the rules in Python that can be played at the keyboard, three look tests, and a first build of the game that plays in the browser. The build has all the rules, a computer rival at three levels, a second-player option and 32 lands. It has a title screen, where the rival and the land are chosen, a bar that shows the score, and a line that says what the rival just did. Every price in it is a first guess. Since 2026-12-15 there is a second build of the same game, in [`game-colour/`](game-colour/), on a colour screen with pictures and bars in place of the text. Since later that day the page plays the colour build, and keeps the first build's ROM as a second download.

![The title screen](game-colour/shots/title.png)

## Read

| File | What |
| --- | --- |
| [`MAKING-OF.md`](MAKING-OF.md) | How the game is being made, in order: what was tried, what was turned down and why |
| [How to play](https://stake-and-claim.retroverse.studio/how-to-play.html) | How you win, what a turn is, every price, and a way to start. The file is `site/how-to-play.html` |
| [*Eight Realms*](https://stake-and-claim.retroverse.studio/eight-realms.html) | A book of tactics and strategy from eight simulated games. `site/eight-realms.*` are made by `tools/realm_study.py` and `tools/eightrealms.py` in the [reports](https://github.com/retroverse-studios/reports) repo; do not edit them here |
| [`BRIEF.md`](BRIEF.md) | The idea, what is settled and why, and the open questions |
| [`model/README.md`](model/README.md) | The rules in Python. Play at the keyboard with `python3 model/play.py`. Every price, and what the tournament between computer players found |
| [`game/README.md`](game/README.md) | The cartridge build: how to build and play it, the controls, and what has been checked |
| [`game-colour/README.md`](game-colour/README.md) | The same game on the colour screen: the board in colour, a menu of pictures, and bars for the stores, the price and who is ahead |
| [`look-test/`](look-test/), [`colour-test/`](colour-test/), [`shapes-test/`](shapes-test/), [`letters-test/`](letters-test/), [`lines-test/`](lines-test/), [`hud-test/`](hud-test/) | Six ROMs made to choose a look. The first was chosen. The fourth and fifth, colour with a letter in each square, were made later to look at again. The sixth puts chunky numbers, prices and a menu round the fifth's board in place of text |
| [`kit/KIT.md`](kit/KIT.md) | The lab kit the game is built on, copied in |
| [`tabletop/README.md`](tabletop/README.md) | The game as a board game for two: 3D files, printable boards and counters, and a rule book, all drawn from the game's tables |
| [`extras/README.md`](extras/README.md) | Paper to go with the cartridge: the manual, a quick reference card, an atlas of the 32 lands, a cartridge label and a box front |
| [`PRIOR-ART.md`](PRIOR-ART.md) | The games this one learns from, and their makers |
| [`art/README.md`](art/README.md) | The painting and how it was made |
| [`site/`](site/) | The web page, published to GitHub Pages. `python3 tools/check_page.py` opens it in Chrome with no window and saves a picture |
| [`AI-USE.md`](AI-USE.md) | Which parts generative AI models made, what Michael did, and how the work is checked |

## Related

- [Atari Lab Kit](https://github.com/retroverse-studios/atari-lab-kit): the picture, text and test tools the game is built on.
- [Lot & Block](https://github.com/retroverse-studios/lot-and-block), [Dot & Dash](https://github.com/retroverse-studios/dot-and-dash) and [Last Spur](https://github.com/retroverse-studios/last-spur): sibling cartridges.

## Who made this, and how

I have followed the Atari 2600 scene for years, mostly from the edges, and I am not an expert on this machine. The people credited in [`PRIOR-ART.md`](PRIOR-ART.md) are.

Working with generative AI models lets me make things I could not make on my own. The brief, the other documents, the code, the tests, the web page and the painting here were made by generative AI models under my direction. I chose what the game is, and I check the work by playing it. I do not review the code line by line; automated checks do that job. [`AI-USE.md`](AI-USE.md) says which parts the models made and how the work is checked. [`MAKING-OF.md`](MAKING-OF.md) tells the order it happened in.

## Licence

Code under the MIT licence ([`LICENSE`](LICENSE)). Documents and pictures under CC BY-NC-SA 4.0 ([`LICENSE-DOCS`](LICENSE-DOCS)).
