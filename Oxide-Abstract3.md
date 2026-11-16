Back to [[Oxide|Home]] · See also [[Oxide Abstract Generator]] (the shared parts, "Trees") · [[Oxide Abstract2]] · [[Oxide Abstract Commands]] · [[Oxide Progress]]

`scripts/abstract/abstract3.py` is the **third conductor** (2026-10-18): **a forest**. A sky, a ground, and many trees (the `Tree` object, see "Trees" in [[Oxide Abstract Generator]]) standing on it, far to near.

![abstract3-sample](Attachments/abstract3-sample.png)
*A test render: palette `moss`, seed 7. First version: see "Known gaps".*

## What it paints
1. **The sky:** the background, a solid coat of a random palette color (`make_background`).
2. **The ground:** a coat of another palette color from the horizon down, on its own layer "Ground" (`make_ground`, the new `ground.py` object file: like `background.py` but only below the horizon). It avoids the sky color if the palette has another.
3. **Trees:** a random number from `TREE_COUNT = (8, 30)`, on one layer "Trees", each followed by a `dry`, painted **far to near** so near trees cover far ones. Each tree gets a random **depth** from 0 (far) to 1 (near), sorted ascending:
   - **Size:** `FAR_SCALE = 0.3` to `NEAR_SCALE = 0.85` of a lone tree's size (a share of the canvas's shorter side), by depth.
   - **Place:** x anywhere across the canvas (a little past each edge, so trees are cropped); the trunk's base stands just below the horizon for a far tree (`FAR_BASE = 0.05` of the ground's height) and at the bottom for a near one.
   - **Haze:** every palette color is mixed toward the sky color by `HAZE = 0.7` for the farthest tree, fading to nothing for the nearest (`palettes.blend`), so distance reads as paler and closer to the sky.
   - Everything else about the tree (shape, lobes, wind, dabs, colors from the hazed palette) is random, from `randomizers.tree_args`.
4. Exports a PNG and saves the `.oxide`.

The horizon is a random share of the height, `HORIZON = (0.4, 0.6)`. The header says what was made: `# Abstract3: palette moss, seed 7, 17 trees, horizon 480`.

## Run it
```
python3 scripts/abstract/abstract3.py --palette moss --seed 7 --run
python3 scripts/abstract/abstract3.py --count 5 --run --out ~/Desktop/forest
python3 scripts/abstract/abstract3.py --list-palettes
```
Same options as every conductor (`cli.py`): `--palette`, `--seed`, `--width`, `--height`, `--count`, `--out`, `--run`, `--list-palettes`. Files are named `abstract3-<palette>-<seed>`. A random palette and seed are picked unless you give them.

## The switches (top of the file)
`TREE_COUNT`, `HORIZON`, `FAR_SCALE`, `NEAR_SCALE`, `FAR_BASE`, `HAZE` and `BRUSH_TUNING` (weights and bias for the brush settings, see "Setting weights" in [[Oxide Abstract Generator]]; loading leans low). Change them freely: the tests pin their own values.

## New shared parts added for it
- **`ground.py`** (object file): `ground(color, width, height, horizon, brush, seed)`. Nothing random but the seeded wobble of each row.
- **`randomizers.ground_args`**, **`makers.make_ground`**.
- **`palettes.blend(color, other, amount)`**: mixes a color toward another.
- **`makers.make_tree`** got two options: `base=(x, y)` to put the trunk exactly there (no anchoring; cropped edges are fine) and `short=` to scale the tree.

## Tested
`TestAbstract3` (7), `TestGround` (3) and `blend` in `TestPalettes`; the file-layout, shared-command-line and "no global random" checks cover the new files. See [[Oxide Abstract Commands]].

## Known gaps (first version)
- Few trees show: the far ones are small and the near ones cover many, so a 30-tree painting reads as a handful of big trees plus small ones.
- Trees are scattered at random x, so there are gaps and bunches; no rows, no spacing rule.
- The ground is one flat coat; no grass, path, shadows under trees or sky variation.
- The sky is a random palette color (red for `moss`): it is not made to look like a sky.
- A tree whose color matches the ground can vanish into it (the same open issue as the shapes and the background).
