# The printed extras

Paper to go with the cartridge. Download them from [the page](https://stake-and-claim.retroverse.studio/#print), or take the files from [`../site/extras/`](../site/extras/).

| File | What |
| --- | --- |
| `manual.pdf` | The manual, 12 A5 pages: starting, the screen, the pictures, a turn, the controls, every price, a way to start with three example boards, the menu after a game, the report on your phone, the rival, and "About this cartridge" |
| `reference.pdf` | A quick reference card, A4, two sides. It serves the cartridge and the tabletop set |
| `atlas.pdf` | The 32 lands on one A4 sheet, with their names and counts of plain, hill, wood and water |
| `label.pdf` | A main label, 69.8 by 85.7 mm, and an end label, 69.8 by 14.3 mm, each with 3.2 mm of bleed and cut marks |
| `box-front.pdf` | A box front, 140 by 190 mm: a panel to print, not a box to fold |

The sheet for playing the board game alone is in the tabletop set: [`../tabletop/README.md`](../tabletop/README.md).

## How they are made

`python3 extras/make.py` writes all five. As the tabletop set, they are drawn from the game's own tables: the pictures and the lands' names from [`../game-colour/tools/screen.py`](../game-colour/tools/screen.py), the lands from the model, and every price from the model's rules, [`../model/game.py`](../model/game.py). The prices under the manual's three example boards are worked out by those rules from boards laid out in the program. The screens in the manual are the pictures in `../site/assets/`. The painting on the cover, the label and the box front is [`../art/hero.png`](../art/README.md), made by a generative image model.

`python3 extras/make.py --check` also saves a picture of every page in `extras/build/`. It needs `fpdf2`, Pillow and `pdftoppm`.

## What has been checked

- Every page was looked at, as a picture, by the generative AI model that wrote the program.
- The label's sizes are the ones homebrew makers give for a standard Atari 2600 cartridge shell (2 3/4 by 3 3/8 inches, and 2 3/4 by 9/16). The sheet has not been tried on a shell. Measure yours first.

Mistakes may remain. If you find one, please open an issue or send a pull request: https://github.com/retroverse-studios/stake-and-claim/issues

[`../AI-USE.md`](../AI-USE.md) says who made this and how.
