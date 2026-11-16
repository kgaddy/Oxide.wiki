Back to [[Oxide|Home]] · See also [[Oxide AI Agent Control]] · [[Oxide Brush Engine]] · [[Oxide Progress]]

A Python script that makes random abstract paintings by writing an `oxide-run` script (`.jsonl`) and, with `--run`, painting it. It lives in `scripts/abstract/` in the repo. It is a driver for the command layer (see [[Oxide AI Agent Control]]), not part of the app.

## Files
| File | What it does |
|---|---|
| `abstract.py` | The first **conductor** (see below): the generator. Holds only its own painting logic (`generate`) and its command-line options (`main`); everything shared lives in the modules below |
| `abstract2.py` | The second **conductor**: a background, then 2 to 20 random shapes and 2 to 20 random clusters (see [[Oxide Abstract2]]) |
| `cli.py` | The command line every conductor shares: `cli.run(generate, name, description)` reads the options, picks a palette and seed, saves the script and optionally paints it |
| `palettes.py` | Loads `palettes.json` (`load_palettes`, `load_palette`), the 60-30-10 odds (`role_weights`) and `luminance` (how bright a hex color looks) |
| `composition.py` | The `Composition` class: a painting's strong points, focal point and flow field, and `anchor` / `clamp` / `start_point` / `flow_path` |
| `commands.py` | Building oxide-run commands (`brush_command`, `color_command`, `finish`) and saving, reading and painting scripts (`write_script`, `read_script`, `run_script`) |
| `makers.py` | The shared "make" steps: `make_background`, `make_paint_mark`, `make_shape`, `make_cluster` (get values, place the object, send it to its object file) |
| `background.py` | The background: one solid coat over the whole canvas, in a color picked from the palette |
| `test_items.py` | The tests for all the items below: `python3 scripts/abstract/test_items.py` (see [[Oxide Abstract Commands]]) |
| `randomizers.py` | The shared random inputs for conductors: functions that return plain values (or a dict of them) for the object files, and the tables of random ranges and weights |
| `brushes.py` | Asks Oxide for its brush list (`list_brushes()`), picks a random one (`random_brush()`), and makes a random variation of a brush's settings (`random_settings()`) |
| `palettes.json` | Every palette in one file |
| `shapes.py` | Paints a circle, square or triangle with the brush, color, position and size you pass in. An object file: nothing random |
| `paint_styles.py` | Bold paint marks in named styles (slash, fan, block, wedge, swoosh, flame): ragged dry-brush edges, hairlines and splatter. Oils only |
| `cluster.py` | The `Cluster` class: paints the list of marks it is given. An object file: nothing random |
| `abstract3.py` | The third **conductor** ([[Oxide Abstract3]]): a forest. A sky, a ground and 8 to 30 trees, far to near, hazed toward the sky |
| `ground.py` | Paints the ground, a coat of one color from the horizon down. An object file: nothing random but seeded texture |
| `tree.py` | The `Tree` class: a leaning trunk, dark branches and a crown of chunky dabs, from the values it is given. An object file: nothing random (only seeded stroke texture) |
| `recordings.py` | Turns a `.jsonl` (recorded in the app with ⏺ Record, or written by a conductor) into a Python module with one function a conductor can call like an object: `x`, `y`, `scale`, `rotation`, `colors`, and a `reach(scale)`. Nothing random. See [[Oxide Abstract Commands]] ("Turning a .jsonl into a Python function") |
| `recorded/` | The converted recordings, one module each (`from recorded import swirl`) |
| `points.py` | Strong points from composition rules (thirds, golden ratio, diagonal, golden spiral), and helpers to pick, mirror, nudge and fit points |

## Conductors and objects (the rule, 2026-10-17)
Kevin's design: there will be many **conductor** files like `abstract.py`: the main files that call the classes to draw. (They were called **conductors** until 2026-10-17, so older entries below may use that word.) A conductor decides what goes on the canvas and **sends the values** to the **object** files (`shapes.py`, `cluster.py`, `paint_styles.py`, `background.py`). The object files never randomize a value a conductor might want to control, so a conductor can send random values, or exact ones to get a certain effect.

| Role        | Files                                                         | The rule                                                                                                                                                                                                                                                                                                                       |
| ----------- | ------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Conductor | `abstract.py` (the first), `abstract2.py` (the second) | Decides the counts, the order and which values to send, and puts the pieces together (`generate`). Calls the shared modules below. Holds nothing that another conductor would also need |
| Randomizers | `randomizers.py`                                              | The shared random inputs: functions that take a `random.Random` and return plain values (or a dict of them) for an object file. **All the random ranges and weight tables live here.** Any conductor can reuse them, edit the values they return, or ignore them and send its own                                            |
| Shared parts | `palettes.py`, `composition.py`, `commands.py`, `makers.py`, `cli.py` | What every conductor needs: palettes and color math; the composition (strong points, `anchor`, `clamp`, flow); building and running scripts; and the `make_...` steps that place an object and send it to its object file |
| Objects     | `shapes.py`, `cluster.py`, `paint_styles.py`, `background.py` | Paint what they are sent. The same inputs always give the same output. Nothing random except fine texture (below)                                                                                                                                                                                                              |
| Helpers     | `points.py`, `brushes.py`                                     | `points.py` makes the strong points. `brushes.py` reads the brush list and has `random_brush` and `random_settings`, random helpers a conductor calls                                                                                                                                                                        |

- **Fine texture is the one exception.** The small wobble of each stroke (its exact wander, where the paint runs dry, how the flecks scatter) can't sensibly be set by hand. `paint_styles.py` and `background.py` take a whole-number `seed` and use it only for that. The same inputs and seed give exactly the same result, and a different seed changes only the texture (checked: the number of commands doesn't depend on the seed).
- **Position:** a conductor places things, because only it knows the composition. Each object file has a `reach` (`shapes.reach`, `Cluster.reach`, `paint_styles.reach`) so the conductor can keep an object on the canvas before creating it.
- **Writing a new conductor:** import the object files and `randomizers`; draw values (`randomizers.shape_args`, `cluster_args`, `style_args`, `background_args`, or the smaller `pick_color`, `pick_size`, `pick_brush_size`, `pick_tool`, `jitter_color`); change any you want to control; work out the position; send everything to the object file.
- **Exact values**, no randomness (the picture: a ring of twelve identical marks, a heavily loaded narrow fan, a thin pale dry slash):
```python
ring = [{"u": math.cos(i * math.tau / 12), "v": math.sin(i * math.tau / 12), "length": 0.18,
         "heading": i * math.tau / 12 + math.pi / 2, "bend": 0.0, "pressure": [0.6, 1.0, 0.6],
         "radius": 9.0, "color": "#1F2A44"} for i in range(12)]
cmds += cluster.Cluster(round_hard, "#1F2A44", 220, 280, 250, ring, brush_size=9).commands()
cmds += paint_styles.fan(flat, "#B5342B", 560, 300, 260, paint={"loading": 1.0, "thickness": 0.2, "bristles": 100, "streaks": 0.9},
                         spread=20.0, hairs=20, splatter=0, seed=1)
cmds += paint_styles.slash(flat, "#B5342B", 850, 280, 240, paint={"loading": 0.25, "thickness": 0.0, "streaks": 0.9},
                           heading=-20.0, width_share=0.35, hairs=6, splatter=90, seed=2)
```
![constructor-exact-values](Attachments/constructor-exact-values.png)
- **Checked after the change:** the object files contain no randomness except the seeded texture (`Cluster` and `shapes.py` none at all; the only random calls in `cluster.py` are inside its demo, a tiny conductor); the same inputs give the same output for a shape, a cluster, a style and a background; sending 33 hairlines and 7 flecks painted exactly 33 and 7; sending `loading` 1.0 gave 0.88 to 1.0 (the texture wander); 300 paintings never put a stroke (other than splatter) off the canvas; 40 paintings (44519 commands) went through the app with none failing; the same seed still gives the same painting.
- **Seeds that made a painting before now make a different one** (the random values are drawn in a different order).
- **Moved in this change:** `random_shape` (from `shapes.py`), `random_cluster` (from `cluster.py`) and `random_paint_style` (from `paint_styles.py`) are now `make_shape`, `make_cluster` and `make_paint_mark` in `abstract.py`, using `randomizers`. `TOOL_WEIGHTS`, the paint `RANGES` and the style ranges moved to `randomizers.py`. `background.py` no longer picks its own color, paper or depth.

