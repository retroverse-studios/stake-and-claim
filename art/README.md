# Art: Stake & Claim

The painting at the top of the web page. Made with a generative image model:
limn, through SwarmUI, with the SDXL model `juggernautXL_v9`. The model cannot
spell, so the prompt asks for no lettering and all type is set afterwards. The
method is Wake Diver's.

    STYLE="1981 vintage video game box art, epic airbrushed painting, rich saturated gouache and airbrush, 1980s illustration, no text"
    NEG="text, letters, numbers, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime, cartoon, blurry, people faces close up"
    limn -m juggernautXL_v9 -s 1344x768 --seed SEED --negative "$NEG" -o hero-SEED.png "$STYLE, a wide border country of square fields seen from high above at an angle, two small rival realms in opposite corners, a red-roofed stone keep with red pennants near the foreground and a blue-roofed stone keep with blue pennants far away, wooden boundary stakes with small coloured flags marking claimed squares of land, wheat farms, a hill with a mine entrance, a small wooden fort on the frontier, dark woods, a lake in the middle, unexplored land under low mist between them, golden evening light, long shadows, distant mountains"

| File | Size | Seed | Notes |
| --- | --- | --- | --- |
| `hero.png` | 1344x768 | 31 | A stone keep with red pennants beside a lake, red flags on stakes in the foreground, a great hill behind. There is no second realm, no square fields and no mist |

Seed 7 was also tried and not kept: a red-roofed stone house with blue pennants among dry-stone walls, with a scribble like a signature in one corner.

`site/assets/hero.jpg` is the same picture saved as a JPEG.

Michael has not yet said whether he likes this picture. It is a first try for the web page.

## The colours

The web page's colours are a games table: dark green felt, cream, gold, and a red and a blue for the two realms. They are set in the style sheet in `site/index.html` and are not yet agreed. The game itself is one colour.

Under CC BY-NC-SA 4.0 with the docs: `LICENSE-DOCS`.
