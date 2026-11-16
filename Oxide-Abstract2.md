Back to [[Oxide|Home]] · See also [[Oxide Recording Workflow]] (how `plant1` was recorded and converted) · [[Oxide Abstract Generator]] (the first conductor and the shared parts) · [[Oxide Abstract Commands]] · [[Oxide Progress]]

`scripts/abstract/abstract2.py` is the **second conductor**. Since 2026-10-18 (at Kevin's request: "just print plant1 a set number of times randomly on the canvas") it paints **a background, then `plant1` `PLANT_COUNT` times at random places**, all the same size, in the colors and brush it was recorded with. Until then it painted shapes, clusters and recordings; that version is under "History" below.

![abstract2-plants-trees-swan-7](Attachments/abstract2-plants-trees-swan-7.png)
*`abstract2.py --palette swan --seed 7`: twelve plants and twelve fall trees on a swan background.*

## What it paints
1. **The background:** a solid coat of a random palette color with a random brush and paper (`make_background`).
2. **The plants:** `plant1` (a plant Kevin painted in the app, recorded with ⏺ Record and converted with `recordings.py`: `recorded/plant1.py`), `PLANT_COUNT` times, on one layer, "Plants":
   - **Where:** a random place anywhere on the canvas, kept fully on it (its middle at least its `reach` from every edge). No composition points: the places are spread evenly. A plant bigger than the canvas goes in the middle.
   - **Size:** all the same, set by `PLANT_SIZE`.
   - **Colors and brush:** as recorded (`plant1.PICKED`, `plant1.BRUSHES` = Bristle Flat).
   - A `dry` after each, so a plant painted over another doesn't smear into its wet paint.

3. **The fall trees** (Kevin, 2026-10-18): `falltree1` (`recorded/falltree1.py`, from `~/Desktop/falltree1.jsonl`), also `PLANT_COUNT` times at random places, sized from **its own** reach at `PLANT_SIZE` (it first reused `plant1`'s scale, which made each tree about 40 px across and lumpy; see [[Oxide Recording Workflow]]), in its recorded colors and brush, dried after each, on the same "Plants" layer.

The first line of each `.jsonl` says what it made (`# Abstract2: palette swan, seed 7, 12 plants`), and each plant has a comment with its place (`# Plant at (181, 274)`).

## The constants (top of the file)
| Constant | Default | Meaning |
|---|---|---|
| `PLANT_COUNT` | `12` | how many plants |
| `PLANT_SIZE` | `0.3` | how big each plant is: how far it reaches from its middle, as a share of half the canvas's shorter side (1 = one plant just fits the canvas) |

**To change it:** in the `plant1.plant1(...)` line, add `palette=colors` to paint the plants in the painting's palette (each recorded color becomes the palette color of the same lightness), or `brush=...` for another brush (see [[Oxide Recording Workflow]]). For a random size or lean per plant, draw a `scale` or `rotation` from `rng` inside the loop.

## What it reuses
Only `generate` and `main` are in `abstract2.py` (a test, `TestFileLayout`, keeps it that way). The rest comes from the shared modules: `composition.Composition`, `makers.make_background`, `commands.finish`, `cli.run`, and `recorded.plant1`.

## Run it
```
python3 scripts/abstract/abstract2.py                       # random palette and seed
python3 scripts/abstract/abstract2.py --palette swan --seed 7 --run
python3 scripts/abstract/abstract2.py --count 5 --run --out ~/Desktop/abstract2
```
More in [[Oxide Abstract Commands]].

## Checked (2026-10-18)
- Same seed, same painting; the header says the count; background, then `PLANT_COUNT` plants on the "Plants" layer, then export and save; changing `PLANT_COUNT` changes the number.
- Each plant is exactly `plant1` as recorded, at the one size.
- 25 seeds: every plant stays on the canvas, and plants turn up in all four quarters of it. A plant bigger than the canvas is centered.
- The whole painting goes through the app with every command accepted (`--app`). Painted `swan`, seed 7 (above).

## Seen, and open
- Plants can overlap (random places with no minimum gap) and can sit close together; a minimum gap, or sizes that vary, are easy additions.
- `abstract2.py`'s `PINNED` switches in the tests are `PLANT_COUNT` and `PLANT_SIZE`, so experimenting with them doesn't break the tests.

## History
**2026-10-17 to 2026-10-18: shapes, clusters and recordings.** The first version (Kevin: "loop some shapes, maybe random between 2 and 20. Same with clusters") painted a background, then `SHAPE_COUNT` random shapes (`make_shape`) and `CLUSTER_COUNT` random clusters (`make_cluster`), each on a strong point (chance `STRONG_POINT_SHARE`, via `pick_place`) or anywhere, with `BRUSH_TUNING` for the brush settings. On 2026-10-18 it gained the `kg` recording (in a random palette color, `RECORDING_SIZE`) and then `plant1`. The shared command line `cli.py` was made for this conductor (it moved `abstract.py`'s `main()` out so every conductor shares it). Renders of that version:

![abstract2-sample](Attachments/abstract2-sample.png)
*Palette `swan`, seed 5: 15 shapes and 10 clusters.*

![abstract2-plant1-palette-swan-7](Attachments/abstract2-plant1-palette-swan-7.png)
*`swan`, seed 7, with "KG" and `plant1` (in the palette's colors, when it was painted with `palette=colors`).*

![abstract2-plant1-palette-moss-7](Attachments/abstract2-plant1-palette-moss-7.png)
*The same in `moss`: where a recorded color maps to the background's color, those strokes vanish.*