## Running it
```sh
python3 scripts/abstract/abstract.py                       # random palette and seed
python3 scripts/abstract/abstract.py --palette moss --seed 42 --run
python3 scripts/abstract/abstract.py --count 5 --run --out ~/Desktop/abstract
python3 scripts/abstract/abstract.py --list-palettes
```
Each painting writes `abstract-<palette>-<seed>.jsonl`, `.png` and `.oxide` into `--out`. The same palette, seed, size **and brush list** make the same painting. `--run` builds and starts `oxide-run` through cargo, so the first run after a code change is slow. Even without `--run`, the script starts `oxide-run` once to read the brush list.

## Module layout (2026-10-17)
Kevin's refactor: he is going to build several conductors, so everything more than one of them would need was moved out of `abstract.py` into its own module (he started with `palettes.py`). A new conductor imports what it needs:
```python
from commands import brush_command, color_command, run_script, write_script
from composition import Composition
from makers import make_background, make_cluster, make_paint_mark, make_shape
from palettes import load_palette, load_palettes, luminance, role_weights
import brushes, paint_styles, points, randomizers, shapes, cluster, background   # the object files and helpers
```
| Module | What moved into it | Used by |
|---|---|---|
| `palettes.py` | `load_palettes`, `load_palette`, `role_weights` (Kevin's), and `luminance` (added) | the conductor (to pick colors and the darkest color), the tests |
| `composition.py` | the whole `Composition` class: `__init__` (picks the rule, the mirror, the focal point, the flow waves), `anchor`, `clamp`, `start_point`, `flow_path`, `angle_at` | the conductor, `makers.py` (through the `comp` it is given) |
| `commands.py` | `brush_command`, `color_command`, `finish`, `write_script`, `run_script` and `REPO` (where cargo runs `oxide-run`) | the conductor, and the demos in `shapes.py`, `cluster.py` and `paint_styles.py` (they used to import `abstract` for this) |
| `makers.py` | `make_background`, `make_paint_mark`, `make_shape`, `make_cluster` | the conductor |
| `cli.py` | added with the second conductor: the command line (`cli.run`) that every conductor's `main()` calls | `abstract.py`, `abstract2.py` |
| `abstract.py` | what is left: the testing switches (`STROKE_LAYERS`, `SHAPE_CHANCE`, `CLUSTER_CHANCE`), `MARK_COUNT`, `generate` and `main` | the command line |

- **Nothing changed in what gets painted.** The move was done with a script (so the code is the same text, not retyped), and I compared the old `abstract.py` with the new files for 100 seeds (four palettes): every painting was identical, and also 20 more with the four stroke layers switched on.
- **`abstract.py` shrank from 564 to 188 lines** (about 235 after the split, then `main` moved into `cli.py`).
- **A test guards the layout** (`TestFileLayout`): each conductor may define only its own logic (`abstract.py`: `generate` and `main`; `abstract2.py`: those and `pick_place`), the two share one `cli`, and each shared function must be defined in its own module.
- The file `randomFunc.py` in the folder is Kevin's own and is not part of this (it imports a `point` module that isn't there, and numpy).

## Commands and tests
All the commands (making paintings, the demo of each item, the tests) and the list of what the tests check are in [[Oxide Abstract Commands]]. The two to remember: `python3 scripts/abstract/abstract.py --run` makes a painting, and `python3 scripts/abstract/test_items.py` runs the tests.

## How a painting is built
First the background, then a random number of bold paint marks (see Paint styles below), then maybe one random shape and one random cluster (see Shapes and Clusters below; each on its own strong point, from `pick_points`), then four layers, big to small, each with its own random brush:
1. **Ground:** 7 to 11 broad, lean strokes across the canvas. Uses every palette color except the accent.
2. **Shapes:** 14 to 24 medium strokes that follow the flow and gather near the focal point. Oils or knife. A few cut across the flow.
3. **Marks:** 5 to 12 thin strokes in the palette's darkest color (ink, pencil or marker).
4. **Accent:** a few touches and dots in the accent color at the focal point.

Composition rules that steer the randomness:
- Each painting uses **one composition rule** (thirds, golden ratio, diagonal or golden spiral), chosen at random, for its **strong points** (see Composition points below). A **focal point** (nudged a little) pulls strokes toward it, and shapes are centered on the points. The `.jsonl` header names the rule, for example `# Abstract: palette swan, seed 5, composition diagonal`.
- A **flow field** (a base direction bent by two slow waves) gives all strokes a shared direction. About 20% of the Shapes strokes go against it for tension.
- **60-30-10 color:** the first palette color is picked 60% of the time, the last (the accent) 10%, and the middle ones share 30%.
- Pressure swells along each stroke: light at the ends, full in the middle.

