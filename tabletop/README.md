# The tabletop set

Stake & Claim as a board game for two: the cartridge's rules, prices and 32 lands, with pieces to print on card or on a 3D printer. On a table both players see the whole land, which is the cartridge's FOG OFF setting, so there is no exploring, and there is no computer rival.

Download it from [the page](https://stake-and-claim.retroverse.studio/#table), or take the files from [`../site/tabletop/`](../site/tabletop/).

| File | What |
| --- | --- |
| `rules.pdf` | The rule book: what you need, set up, a turn, every price, a way to start, printing in 3D, and who made this and how |
| `lands.pdf` | The 32 lands, one A4 page each. A page is a board with the land on it |
| `board.pdf` | An empty board, for land tiles or a pencil |
| `pieces.pdf` | Counters for red and for blue, and a sheet for the stores and the turns with the prices on it |
| `solo.pdf` | Playing alone: a rival you run with one die, at three levels, and how it did in a trial |
| `home.stl` `claim.stl` `farm.stl` `mine.stl` `fort.stl` | The five pieces. 20 mm wide, 24 mm tall (the claim 20), 8 mm thick |
| `tile.stl` | A land tile, 23.5 mm square and 2 mm thick |
| `board.stl`, `board-half.stl` | The board, a tray of 24 mm squares: whole, 210 by 158 mm, or half, 106 by 158 mm, to print twice |

## How it is made

`python3 tabletop/make.py` writes all of it, and the zip. Nothing is drawn by hand:

- **The pieces** are the cartridge's pictures, `PICTURES` in [`../game-colour/tools/screen.py`](../game-colour/tools/screen.py): 3 blocks by 5, each block 4 mm, made 8 mm thick, on a foot 5 blocks wide. They print lying flat with no supports and stand on the foot.
- **The lands** are the model's, the same 32 the cartridge holds, with the cartridge's names.
- **The prices** in the rule book and on the sheet are read from the model's rules, [`../model/game.py`](../model/game.py), so they cannot drift from the game.

`python3 tabletop/make.py --check` also saves pictures of the 3D files and of the PDF pages in `tabletop/build/`, and the two pictures the web page shows. It needs `fpdf2`, `matplotlib` and `pdftoppm`.

## Playing alone

[`solo.py`](solo.py) holds the solo rival twice: as the sentences a person follows, and as the same rule for the computer. `python3 tabletop/solo.py` plays it as blue against four of the model's players as red, 10 games on each of the 32 lands at each of three levels, and prints the share it wins. The sheet prints those figures. At its hard level it wins about half its games against the player behind the cartridge's normal rival.

## What has been checked

- The program refuses to write a 3D file that is not a closed surface, the right way out: every edge used once in each direction, and a volume above nothing. It prints each file's size.
- The pictures of the 3D files and of the PDF pages were looked at by the generative AI model that wrote the program.
- How the pieces and tiles fit off a printer is not yet known. Print one piece and one tile before a whole set.

Mistakes may remain. If you find one, please open an issue or send a pull request: https://github.com/retroverse-studios/stake-and-claim/issues

[`../AI-USE.md`](../AI-USE.md) says who made this and how.
