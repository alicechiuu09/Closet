# How the outfit widget stays in step with the closet

The widget reads `closet.json` every hour and loads the ready-made pictures in `looks/`. Nothing in the widget itself changes when the closet does.

This repository is public. It holds only pictures of clothes, short piece names, brands and outfit rules. Never add sizes, prices, orders, notes, dates, trips, places or any person's name.

## Steps

1. Get every document of the closet's `items` collection as one JSON object per line in a file.
2. `python3 tools/sync.py ITEMS.jsonl` takes out pieces that are no longer owned and lists what is new or changed. `NOTHING TO DO`: stop. `STOP`: change nothing.
3. Handle each line (below).
4. `python3 tools/build.py` checks `closet.json` and makes the pictures. Mend each fault that it names, and run it again until it says OK.
5. Look at the new pictures in `looks/t/`.
6. `python3 tools/sync.py ITEMS.jsonl --done`, then commit and push to `main`, all files in one commit.

Needs: `pip install --break-system-packages pillow imagequant`

## Each line

- `NEW`: get its photo, add its row to `items`, and give it work: 1 to 3 rows in `looks` for a knit, top, bottom, dress, shoes or bag, a row in `coats` for outerwear, a row in `layers` for a scarf or a workout zip. Skip socks, tights, collars and hoods.
- `CHANGED photo`: get the photo again. `CHANGED name`: change the short name if it no longer fits. `CHANGED occasions`: take the piece out of looks for occasions that it no longer has.
- Photo: the closet's own cut-out if there is one, else its asset. `python3 tools/photo.py ID FILE`, then look at `photos/ID.png`. It must be the product alone: no person, no background left. No usable photo: leave the piece out and report it.

## Rows, parts split by |

- `items`: id, short name (17 letters at most), brand (18 at most), shape, color. The shapes stand in `tools/common.py`. Clogs and slippers are `slipper` (never shown in rain or snow), low boots `ankle`, knee boots `tall`.
- `looks`: occasions, from, to, then main, bottom, shoes, bag (a dress: dress, shoes, bag). Occasions: `w` work, `c` casual, `e` evening, `a` active; `wc` is both. From and to are how it feels in °C, -40 and 40 at the ends.
- `coats`: occasions, over, up to, `any` / `dry` / `wet`, id. Below 6 °C each occasion needs an `any` coat.
- `layers`: occasions, over, up to, `dark` (with an all-dark look) / `light` / `any`, id.
- `boots`: occasions, `tall` / `low`, id: worn in place of the look's shoes in snow and deep cold.

## Taste

- Quiet and exact: Carolyn Bessette Kennedy, The Row, Aritzia, nineties Calvin Klein. One or two neutrals in a look, or one color from head to toe; one soft accent at most; one pattern at most.
- Volume on one half only. Tall boots with minis and dresses, never under trousers. Pointed boots or loafers with trousers. Sneakers only for casual and active.
- Work is a relaxed creative office: skorts, tailored shorts and dresses are fine.
- Bare legs only above 1 °C, shorts above 16 °C, heavy knits below 14 °C.
- A piece whose only occasion is active appears in `a` looks and nowhere else. An `a` look is a tank, workout bottoms, sneakers and a roomy bag, in one color, or black with white or cream; navy with navy or white.
- Slippers, clogs, UGGs and snow boots: only `c`, never `w` or `e`.
- Keep about 60 to 110 looks. With more, take out the ones that are most like another.