## Testing switches (2026-10-16, temporary)
While the shapes are being tested, two constants at the top of `abstract.py` change what a run paints:
- `STROKE_LAYERS = False`: skips the Ground, Shapes, Marks and Accent layers, so a painting is only the background plus the shape and the cluster. Set it to `True` to get the full paintings back (the code is untouched).
- `CLUSTER_CHANCE = 1.0`: every painting gets a cluster (normally 0.5). This one works: the chance check in `make_cluster()` is live.
- `SHAPE_CHANCE = 1.0`: every painting gets a shape (normally 0.5). **Right now this constant has no effect**: the chance check inside `make_shape()` is commented out in `makers.py` (Kevin's edit, 2026-10-17; it moved with the function, first into `abstract.py` and then into `makers.py`), so a shape is always painted. Un-comment those two lines (`if rng.random() >= chance: return []`) to make the chance work again.

**To go back to normal:** `STROKE_LAYERS = True`, `SHAPE_CHANCE = 0.5`, `CLUSTER_CHANCE = 0.5`, and un-comment the chance check. (`MARK_COUNT` is not a testing switch; it stays as the setting for the paint marks.)

The background coat is still painted with an oil brush, so its side-to-side strokes leave faint horizontal ridges (impasto). They are part of the background, not the stroke layers.

## Palettes
All palettes are in `scripts/abstract/palettes.json`, one line each:
```json
{
  "greenOne": ["#a7d129", "#616f39", "#1b1919"],
  "blueOne": ["#010101", "#69779b", "#acdbdf"]
}
```
- Colors are **hex strings only**. Pigment names (like "Sap Green") are no longer supported: the old `PIGMENTS` lookup table was removed, and `harbor` and `moss` were converted to hex.
- Order matters: the first color dominates and the last is the accent.
- A repeated color in a list raises its odds (`greens1` and `la1` do this).
- `--palette` ignores case (`lemonade` finds `Lemonade`). With no `--palette`, one is picked at random for each painting.
- 77 palettes as of 2026-10-16: the first six were here already (`blkAndWhite`, `greenOne`, `blueOne`, `desertDusk`, `harbor`, `moss`) and 71 were added from Kevin's list.
- To add one, add a `"name": [colors],` line. No comma after the last entry (JSON).

## Background
`background.py` paints the background with the palette itself: one color picked at random from the palette. It sets that color as the paper, then covers the canvas with overlapping side-to-side strokes from a big lean oil brush, and dries it so later paint sits on top. **The background is painted with a random brush too** (2026-10-16). `background(color, width, height, brush, seed=0, kind="canvas", depth=0.45)` takes the color, the paper surface (`kind`), its `depth`, a brush dict and a texture `seed` from the conductor (`make_background` gets random ones from `randomizers.background_args`; before 2026-10-17 it picked them itself), selects the brush with `set_brush preset`, and overrides only size (the biggest allowed) and paint settings (full loading, lean oil, thickness 0.2); the shape settings it used to force (roundness, streaks, bristles, ...) were removed so they don't undo the brush. The `.jsonl` line reads `# Background (brush: <name>)`. The coat takes on the brush's texture (Speckle gives a fine horizontal grain, Chalk a rough surface). Brushes with gaps in them (sponge, dotted, bristles) leave gaps in the coat, but the paper is the same color, so they don't show as white. A flat brush with a fixed angle may leave thin gaps between rows for the same reason.

The old fixed list of paper colors (cream, oatmeal, charcoal, ...) is gone. Because the background can be any palette color, including the dominant or accent one, strokes in that color can vanish into it. Options if that bothers you: exclude the first and last color, or always use the lightest or darkest.

## Composition points (`points.py`, 2026-10-17)
Objects placed on strong points look intentional; objects at random positions often look accidental. `points.py` has plain functions that work from the canvas size (points are `(x, y)` in canvas pixels):

| Function | What it does |
|---|---|
| `thirds_points(w, h)` | Rule of thirds: the four crossings of the lines at 1/3 and 2/3 across and down (on 1200×900: (400,300), (800,300), (400,600), (800,600)) |
| `golden_points(w, h)` | Golden ratio ("phi grid"): the four crossings of the lines at 0.382 and 0.618 ((458,344), (742,344), (458,556), (742,556)). Only 44–58 px from the thirds points on this canvas, so it's a subtle difference |
| `diagonal_points(w, h)` | Four points along the line from the top-left corner to the bottom-right, at 0.15, 0.382, 0.618 and 0.85 of the way ((180,135), (458,344), (742,556), (1020,765) on 1200×900). Leads the eye across the picture |
| `spiral_points(w, h, count=5)` | Golden spiral: cut the canvas at 0.618 from the left, then the top of what's left, then the right, then the bottom, and so on. The points are the centers of the cut-off pieces plus the **eye** (the center of what's left). They come **ordered biggest region first, eye last**, each region about 0.618 the size of the one before. On 1200×900: (371,450), (971,278), (1058,728), (829,794), eye (829,622) |
| `mirror(points, w, h, flip_x, flip_y)` | Flips points left-right and/or top-bottom: turns the diagonal the other way, or moves the spiral's eye to another corner. Thirds and golden land on the same four spots |
| `RULES` | `{"thirds", "golden", "diagonal", "spiral"}`: the rules a painting can use, by name |
| `ORDERED` | `{"spiral"}`: rules whose points have a meaningful order |
| `pick_points(rng, points, count, ordered=False)` | Different points, spread for balance: the first is random, the second is the diagonal opposite of the first, the rest random from what's left. Asking for more than there are returns them all. With `ordered=True` (for the spiral) it returns the first `count` points in order, nothing random |
| `nudge(rng, point, w, h, amount=0.04)` | Moves a point up to 4% of the canvas each way, so an object isn't exactly on the point (exactly on it looks like a diagram) |
| `fit(x, y, extent, w, h)` | Moves a center just far enough that an object reaching `extent` px from it stays on the canvas |
| `golden_sizes(base, count)` | Sizes that each shrink by 0.618, for objects that relate to each other. Not used yet |

How `abstract.py` uses them:
- `Composition` (in `composition.py`) picks **one rule per painting** at random (`comp.rule`; each of the four equally likely), then a random mirror (`comp.flip`) so a diagonal can run either way and a spiral's eye can be in any corner, giving `comp.points`. The focal point is the spiral's eye for a spiral, or else one of the points at random; nudged either way. This replaced the old fixed thirds focal point.
- `comp.anchor(extent, point=None)` returns a center for an object that reaches `extent` px: a strong point (random, or the `point` you pass), nudged, then fitted to the canvas.
- `make_shape()` (in `makers.py`) works out how far the shape reaches with `shapes.reach` (half the size for a circle, 0.71 × size for a square or triangle, plus the brush width) and centers it with `comp.anchor`. This also fixes the earlier problem of shapes hanging off the canvas edge.
- Checked on 400 seeds (`swan`, 1200×900), with all four rules: the shape's outline stayed on the canvas every time; the rules came up 109 thirds, 100 golden, 96 diagonal, 95 spiral. A shape's center was at most about 88 px from a strong point for thirds, golden and spiral, and 142 px for the diagonal, whose end points sit near the corners so big shapes get pushed inward to fit.
- Looked at: a test picture with a golden-sized circle on every point of the spiral (biggest at the left, winding in toward a small circle at the eye) and of the diagonal (corner to corner, shrinking). That picture was only a check (`golden_sizes` plus `shapes.circle` on each point), not part of the generator.

