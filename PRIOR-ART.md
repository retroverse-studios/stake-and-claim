# Prior art and inspiration

Stake & Claim stands on other people's games. This file names them and says what it learned from each.

**How it borrows.** Ideas and lessons, credited here. No code, text, names, maps, pictures, sounds or rule tables from any other game.

## The strategy games

The game began with a question: should this studio make a small game in the manner of *Civilization*? The answer was to take the kind of game and make one of its own.

| Game | Who and when | What Stake & Claim learned | What it does differently |
| --- | --- | --- | --- |
| **Civilization** | Sid Meier and Bruce Shelley, MicroProse, 1991 | The kind of game: start small on hidden land, explore it, settle it, build on it, and meet a rival doing the same | One screen of 48 squares and a game of about 20 minutes. No units to move, no cities, no research and no ages. One action a turn. Its own rules, prices, lands and words |
| **Empire** | Walter Bright, from 1977 | Land that is hidden until you explore it | Nothing moves across the map. You reveal a square beside one you have seen |
| **Utopia** | Don Daglow, Mattel, for the Intellivision, 1982 | That two rivals building side by side can work on a home console of that time, with a controller and no keyboard | Turns in place of a clock, and a rival run by the computer |

The label "4X" (explore, expand, exploit, exterminate) is usually credited to Alan Emrich, writing about *Master of Orion* in 1993.

## From this studio

Collateral: a turn-based game on a small map with a rival who plays by your rules and does not cheat. Lot & Block: a cursor on a grid of squares, and the rules written twice, once in Python. The Atari Lab Kit: the picture of 96 dots by 80, the text and the test tools the game is built on. The kit's picture comes from B3/S23, this studio's Game of Life for the 2600.

## The name, and games with names like it

**Where the name came from.** On 2026-12-13 Michael asked for name suggestions, and a generative AI model offered a short list. He chose Stake & Claim because it says what you do each turn. Marchland, from the same list, was kept as a possible name for the land.

**The search.** Michael looked for the name himself and did not find it. On 2026-12-14 a model ran three web searches, with these words:

1. `"Stake & Claim" OR "Stake and Claim" video game`
2. `"Stake and Claim" board game OR "Atari 2600" OR homebrew OR Steam OR itch.io`
3. `"Stake Your Claim" game board game video game`

**What was found.** No game called Stake & Claim or Stake and Claim, on the 2600 or anywhere else. The second search returned only other Atari 2600 homebrew on itch.io. The searches did find these, which are different games and from which nothing is taken:

| Game | Who | What it is | Where it was found |
| --- | --- | --- | --- |
| **Stake Your Claim** | Wolfgang Kramer, 1985, published by ASS Altenburger and Ravensburger | A gold-rush game of collecting sets of claims, listed as a card game by one site and a board game by another | [Kallax](https://kallax.io/boardgame/B73NA-Stake-Your-Claim), [Board Game Directory](https://boardgame-directory.vercel.app/games/488) |
| **Stake Your Claim** | For the TRS-80, 1982 | Only a mention was found, as a related game on a MobyGames page | [MobyGames](https://mobygames.com/game/stake-fortune-fighters) |
| **Stake Your Claim** | A minigame in *Super Mario Party*, Nintendo | Four players have ten seconds to claim the biggest space | [Super Mario Wiki](https://mariowiki.com/Stake_Your_Claim) |
| **Staking Claims** | Guerilla Tea | A mobile and web strategy game about gold hunters claiming land | [IndieDB](https://www.indiedb.com/games/staking-claims) |
| **Stake: Fortune Fighters** | Gameness Art, published by Metro3D, 2003 | A fighting game for the Xbox | [MobyGames](https://mobygames.com/game/stake-fortune-fighters) |
| **Claim It!** | Kris Gould, 2006 | A dice game with the line "Stake your claim!" | [Board Game Bliss](https://www.boardgamebliss.com/products/claim-it) |

**What the search does not cover.** It was a web search on one day, and its results came from a search tool's summaries of the pages, which were not each opened and read. AtariAge's forums and BoardGameGeek were not searched directly. Trade mark registers were not searched. If you know of a game with this name, please open an issue.

## The methods and the tools

Drawing a fine picture on this console, and bank switching, were worked out and published by the 2600 scene's programmers over many years. Those people are the experts. As the game is built, each method it uses will be credited here to the person it came from.

People wrote the tools this is built and run with: the [dasm](https://dasm-assembler.github.io/) assembler, the [Stella](https://stella-emu.github.io/) emulator, and [6502.ts](https://github.com/6502ts/6502.ts) by Christian Speckner, which runs the game on the web page. The painting was made with limn, SwarmUI and the `juggernautXL_v9` model, which other people made and trained on other people's pictures.

If something here is wrong or someone is missing, please [open an issue](https://github.com/retroverse-studios/stake-and-claim/issues).