Not done yet: using `pick_points` for several shapes at once (the spiral's ordered points suit one big shape and smaller ones winding in, sized with `golden_sizes`), and placing other objects (not just shapes) on strong points. Placing the stroke layers' strokes still uses `start_point()` (a bell-curve scatter around the focal point).

## Random brushes
Each layer picks one brush from the app's real brush list, so the generator uses the same built-in and saved brushes as the app's Brushes panel.
- `brushes.list_brushes()` runs the `list_brushes` command in `oxide-run` and returns a list of dicts (see [[Oxide AI Agent Control]]).
- `brushes.random_brush(rng, brushes)` returns one at random. Pass a seeded `random.Random` to keep paintings repeatable, and pass the list you already have so it doesn't start `oxide-run` again for each pick.
- `brush_command(brush, **settings)` in `commands.py` builds `{"command": "set_brush", "preset": "<name>", ...}`. Layers then override only **size and paint settings** (oiliness, loading, thickness). Overriding shape settings (roundness, streaks, bristles) would undo the brush that was chosen.
- The brush is fully random, so Marks can get a Sponge and Ground can get a thin Engraver. A possible refinement: limit Marks to the engraving, round or fine groups.
- The `.jsonl` names each layer's brush in a comment, for example `# Ground (brush: Round Hard)`.

### Random brush settings (`brushes.random_settings`, 2026-10-17)
One common function that varies a brush's settings, so shapes, clusters and anything added later all vary brushes the same way:
```python
settings = brushes.random_settings(rng, brush, amount=0.3)
{"command": "set_brush", "preset": brush["name"], "size": 20, **settings}
```
It returns a dict of `set_brush` settings (no `preset` and no `size`; the caller sets those). `amount` (0 to 1) is how far each setting can move: 0 returns `{}` (no change), 1 lets a setting land anywhere in its range.
- **Shape settings** (hardness, roundness, roughness, streaks, lift_off) move **around the brush's own value**, so a Flat brush stays flat. `taper`, `jitter_angle`, `jitter_size` and `scatter` only move when the brush already uses them, so a round brush doesn't suddenly scatter. Spacing moves by a share of itself (texture tips need wide spacing). The tip angle turns by up to `amount` × 90 degrees either way. A bristle brush's hairs (count, thickness, spread, stiffness) move too.
- **Paint settings** (opacity, loading, oiliness, thickness, grain) are drawn at random from their whole range (2026-10-18), because the brush list doesn't carry them. The ranges are the `PAINT_SETTINGS` table in `brushes.py` (opacity, loading and length 0.2 to 1; oiliness, thickness and grain 0 to 1). `amount` doesn't narrow them; only `amount` 0 skips them. **Weights (2026-10-18; see "Setting weights" below):** `brushes.SETTING_WEIGHTS` is a table `{setting name: 0 to 1}` that limits the randomness of individual settings (shape or paint); a setting not listed has weight 1 (full spread), so the default is unchanged. For a paint setting the weight shrinks its range toward its middle (the third number in `PAINT_SETTINGS`: opacity 0.85, loading 0.75, oiliness 0.4, thickness 0.5, grain 0.5), and 0 pins it there; for a shape setting it multiplies `amount`, and 0 keeps the brush's own value. Example: `{"oiliness": 0.2, "opacity": 0.5}` keeps paint lean and mostly solid. A conductor can pass its own table: `random_settings(rng, brush, amount, tuning)`. Weights change values, not how many random draws are used, so other random choices don't shift. Before this they were a fixed middle value nudged a little (opacity 0.85, loading 0.75, ...), so every shape and cluster looked about the same in paint load.
- **Not varied:** the tip (texture), the rotation mode and which ends taper, because changing those changes what kind of brush it is. This is also why the earlier rule stands: forcing shape settings by hand undoes a preset; this function varies them *around* the preset instead.
- **Checked** against the app: 680 random `set_brush` commands (every brush, four amounts, five each) were all accepted.

### Setting weights (`brushes.SETTING_WEIGHTS`, 2026-10-18)
A weight limits how random one brush setting is. It is a number from 0 to 1 per setting name, in the `SETTING_WEIGHTS` table at the top of `brushes.py` (or a `weights` dict a conductor passes to `random_settings(rng, brush, amount, tuning)`). A setting that isn't listed has weight 1, so an empty table changes nothing.

```python
SETTING_WEIGHTS = {"oiliness": 0.2, "opacity": 0.5, "hardness": 0}
```

**A weight is the width of the band a value is drawn from, not a bias.** Inside the band every value is equally likely. A higher weight means more randomness; 0 means none.

**Paint settings** (opacity, loading, oiliness, thickness, grain) have a range and a middle value, the `(lowest, highest, middle)` entries of `PAINT_SETTINGS`. The weight shrinks the range toward the middle:

```
low  = middle - weight x (middle - lowest)
high = middle + weight x (highest - middle)
```

| Setting | Lowest | Highest | Middle |
|---|---|---|---|
| opacity | 0.2 | 1.0 | 0.85 |
| loading | 0.2 | 1.0 | 0.75 |
| length | 0.2 | 1.0 | 0.7 |
| oiliness | 0.0 | 1.0 | 0.4 |
| thickness | 0.0 | 1.0 | 0.5 |
| grain | 0.0 | 1.0 | 0.5 |

Example, loading (0.2 to 1.0, middle 0.75):

| Weight | Drawn from | Meaning |
|---|---|---|
| 1.0 | 0.20 to 1.00 | the whole range |
| 0.9 | 0.26 to 0.98 | nearly all of it, extreme ends trimmed |
| 0.5 | 0.48 to 0.88 | half the way out from the middle |
| 0.1 | 0.70 to 0.78 | almost always about 0.75 |
| 0 | 0.75 | always the middle |

The band is not centered on the middle unless the middle is halfway through the range (opacity's middle is 0.85, so there is more room below it than above). The middle is only the point the band shrinks toward.

**Shape settings** (hardness, roundness, roughness, streaks, lift_off, taper, jitter_angle, jitter_size, scatter) start from the brush's own value, so the weight multiplies `amount`:

```
movement = amount x weight x (the setting's whole range)      (up or down)
```

Example, a brush with hardness 0.7 and `amount` 0.3:

| Weight | Hardness lands between | Meaning |
|---|---|---|
| 1.0 | 0.40 and 1.00 | plus or minus 0.30 |
| 0.9 | 0.43 and 0.97 | plus or minus 0.27 |
| 0.1 | 0.67 and 0.73 | still basically that brush |
| 0 | 0.70 | the brush's own value |

**Choosing a weight:** 0.9 is a light trim (it only cuts off the extremes, such as an almost invisible opacity). 0.1 pins a setting that you want to hold steady (such as oiliness near 0.4). Most of the action is between about 0.7 and 0.2; the step from 1.0 to 0.9 is small.

**Seeds:** a weight changes values but not how many random draws are used, so other random choices (colors, positions, counts) don't shift. `random_settings(..., amount=0)` still returns `{}` whatever the weights say.

**Tested:** `TestRandomizers.test_setting_weights_limit_the_randomness` (weight 0 pins both kinds of setting, half weight stays in its band, no weights = the defaults, same draw count).

#### Weights vs. bias: the difference (2026-10-18)
Both limit a random brush setting, but they answer different questions:

| | **Weight** (`"weights"`) | **Bias** (`"bias"`) |
|---|---|---|
| Question | *How far* may the value wander? | *Which end* does it tend to land near? |
| Changes | the **width of the band** values are drawn from | **where in the band** values tend to fall |
| Number | 0 to 1 | a power: 1 = even, above 1 leans low, below 1 leans high |
| 1 | the full range (default) | even, every value equally likely (default) |
| 0 | no randomness: pinned to the middle (paint) or the brush's own value (shape) | (not used; keep it above 0) |
| Can it make low values more common? | No: it only narrows the band toward the middle | Yes: that is what it is for |
| Affects the average? | Only by pulling it toward the middle | Yes: it moves the average up or down |

Think of it as a dart board: the **weight** is the size of the board (a small board keeps every dart near the middle), and the **bias** is a magnet pulling the darts to one side of whatever board there is.

Example, loading (range 0.2 to 1.0, middle 0.75):

| Weight | Bias | Drawn from | Typical result |
|---|---|---|---|
| 1 | 1 | 0.20 to 1.00, even | anything; average about 0.6 |
| 0.5 | 1 | 0.48 to 0.88, even | moderate, close to the middle |
| 1 | 2 | 0.20 to 1.00, leaning low | mostly thin and dry, sometimes heavy; median about 0.39 |
| 0.5 | 2 | 0.48 to 0.88, leaning low | stays in the narrow band, most near its low end (about 0.6) |
| 0.1 | any | 0.70 to 0.78 | about 0.75 whatever the bias (a tiny band leaves nothing to lean in) |
| 0 | any | 0.75 | exactly 0.75 |

**Which to use:**
- "I want it less wild / I want it steady": lower the **weight**.
- "I want it usually low (or high) but still able to go the other way": use **bias**. For example, loading bias 2 or 3 for mostly dry paint with an occasional heavy mark.
- Both together: a narrow band that leans to one end of itself.

**Order they apply:** the weight sets the band first, then the bias leans inside it. Because the weight pins to the *middle* (not to a low value), a weight of 0 on loading gives 0.75, which is high; to get low loading use bias, not weight.

**Shape settings:** a weight multiplies `amount` (how far the setting moves from the brush's own value), so 0 keeps the brush's value. Bias is not applied to shape settings (they move up and down around the brush's own value, which has no low or high end to lean to); it only affects the paint settings and paint-style loading.

**Leaning (bias), `brushes.SETTING_BIAS` (2026-10-18):** weights only set how wide the band is, shrinking it toward the middle. They can't make low values more common. For that there is a second table, `SETTING_BIAS = {setting name: power}`. One random number from 0 to 1 is raised to the power, then mapped onto the band: power 1 is even (the default for settings not listed), above 1 leans **low**, below 1 leans **high**.

| Power | Loading, 0.2 to 1.0 band: median value | Draws in the lower half of the band |
|---|---|---|
| 0.5 | about 0.76 | about 26% |
| 1 (even) | about 0.60 | about 50% |
| 2 (the default for loading) | about 0.39 | about 72% |
| 3 | about 0.29 | about 80% |

The two combine: a weight narrows the band, then the bias leans inside it. `brushes.lean(rng, name, low, high)` does the draw (always one random number, so a bias never shifts other random choices). Loading is set to 2.0, so most shapes and clusters carry thin, dry paint with the occasional heavy one. Paint-style marks (`randomizers.paint_settings`) use it too, so their loading, which used to be even from 0 to 1, now leans low. Tested by `test_loading_leans_low_by_default`.

**A conductor passes its own tuning (2026-10-18):** the tables above are only the defaults. A conductor can hand down a **tuning**, a dict with either or both tables, and it goes all the way to `brushes.random_settings`:

```python
BRUSH_TUNING = {
    "weights": {"oiliness": 0.3},   # how much of its range each setting may use (0 to 1)
    "bias": {"loading": 2.0},       # above 1 leans low, below 1 leans high
}
make_shape(rng, comp, colors, weights, brush_list, point=..., tuning=BRUSH_TUNING)
make_cluster(..., tuning=BRUSH_TUNING)
make_paint_mark(..., tuning=BRUSH_TUNING)
```

- **Path:** `make_shape` / `make_cluster` / `make_paint_mark` (`makers.py`) -> `shape_args` / `cluster_args` (-> `cluster_marks`) / `style_args` (-> `paint_settings`) (`randomizers.py`) -> `brushes.random_settings` and `brushes.lean`. The argument is `tuning` everywhere (the name `weights` there is already the palette's 60-30-10 color weights).
- **Leaving a table out uses `brushes.py`'s default for it; giving one replaces it.** `{"weights": {}}` means no limits at all, and `{"bias": {}}` means everything even (no leaning), not the defaults. No `tuning` at all = both defaults.
- A setting not listed in a table is free (weight 1) and even (bias 1).
- **Who uses it:** `abstract2.py` has `BRUSH_TUNING` at the top (oiliness weight 0.3, loading bias 2.0; edit it freely). `abstract.py` passes nothing, so it uses the defaults.
- Passing a tuning changes values, not the number of random draws, so other random choices don't shift.
- **Tests:** `test_a_conductors_tuning_reaches_every_kind_of_mark` (pinned weights reach shapes and cluster marks; bias moves paint-style loading; no tuning = defaults) and `test_the_conductor_sends_its_brush_tuning_down` (abstract2 sends its `BRUSH_TUNING`).

## Shapes (`shapes.py`)
Functions that return oxide-run commands for simple shapes, to add to any script the way `abstract.py` adds its layers:
```python
import brushes, shapes
brush = brushes.random_brush()
cmds += shapes.circle(brush, "#C2151B", x=300, y=200, size=120)
cmds += shapes.square(brush, "#2021A0", x=600, y=200, size=100, fill=True)
cmds += shapes.triangle(brush, "#E2C43F", x=450, y=450, size=140, rotation=15)
```
| Argument | Meaning |
|---|---|
| `brush` | A brush dict from `brushes.list_brushes()` or `brushes.random_brush()` |
| `color` | Hex string |
| `x`, `y` | The **center** of the shape, in canvas pixels (origin top-left) |
| `size` | Width in pixels: a circle's diameter, a square's side, a triangle's base (equilateral) |
| `fill` | `False` (default) = outline only; `True` = solid |
| `rotation` | Degrees, clockwise |
| `tool` | `"oils"` (default), `"ink"`, `"pencil"`, `"marker"`, ... |
| `brush_size` | Brush radius in pixels (default: the brush's own size) |
| `settings` | Extra `set_brush` settings applied on top of the brush, for example `brushes.random_settings(rng, brush)` (2026-10-17) |

- **Outline:** one stroke through the corners, closed by returning to the first. A circle is a 64-sided polygon.
- **Fill:** horizontal rows across the shape, spaced 1.2 × the brush radius apart (closer than the brush is wide, so no gaps), then the outline on top. All three shapes are convex, so each row runs from the smallest to the largest x where it crosses the outline.
- The shapes look like the brush: a Sponge circle is sponge-textured; with oils, overlapping shapes pick up each other's wet paint.
- Demo: `python3 scripts/abstract/shapes.py --seed 1 --run --out ~/Desktop` paints one of each, with random brushes.
- **Random shape (conductor side):** `make_shape(rng, comp, colors, weights, brush_list, chance=0.5, point=None)` in `makers.py` returns the commands (or `[]` for no shape). It gets random values from `randomizers.shape_args` (which one: circle, square or triangle; a random brush; a palette color weighted 60-30-10; a size of 8% to 30% of the shorter canvas side; fill or outline, 50/50; rotation 0 to 360, 0 for a circle; a tool by weight from `TOOL_WEIGHTS`; a brush size of 1% to 4% of the shorter side; and a random variation of the brush's settings from `brushes.random_settings`, with `amount` itself random from 0 to 0.4), centers the shape on a strong point with `comp.anchor(shapes.reach(...), point)` (`point` picks which strong point; nudged and kept on the canvas), and sends it all to `shapes.circle`, `square` or `triangle`.
  - It is called from `generate()` once, after the paint marks. The shape goes on its own layer, "Shape", and is dried so the layers after it don't smear it. In `.jsonl` files it shows up as `# Shape (<kind>, brush: <name>)`.
  - **Seen in early test paintings:** a shape can be buried under later layers, and its color can match the background and vanish (in `swan` the dominant color is both the usual background and the likeliest shape color; still open).
- Not done yet: other shapes (ellipse, polygon with N sides, line), and a shape that follows the current layer or a gradient fill.

### Shape tools (`TOOL_WEIGHTS`, 2026-10-17)
`randomizers.shape_args` picks the paint tool by weight from the `TOOL_WEIGHTS` table at the top of `randomizers.py` (it used to be in `shapes.py`), so oils (real wet paint) is the heavy one:

| Tool | Weight (= percent chance) |
|---|---|
| `oils` | 50 |
| `ink` | 15 |
| `marker` | 15 |
| `pencil` | 10 |
| `knife` | 10 |

- The weights are relative (they don't have to add up to 100). To drop a tool set its weight to 0 or delete its line; to add one, add its name (the names `set_tool` takes).
- Checked over 4000 shapes: oils 50.9%, marker 15.0%, ink 14.2%, knife 10.2%, pencil 9.7%. A square painted with each tool (same brush and color) showed oils streaky and ridged, the knife flat-topped with raised edges, and ink, marker and pencil as flat dry color that look almost the same here; they differ more at the edges and with pressure.
- Before this, the choice was oils, ink, pencil or marker (oils twice as likely) and the knife wasn't included. The cluster still uses that older choice; it is a separate line in `randomizers.cluster_args`.

## Paint styles (`paint_styles.py`, 2026-10-17)
Kevin's reference (2026-10-17): a sheet of ten bold red brush marks on white: mostly solid color with **ragged, dry-brush edges** (torn ends, white streak gaps), **fine hairlines** dragged off the ends, and **splatter** (tiny flecks and flicks) around them. `paint_styles.py` makes marks in that style, "not exactly like this but in this style". **Paint only:** every style uses the oils tool in `paint` mode (pure color), never ink, pencil, marker or knife. There is one function per style:

| Style | The mark |
|---|---|
| `slash` | A diagonal sweep of side-by-side strokes, fullest in the middle, ragged at both ends, hairlines off both ends |
| `fan` | A solid base with 45 to 85 long fine bristle lines fanning out of it |
| `block` | Horizontal strokes stacked into a block: fairly straight on the left, ragged on the right, with hairlines and drips |
| `wedge` | Strokes that start along a ragged base and meet near a point: a rough triangle, hairlines trailing past the base |
| `swoosh` | Curved strokes around an arc, one inside the next, hairlines trailing off the end |
| `flame` | Upright strokes of different heights with a ragged top, hairlines carrying on up from the tips |

**Nothing in `paint_styles.py` is random except fine texture** (see "Conductors and objects"): a style paints exactly the values it is sent. `STYLES` is a dict of name to function. Every style takes:
```python
cmds += paint_styles.slash(brush, "#C2151B", x=300, y=200, size=220, rotation=0, brush_size=None, paint=None, seed=0,
                           heading=40.0, width_share=0.5, hairs=16, splatter=55)
cmds += paint_styles.STYLES["fan"](brush, "#2021A0", 600, 200, 220, seed=7)
```
| Input | Meaning |
|---|---|
| `brush` | A brush dict. The style keeps the brush's tip and then makes it a bristle brush with streaks and a dry edge, so the mark looks like the style whichever brush you pass (checked with eight brushes: both knives, a texture brush, bristle brushes and the saved `test2`; all accepted by the app) |
| `color` | Hex string |
| `x`, `y` | The **center** of the mark |
| `size` | The width of the area the mark fills |
| `rotation` | Degrees, clockwise: turns the whole mark about its center |
| `brush_size` | The main brush's radius in pixels (default 7% of `size`) |
| `paint` | A dict of paint settings (below); any left out use `PAINT_DEFAULTS` (plain fixed numbers: bristles 80, loading 0.9, thickness 0.3, ...) |
| `seed` | A whole number: the seed for the fine texture only |

**The `paint` settings** (0 to 1 unless noted): `bristles` (4 to 300), `bristle_thickness`, `bristle_spread`, `bristle_stiffness` (the hairs of the brush); `streaks`, `roughness` (the dry-brush texture); `loading` (how much paint the brush carries); `thickness` (how thick the paint goes on); `oiliness`, `opacity` (how oily, how solid); `hair_taper`, `hair_roughness` (how the hairlines thin out and how ragged they are). Each stroke in the mark wanders a little around these (`TEXTURE` = 0.12, and up to 20% for the bristle count), so every stroke runs dry at its own point.

**Each style's own options** (all have defaults):

| Style | Options |
|---|---|
| `slash` | `heading` (degrees: which way the sweep goes, + or -), `width_share` (how wide, as a share of `size`), `hairs`, `splatter` |
| `fan` | `spread` (degrees the fan opens to each side), `hairs`, `splatter` |
| `block` | `height_share` (as a share of `size`), `hairs`, `drips`, `splatter` |
| `wedge` | `tip_shift` (sideways shift of the point, as a share of `size`), `hairs`, `splatter` |
| `swoosh` | `first` (degrees: where the arc starts), `sweep` (degrees it covers), `hairs`, `splatter` |
| `flame` | `phase` and `wavelength` (the shape of the ragged top), `hairs`, `splatter` |

**How each mark is built** (inside a private `_Mark` helper, so each style is written as if upright and centered, and rotation and placement are done once):
- **Body:** side-by-side bristle strokes. Strokes toward a mark's sides are shorter and start later, so the mass is fullest in the middle.
- **Hairlines (`hair`):** thin strokes with a plain tip that taper to a point at both ends. A bristle brush this thin makes a blob; a plain tapered tip makes a wisp.
- **Splatter (`splatter`):** flecks (mostly dots, some short flicks) in a bell curve around the mark, pulled toward the way the brush was going. They always use a plain round brush (`Round Hard`), because a dot made with a bristle brush isn't round.
- **`reach(size)`** is 1.0 × `size`: how far a mark reaches, counting the body and hairlines (measured over 300 seeds per style: never more than 0.99) but not the splatter, whose flecks can land up to about twice `size` away (tiny; any that leave the canvas just aren't painted).

**Random values for the styles live in `randomizers.py`** (the conductor side):
- `PAINT_RANGES` (a table, so you can widen or narrow any): `bristles` 50 to 110, `bristle_thickness` 0.25 to 0.5, `bristle_spread` 0.4 to 0.8, `bristle_stiffness` 0.4 to 0.7, `streaks` 0.5 to 0.9, `roughness` 0.3 to 0.7, `oiliness` 0 to 0.3, `opacity` 0.85 to 1.0, `hair_taper` 0.5 to 1.0, `hair_roughness` 0.1 to 0.5. Fairly tight, to keep the dry-brush look.
- **Totally random: `loading` and `thickness`** come from the **whole range, 0 to 1** (`FULL_RANGE`), once for each mark (`randomizers.paint_settings`), so a mark can be a thin dry scrub or a thick loaded slab. Test sheet (loading 0, 0.1, 0.3, 0.6, 1.0 across; thickness 0, 0.5, 1.0 down; same slash): ![paint-styles-loading-thickness](Attachments/paint-styles-loading-thickness.png)
  - **Loading** is how much paint goes down: at 0 the mark is a faint translucent wash (never empty); by about 0.3 it is solid color. The draw is uniform, so about 30% of marks have a loading under 0.3 and look pale, and a mark can come out nearly invisible. A floor (for example 0.2) would stop that if wanted.
  - **Thickness** goes from flat paint (0) to heavy ridges with dark shadows (1); splatter flecks pick up shadows at the high end.
- `STYLE_RANGES` (the structure): `slash` heading 25 to 55 degrees (leaning either way, 50/50), width_share 0.4 to 0.6, hairs 10 to 22, splatter 40 to 80; `fan` spread 30 to 45, hairs 45 to 85, splatter 40 to 80; `block` height_share 0.55 to 0.75, hairs 8 to 16, drips 6 to 12, splatter 35 to 70; `wedge` tip_shift -0.1 to 0.1, hairs 10 to 20, splatter 35 to 70; `swoosh` first 165 to 200, sweep 130 to 175, hairs 10 to 20, splatter 35 to 70; `flame` phase 0 to 6.28, wavelength 0.25 to 0.45, hairs 10 to 20, splatter 35 to 70.
- `BRUSH_SHARE` (0.05 to 0.09): the main brush's radius as a share of `size`.
- `randomizers.style_args(rng, colors, weights, brush_list, short, name=None)` bundles it: a style (unless `name`), a brush, a palette color (weighted 60-30-10), a size of 18% to 45% of the shorter canvas side, rotation 0 to 360, the brush size, the paint settings, a texture seed and the style's options.

**Random marks in `generate()`** (2026-10-17):
- `make_paint_mark(rng, comp, colors, weights, brush_list, style=None, point=None)` in `makers.py` gets those values, centers the mark on a strong point (`comp.anchor(paint_styles.reach(size), point)`, nudged and kept on the canvas) and sends them to the style. The first line is a comment such as `# Paint mark (slash, brush: Scruffy)`.
- `generate()` paints a **random number of marks**, `MARK_COUNT = (3, 8)` (a constant at the top of `abstract.py`; `(0, 0)` = none), **right after the background** and before the shape and cluster, so the bolder marks go underneath and the shape and cluster sit on top. All the marks share one layer, "Paint marks", and a `dry` follows each mark so one doesn't smear the one before it.
- **Which styles:** the six styles are shuffled and dealt out in turn (`style_names[i % 6]`), so a painting with 6 or fewer marks shows a random subset with **no repeats**, and with 7 or 8 marks the first styles repeat.
- **Where:** the marks take the strong points in turn too (`pick_points` for all of them, in a balanced random order, then back to the start once they've all been used), so with more marks than points a point gets a second mark, nudged. Marks can overlap each other and the shape and cluster.
- **Checked on 300 seeds** (`swan`, 1200×900): counts from 3 to 8 all came up; no repeated style with 6 or fewer marks; no stroke (other than splatter) left the canvas.
- **Seen in the test paintings:** (1) the marks pile up on the few strong points (4, or 5 for the spiral), so with 7 or 8 marks two sit almost on top of each other; (2) a mark can be the same color as the background and vanish (the palette's dominant color is both the usual background and the likeliest mark color; still open). Ideas: nudge more or use random positions beyond the strong points, and never pick the background's color for a mark.

**Look:** an early version had heavy 3D paint ridges and shadows and chunky, claw-like tails; the fixes were flatter paint, hairlines with a taper, more and finer splatter, and per-stroke run-out for ragged edges. The sheet below (the demo, with the default options and paint settings, so only the texture seed varies) turns the paper's ridges, gloss and shadows down (`impasto_depth 1`, `gloss 0`, `shadows 0`, white smooth paper) to look like flat paint on a clean page; paintings made through `generate()` use the paper settings they have, so the marks look more 3D there.

![paint-styles-sheet](Attachments/paint-styles-sheet.png)

Demo: `python3 scripts/abstract/paint_styles.py --seed 2 --run --out ~/Desktop` paints one of each style (use `--brush "Name"` to pick the brush; default `Bristle Flat`).

Weakest at the moment: the **swoosh**, which reads more like a rainbow than a rounded sweep.

## Clusters (`cluster.py`, 2026-10-17)
`Cluster` is a class that paints **exactly the marks it is given**; nothing in it is random (see "Conductors and objects"). A conductor sends the marks, random or exact:
```python
import cluster, randomizers
args = randomizers.cluster_args(rng, colors, weights, brush_list, short)   # random values, including the marks
c = cluster.Cluster(x=300, y=200, **args)
cmds += ["# " + c.label] + c.commands()
```
| Input | Meaning |
|---|---|
| `brush`, `color`, `x`, `y`, `size`, `rotation`, `tool`, `brush_size` | As for the shapes. `x, y` is the center, `size` the width of the oval area, `rotation` turns the area |
| `marks` | The list of marks (below) |
| `aspect` | How wide the oval is across, as a share of `size` (1 = a circle) |

**Each mark** is a dict (a short curved stroke): `u`, `v` (where it is in the oval, -1 to 1 across and down), `length` (a share of `size`), `heading` (radians), `bend` (how far its middle is pushed to the side, as a share of its length), `pressure` (three values: start, middle, end), `radius` (its brush radius in pixels), and optionally `color` (if not the cluster's) and `settings` (extra `set_brush` settings, such as a `brushes.random_settings` dict).
- **Inspecting:** `len(c.marks)`, `c.label` (for example "Cluster (10 marks, brush: Rough Round)"), `c.extent` (how far it reaches from the center). `Cluster.reach(size, radius)` (a static method) gives the same before the cluster exists, so it can be placed first. `c.commands()` turns the marks into commands.
- **Random marks (conductor side):** `randomizers.cluster_marks(rng, brush, color, count, brush_size, variation, color_jitter)` draws them: a position bunched toward the middle (a bell curve), a length of 0.08 to 0.35 of `size`, any direction, a bend of -0.3 to 0.3, pressure light at the ends and firmer in the middle, a width of 0.5 to 1.6 × the brush size, a color shade (`jitter_color`, up to ±`color_jitter` of 255 per channel) and brush settings from `brushes.random_settings` (`variation`). `randomizers.cluster_args(rng, colors, weights, brush_list, short)` bundles it: a random brush, a palette color, a size of 10% to 30% of the shorter side, rotation, `aspect` 0.4 to 1.0, a tool (oils, ink, pencil or marker; oils twice as likely), a brush size of 1% to 4%, `variation` 0.1 to 0.5, `color_jitter` 0.03 to 0.15, and 6 to 24 marks. The marks bunch toward the middle, so a cluster looks smaller than `size`.
- **Random cluster (conductor side):** `make_cluster(rng, comp, colors, weights, brush_list, chance=0.5, point=None)` in `makers.py` returns the commands (or `[]` for none). The chance check is live (unlike the commented-out one in `make_shape`). It centers the cluster on a strong point (`comp.anchor(Cluster.reach(...), point)`), nudged and kept on the canvas. The first line is a comment such as `# Cluster (7 marks, brush: Bristle Filbert)`.
- **Called from `generate()` once**, right after the shape, on its own "Cluster" layer (dried).
- **Different points for the shape and the cluster:** `generate()` calls `strong.pick_points(rng, comp.points, 2)` and gives the first point to the shape and the second to the cluster (the diagonal opposite of the first). Over 300 seeds the two were nearest the same strong point in 7 paintings; that is only because the fit step can push a big object toward a neighboring point (the points chosen are always different). The marks and outlines stayed on the canvas every time.
- **Checked:** the exact-values ring (twelve identical marks around a circle, see "Conductors and objects") painted exactly as sent; 400 seeds of random clusters stayed on the canvas with 6 to 24 marks; the same marks always give the same cluster.
- **Later (Kevin):** the order of the shape and cluster, and how many of each.
- Demo: `python3 scripts/abstract/cluster.py --seed 3 --run --out ~/Desktop` paints three clusters (the demo draws their marks with `randomizers`, as a tiny conductor).

## Trees (`tree.py`, 2026-10-18)
![tree-sample](Attachments/tree-sample.png)

Kevin's request (from a plein-air oil study of a leaning tree): a file/class that makes a tree like that, a little random, painted from a palette. Two trees from the `moss` palette, seed 7, are above. It is a first version: it reads as a painterly tree, not yet as loose as the reference (see the end of this section).

**The object (`tree.Tree`)** paints exactly what it is given, like `Cluster`: nothing random except the seeded fine texture of each stroke. Inputs: `brush`, `x`, `y` (the BASE of the trunk), `height` (base to the top of the crown), `colors` (`{"light": ..., "dark": ...}`: the lit side of the trunk, and the shadow side plus the branches), `trunk_width`, `lean` (degrees, trunk tips right when positive), `bow` (the trunk's sideways bend), `crown_width`, `crown_shift` (how far the crown sits right of the trunk's top, as a share of `crown_width`), `branches`, `dabs`, `paint`, `seed`.
- **Trunk:** three solid strokes (loading 1, opacity 1, a roundish tip): a wide light one up the middle, a wide flared foot across the base, and a narrow dark one down the shadow (right) side so it reads round.
- **Branches** (each `t` up the trunk, `angle` from vertical, `length` as a share of the crown width, `bend`, `width`): dark strokes from the trunk that thin toward their tips.
- **Dabs** (each `u`, `v` place in the crown's oval, `length`, `width`, `heading`, `color`, `dry`, `roundness`): short flat strokes made with a low-roundness tip turned to the dab's direction, which gives the angular chunky look. They are painted in the order given, so a conductor puts the dark ones first and the lights land on top. A few long, very dry ones are the wind smears dragged out from the crown's edge.
- `Tree.reach(height, crown_width, lean, crown_shift, trunk_share)` says how far the tree reaches from its middle (crown, lean, shift and the sticking-out smears), so a conductor can place it.
- Run it: `python3 scripts/abstract/tree.py --run --out ~/Desktop/tree` paints one random tree from a palette (`--count 3` paints three side by side; the demo is a tiny conductor). Like the conductors it picks a random palette and seed each run and prints them (files are named `tree-<palette>-<seed>`); give `--palette moss --seed 7` to repeat one. (It used to default to seed 1 and `moss`, so every run looked the same; fixed 2026-10-18.)

**The random values (`randomizers.tree_args(rng, colors, weights, brush_list, short, tuning=None)`)** turn the palette into a different tree every time (more variety added 2026-10-18). How much each thing varies is the `TREE_RANGES` table at the top of the trees section of `randomizers.py`: narrow a range to make trees alike in that way, widen it for more variety.

| Thing | Range |
|---|---|
| height | 45% to 85% of the shorter canvas side |
| crown width | 0.8 to 1.6 times the height |
| crown height | 0.4 to 0.75 of the height (squat to tall) |
| trunk share (how much of the height is trunk) | 0.35 to 0.7, but never so short the crown floats (the trunk's top is at least 0.1 of the height into the crown) |
| trunk width | 5% to 14% of the height |
| lean | -22 to 22 degrees |
| bow (trunk bend) | -0.15 to 0.15 |
| crown shift (sideways from the trunk's top) | -0.25 to 0.3 of the crown width |
| lobes (clumps the crown is made of) | 1 to 4 |
| dabs | 250 to 750 (sparse to dense), minus the ones in the sky holes |
| dab length / width | 4% to 12% / 1.4% to 4% of the height |
| branches / sky holes / smears | 3 to 8 / 1 to 5 / 3 to 12 |
| crown colors | 2 to 4 palette colors |

- **Colors:** the DARKEST palette color (by `luminance`) is the dark; the lit trunk side is a random one of the lighter half; the crown uses its few colors picked by the 60-30-10 weights, each dab shifted a little (`jitter_color`, 5%), with the dark likelier toward the bottom of the crown (the underside is in shadow).
- **Lobes:** one lobe fills most of the crown oval (a ball); several are smaller, at random places inside it, and a bigger lobe gets more dabs. So a tree can be a ball, a lopsided mass or a few separate clouds.
- **Wind:** each tree picks a side at random; the long dry smears are dragged out from that side and the dabs lean that way.
- **Fit:** if the tree would not fit, the crown is narrowed and then the whole tree shrunk until its reach is at most half the shorter side (no random numbers are used for this, so the seed still means the same).
- **Paint** comes from `paint_settings(rng, tuning)` (the dry-brush ranges, with the loading bias), so a conductor's `tuning` works here too.
- The Tree object takes `trunk_share` (default 0.6) and `crown_height` (default 0.64) as inputs too, so a conductor can send exact proportions.

**The maker:** `makers.make_tree(rng, comp, colors, weights, brush_list, point=None, tuning=None)` gets the values, centers the tree on a strong point (nudged and kept on the canvas; the base goes half the height below the centre) and returns the commands. No conductor paints a tree yet: a conductor adds `make_tree(...)` (for example one tree on a thirds point, after the background) the way `abstract2.py` adds shapes.

**Tested:** `TestTree` (11 tests: random trees vary in every range and the wind blows both ways; same inputs same commands; it paints exactly the strokes it is given; colors used; dab order; lean and crown shift move the right parts; `reach` grows with the tree; random trees come from the palette and are sorted dark to light; `make_tree` stays on the canvas over 20 seeds; a conductor's tuning reaches the tree's paint), and `tree.py` is in the "no global random" and "does not import the randomizers" checks.

**Known gaps (first version):** the crown is a smooth oval (the reference has a ragged, lopsided mass with long dry smears sweeping out one side); the trunk's light side is faint and streaky next to the dark side; there is no ground, shadow or distant buildings; the dabs' flat tips depend on the random brush (a sponge or round brush gives rounder dabs); the palette's colors decide how tree-like it looks (a yellow palette gives a yellow tree on a yellow ground).

## Code comments
Every file in `scripts/abstract/` has a docstring on every function and class, plus comments on the non-obvious lines (the brightness formula in `luminance`, the 60-30-10 odds in `role_weights`, the flow field, the pressure curve, each painting stage, and the command-line flow).

## History (2026-10-16)
1. Palettes moved from one JSON file each (`palettes/`) into a single `palettes.json`. The old `palettes/` folder is unused and can be deleted by hand.
2. 71 palettes added from Kevin's list.
3. Background changed from a fixed paper-color list to a color from the chosen palette.
4. `PIGMENTS` removed; palettes are hex only.
5. Comments added throughout `abstract.py`.
6. New Oxide commands `list_brushes` and `set_brush preset`, with the preset code moved from the app into `oxide-commands` (see [[Oxide AI Agent Control]] and [[Oxide Architecture]]).
7. `brushes.py` added, and each layer now paints with a random brush.
8. `shapes.py` added: circle, square and triangle, with fill, rotation, tool and brush size options.
9. `random_shape()` added to `abstract.py` (decides whether to paint a shape, which one, and all its inputs).
10. `generate()` calls `random_shape()` once, right after the background, on its own "Shape" layer.
11. Temporary testing mode: the four stroke layers are off (`STROKE_LAYERS = False`) and a shape is always painted (`SHAPE_CHANCE = 1.0`). See "Testing switches".
12. The background is painted with a random brush (`background.py` takes a `brush` argument). Seeds that made a painting before now make a different one.

## History (2026-10-17)
Note: entries 9, 17 and 22 name `random_shape`, `random_cluster` and `random_paint_style`, and entry 15 the shapes' `settings`; those functions have since moved out of the object files (see 23).

13. `points.py` added (thirds and golden points, pick / nudge / fit helpers). Each painting picks one rule; the focal point and the shape's center now come from the strong points, and the shape always stays on the canvas. Seeds that made a painting before now make a different one.

14. Golden spiral and diagonal layouts added to `points.py`, plus `mirror()` and an `ordered` option for `pick_points`. Each painting now picks one of four rules (thirds, golden, diagonal, spiral) and a random mirror; the `.jsonl` header names the rule. Seeds that made a painting before now make a different one.

15. `brushes.random_settings()` added: the common way to vary a brush's settings. Shapes got a `settings` argument, and `random_shape()` now passes a random variation (so shapes look different from the plain brush; seeds that made a painting before now make a different one).
16. `cluster.py` added: the `Cluster` class (a random number of random marks, same inputs as a shape).
17. `random_cluster()` added to `abstract.py` (decides whether to add a cluster and all its inputs, and places it on a strong point). `Cluster.reach()` added so a cluster can be placed before it is made. Not called from `generate()` yet.
18. `generate()` now paints one shape and one cluster (testing mode, always), each on its own strong point from `pick_points`. `random_shape()` moved from `abstract.py` into `shapes.py` and `random_cluster()` was put in `cluster.py`, so each object's randomizer lives with the object and can be tweaked on its own. New switch `CLUSTER_CHANCE`. Seeds that made a painting before now make a different one.
19. The shape's tool is picked by weight from `TOOL_WEIGHTS` (oils 50, ink 15, marker 15, pencil 10, knife 10); the knife was added. Seeds that made a painting before now make a different one.
20. `paint_styles.py` added: six paint-only styles (slash, fan, block, wedge, swoosh, flame) with ragged dry-brush edges, hairlines and splatter, made from Kevin's reference image.
21. The style settings were randomized: a `RANGES` table, and loading and thickness drawn from 0 to 1 once per mark.
22. `random_paint_style()` added, and `generate()` paints 3 to 8 random marks (random styles, brushes, colors, sizes, rotations) right after the background (`MARK_COUNT`). Seeds that made a painting before now make a different one.
23. **The conductor/object split.** `abstract.py` is now a conductor; the object files (`shapes.py`, `cluster.py`, `paint_styles.py`, `background.py`) take explicit values and do no randomizing except seeded fine texture; the random values come from the new `randomizers.py`. `Cluster` takes the list of marks; each paint style takes all its structure and paint settings; `background.background` takes its color, paper kind and depth. `random_shape`, `random_cluster` and `random_paint_style` moved into `abstract.py` as `make_shape`, `make_cluster` and `make_paint_mark`. See "Conductors and objects". Seeds that made a painting before now make a different one.
24. `test_items.py` added: 77 tests (69 fast, 8 against the app with `--app`) for every item, including the rule that the object files don't randomize. The commands are listed in [[Oxide Abstract Commands]].
25. **The module split.** `abstract.py` (564 lines) was split so several conductors can share the code: `palettes.py` (Kevin started it; `luminance` added), `composition.py` (the `Composition` class), `commands.py` (`brush_command`, `color_command`, `write_script`, `run_script`) and `makers.py` (the four `make_...` functions). The output is identical (100 of 100 seeds). Tests for the new modules added (97 tests in all). See "Module layout".
26. **The second conductor, `abstract2.py`** ([[Oxide Abstract2]]): a background, 2 to 20 random shapes and 2 to 20 random clusters, each on a strong point or a random place. The command line moved out of `abstract.py` into the shared `cli.py`, and `commands.finish` was added (`abstract.py` writes the same scripts as before). 108 tests.
27. **`tree.py`** added: the `Tree` object, `randomizers.tree_args` and `makers.make_tree` (see "Trees"); the abstract2 tests now pin the conductor's switches. 122 tests.
28. **The third conductor, `abstract3.py`** ([[Oxide Abstract3]]): a forest (sky, ground, 8 to 30 trees far to near with distance haze). New: `ground.py`, `randomizers.ground_args`, `makers.make_ground`, `palettes.blend`, and `make_tree(base=, short=)`. 134 tests.

## Open ideas
- ~~Use scripts recorded in the app as objects~~ Done 2026-10-18: `recordings.py` (see [[Oxide Abstract Commands]]). Still open: a `randomizers.recording_args` and `makers.make_recording` so a conductor can pick, place and recolor recordings at random; a conductor that uses them.
- More conductors (Kevin plans many files like `abstract.py`); `randomizers.py`, `makers.py`, `composition.py`, `commands.py` and `palettes.py` are the shared parts.
- A `background` color a conductor can choose to avoid for the objects on top of it.
- Spread the paint marks out (they stack on the few strong points), keep a mark's color from matching the background, improve the swoosh; more styles from the reference (for example a mark that breaks up into a spray of dots).
- Decide the order of the shape and cluster, and how many of each (a loop over `pick_points`, with golden-ratio sizes).
- Limit which brush groups each layer can pick.
- Avoid a background color that matches the dominant or accent color. **Still open:** a shape can be painted in the background's own color and vanish (seen 2026-10-16 in `monaLisa_1`, which has only two colors). Not fixed yet at Kevin's request ("not yet").
- Several shapes per painting (a loop over `pick_points`; on the spiral, biggest shape on the first point and smaller ones after it), with golden-ratio sizes.
- More layouts: triangle (three points), center-weighted, S-curve.
- Choose the paint tool (oils, knife, ink, ...) from the brush's group as well.
