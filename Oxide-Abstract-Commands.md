Back to [[Oxide|Home]] · See also [[Oxide Abstract Generator]] (what the scripts are and how they work) · [[Oxide Abstract2]] (the second conductor) · [[Oxide Progress]]

Every command for the scripts in `scripts/abstract/` (making paintings, the demo of each item, the tests), and the list of what the tests check. Written 2026-10-17.

Run everything from the repo root (`/Users/kevingaddy/Documents/Rust/Oxide`).

## The commands
| What                                 | Command                                                                                                                  |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------ |
| **Make paintings** (the conductor) | python3 scripts/abstract/abstract.py (random palette and seed)                                                           |
| a palette, a seed, painted           | `python3 scripts/abstract/abstract.py --palette moss --seed 42 --run`                                                    |
| several, into a folder               | `python3 scripts/abstract/abstract.py --count 5 --run --out ~/Desktop/abstract`                                          |
| other options                        | `--width 1200 --height 900` (canvas size; these are the defaults), `--seed N` (with `--count`, painting i uses seed N+i) |
| list the palettes                    | `python3 scripts/abstract/abstract.py --list-palettes`                                                                   |
| **Second conductor** (plant1 at random places) | `python3 scripts/abstract/abstract2.py` (random palette and seed; same options as `abstract.py`) |
| the second conductor, painted | `python3 scripts/abstract/abstract2.py --palette swan --seed 7 --run` |
| several, into a folder | `python3 scripts/abstract/abstract2.py --count 5 --run --out ~/Desktop/abstract2` |
| the third conductor (a forest), painted | `python3 scripts/abstract/abstract3.py --palette moss --seed 7 --run` |
| several forests, into a folder | `python3 scripts/abstract/abstract3.py --count 5 --run --out ~/Desktop/forest` |
| **Fourth conductor** (mark1 at random places), painted | `python3 scripts/abstract/abstract4.py --palette swan --seed 7 --run` ([[Oxide Abstract4]]) |
| **Turn a .jsonl into a Python function** | `python3 scripts/abstract/recordings.py ~/Documents/swirl.jsonl` (writes `scripts/abstract/recorded/swirl.py`; `--name` and `--out` to change them) |
| paint a converted recording on its own | `python3 scripts/abstract/recorded/swirl.py --run --out ~/Desktop` |
| list every brush in the app          | `python3 scripts/abstract/brushes.py`                                                                                    |
| **Demo of the shapes**               | `python3 scripts/abstract/shapes.py --run --out ~/Desktop` (exact values, nothing random; no `--seed`)                   |
| **Demo of the clusters**             | python3 scripts/abstract/cluster.py --seed 3 --run --out ~/Desktop                                                       |
| **Demo of the trees**                | `python3 scripts/abstract/tree.py --run --out ~/Desktop/tree` (one random tree; `--count 3` paints three side by side; a random palette and seed each run, printed; add `--palette moss --seed 7` to repeat one) |
| **Demo of the paint styles**         | `python3 scripts/abstract/paint_styles.py --seed 2 --run --out ~/Desktop` (add `--brush "Name"`, default `Bristle Flat`) |
| **Run the tests** (fast, no app)     | python3 scripts/abstract/test_items.py                                                                                   |
| tests, listed one by one             | python3 scripts/abstract/test_items.py -v                                                                                |
| tests, also against the real app     | `python3 scripts/abstract/test_items.py --app`                                                                           |
| one group of tests                   | `python3 scripts/abstract/test_items.py TestCluster`                                                                     |
| one test                             | `python3 scripts/abstract/test_items.py TestPaintStyles.test_same_seed_same_mark`                                        |

- Everything that paints (`--run`) builds and starts `oxide-run` through cargo, so the first run after a code change is slow. Without `--run` the scripts only write the `.jsonl`, but they still start `oxide-run` once to read the brush list.
- Each painting writes `<name>.jsonl`, `.png` and `.oxide` into `--out` (default: the current folder). To paint a script yourself: `cargo run -q --release -p oxide-agent --bin oxide-run -- script.jsonl`.
- The Rust side (the commands behind these scripts) has its own tests: `cargo test` (see [[Oxide Progress]]).

## Recording a script in the app (2026-10-18)
The whole flow, step by step (record, convert, use in a conductor): [[Oxide Recording Workflow]].

Instead of writing commands by hand, paint them: the app writes down what you do as the same kind of `.jsonl` the conductors write.

1. Click **⏺ Record** at the left end of the status bar (or **File → Record Actions**). The status bar shows `⏺ REC · N strokes`.
2. Paint and work as usual.
3. Click **⏹ Stop** (or **File → Stop Recording and Save…**). A save dialog asks where to put the `.jsonl`. Cancel it and the recording keeps going.

Replay it: `cargo run -q --release -p oxide-agent --bin oxide-run -- recording.jsonl` (the first lines of the file say so too), or from Python: `commands.run_script(Path("recording.jsonl").resolve())`. The script doesn't export or save; add `commands.finish(png, oxide)` lines, or the two commands, to the end if you want files.

**How it starts:** if the painting is saved with no unsaved changes, the script begins with `open` (that file) and paints on top of it. Otherwise it begins with `new_painting` (same size, DPI, paper kind, depth and color), `set_paper` for the rest of the paper settings, and an `add_layer` for each extra layer; paint already on the layers is **not** in the script (a comment says so).

**What it writes:** only changes, right before the stroke or action that needs them. Drag a slider ten times between two strokes and you get one `set_brush` with the final values. A `# brush: <name>` comment marks each brush preset change.

| Recorded | As |
|---|---|
| Strokes (any painting tool, the eraser, smudge), with each point's pressure, after stroke smoothing | `stroke` (points `[x, y, pressure]`); strokes over 10 000 points are split |
| Strokes on a layer mask (no longer recorded: masks were taken out of the app 2026-11-15; old recordings still replay) | `stroke` with `target: "mask"` |
| Hatches | `hatch` with the rails, settings and seed (a hatch you redraw by changing a setting replaces the old one) |
| Tool, brush settings (size, opacity, loading, bristles, tip, ...), paint mode, color, MultiColored brush | `set_tool`, `set_brush`, `set_paint_mode`, `set_color`, `set_multicolor` |
| Layer panel changes: current layer, name, opacity, visibility, lock, lock transparency, tracing, blend, impasto depth, mask on/off, group name/opacity/visibility | `select_layer`, `set_layer`, `mask`, `set_group` |
| New/delete/move/duplicate/merge/clear layer, group/ungroup, mask add/apply/delete | the matching command |
| Selections (rect, ellipse, lasso, add/subtract/intersect), all, deselect, invert, feather, fill, clear | `select`, `selection` |
| Copy, cut, paste (Oxide's own copy), Transform (⌘T, and after paste or import) | `copy`, `cut`, `paste`, `transform_layer` |
| Import Image as Layer | `import_image` (the file path) |
| Dry, dry all, rewet, undo, redo | `dry`, `rewet`, `undo`, `redo` |
| Paper panel changes | `set_paper` |
| File → New or Open while recording | `new_painting` / `open` |

**Not recorded** (a `#` comment marks the spot where it matters): pen tilt and barrel rotation (a brush set to turn with the pen follows the stroke instead), images pasted from other apps, the mixing palette, the reference image window, the view (zoom, rotate, flip), the Dirty brush checkbox and Natural Colors (the replay keeps a dirty brush; when the app's brush is clean, the script adds a `set_color` to clean it). Colors are rounded to 8-bit hex.

The code: `crates/oxide-commands/src/recorder.rs` (what gets written, with its tests) and `crates/oxide-app/src/app/recording.rs` (the button, menu item and save dialog).

## Running a script inside the app: Import Script as Layer (2026-10-18)
**File → Import Script as Layer…** picks a `.jsonl` (a recording, or a script a conductor wrote) and paints it onto a **new layer** above the current one, named after the file. Dropping a `.jsonl` on the window does the same. One undo removes it.

- The script paints off to the side in its own session, on a blank canvas the size of your painting, so it doesn't touch your layers, brush or color.
- A script that paints several layers is merged into one (merging dries the paint). A script that paints one layer keeps its wet paint and thickness, so you can keep blending into it.
- No paper: only the paint comes in, on a transparent layer.
- If the script starts with `new_painting` of another size (the conductors use 1200 × 900), its paint is centered on your canvas and cropped if it's bigger. The status bar says so.
- `export`, `save` and `snapshot` lines are skipped, so importing never writes files.
- Lines that fail are skipped and the rest still paints; the status bar shows how many failed and the first error (with its line number).
- It runs while you wait, so a long script (a whole conductor painting) freezes the window for a few seconds.

The code: `crates/oxide-commands/src/script_layer.rs` (`paint_script`, with tests) and `import_script` in `crates/oxide-app/src/app/files.rs`.

## Turning a .jsonl into a Python function (2026-10-18)
`recordings.py` converts a script (one recorded in the app, or one a conductor wrote) into a Python module with **one function, named after the file**, that a conductor calls like an object:

```sh
python3 scripts/abstract/recordings.py ~/Documents/swirl.jsonl
# -> scripts/abstract/recorded/swirl.py
```

```python
from recorded import swirl

cmds += swirl.swirl()                                    # as painted, where it was painted
cmds += swirl.swirl(x=600, y=150, scale=0.5, rotation=90,
                    colors={"#2021A0": "#2E7D32"})       # moved, half size, turned, blue -> green
r = swirl.reach(0.5)                                     # how far it reaches from its middle, to place it
```

The function's inputs (all optional; nothing inside is random, following the conductor/object rule in [[Oxide Abstract Generator]]):

| Input | What it does |
|---|---|
| `x`, `y` | Where the **middle** of the strokes goes (default: where it was painted). The middle is the center of the box around every stroke point, `ORIGIN` in the file |
| `scale` | Size; 1 = as painted. Brush sizes and hatch spacing scale too; paint thickness (impasto) by the scale to the 4th power when smaller |
| `rotation` | Degrees clockwise around the middle. Stroke paths turn; a brush with a fixed tip angle keeps its angle (follow-stroke brushes turn with the stroke anyway). Rectangle and ellipse selections become lasso outlines |
| `colors` | `{recorded hex: new hex}` (case doesn't matter); `COLORS` in the file lists the recorded ones. Colors not in the dict stay |

**Another brush (2026-10-18):** every converted function also takes `brush=` (a brush dict or name) and lists `BRUSHES`, the brushes picked while recording. No brush: painted with the picked ones, exactly as set. A brush: every stroke with that preset, at the recorded sizes and paint settings (`recordings.with_brush`). Details in [[Oxide Recording Workflow]].

**A palette instead (2026-10-18):** every converted function also takes `palette=[hex, ...]`: each color it paints with becomes the palette color of the same lightness (`recordings.palette_swap`). `colors` wins over it.

**Picked colors are the defaults (2026-10-18).** The converted file lists `PICKED` (colors chosen while recording) and `UNPICKED` (`["#000000"]` if strokes were painted in the starting black without picking a color). A conductor calls `randomizers.recording_colors(rng, module, palette_colors)`: it returns `{}` when every color was picked (paint as recorded) and `{"#000000": <random palette color>}` otherwise. Details in [[Oxide Recording Workflow]].

The converted file also has `ORIGIN`, `REACH` (at scale 1), `SIZE` (the canvas it was recorded on) and `COLORS`, and the commands themselves, one per line, so you can read and edit them by hand. Comments from the recording (like `# brush: Bristle Flat`) are kept.

**Left out when converting** (they belong to the conductor): `new_painting`, `open`, `set_paper`, `export`, `save`, `snapshot`, the read-only commands, and layer commands **before the first stroke** (they set up the recording's own canvas, like naming its first layer). Later layer commands stay as recorded, so `select_layer` uses the recording's layer numbers.

**Added when converting** (fixed 2026-10-18, found with `kg`): a recording only writes what changed from how oxide-run starts (oils, black paint, each tool's default brush), so inside a conductor it used to paint with whatever brush and color the conductor used last. A converted function now **starts by setting oxide-run's starting brush** (`START_BRUSHES` in `recordings.py`, with oils, `paint_mix`, no MultiColored brush and black), and the first time it switches to another tool it resets that tool's brush too. So it paints the same wherever it's called, and black shows up in `COLORS` (`colors={"#000000": ...}` recolors it). An `--app` test checks `START_BRUSHES` against oxide-run's real defaults.

**Placing a recording from another canvas size** (how `abstract2.py` does it): `scale = 0.8 * min(width, height) / 2 / kg.reach()`, then `x, y = comp.anchor(kg.reach(scale), point)`. A recording made on a 3600 × 3600 canvas needs a scale like that on a 1200 × 900 one, or it lands off the canvas.

Sample: the original recording (left) and the same function called with `x=600, y=150, scale=0.5, rotation=90` and blue swapped for green (right):

![recording-as-function](Attachments/recording-as-function.png)

The code: `recordings.py` (`transform` moves, scales, turns and recolors; `bounds` and `reach` measure; `to_python` and `convert` write the file; `demo` is the command line of a converted file) and `commands.read_script` (reads a `.jsonl` back into a list, the opposite of `write_script`).

## The tests (`test_items.py`)
Python's built-in `unittest`, so nothing to install. **161 tests**: 148 fast ones (about 12 seconds, no app) and 13 that need the app (`--app`, about 45 seconds). The fast tests use a few made-up brushes (`STUB_BRUSHES`), so they don't need cargo. The tests write no files that stay (they don't export or save); one test writes a script into a temporary folder that is deleted straight away.

| Group | Tests | What it checks |
|---|---|---|
| `TestShapes` | 8 | Same inputs give the same commands; the brush, tool and color are set before the strokes; extra settings go on top of the brush; the outline is one closed stroke; fill adds rows under the outline; every point is within `reach` for every kind and rotation; rotation turns a square |
| `TestTree` | 11 | Same inputs, same commands; it paints exactly the strokes it is given (3 trunk + branches + dabs); the colors sent are the colors used; dabs are painted in the order given; the lean and the crown shift move the right parts; `reach` grows with the tree; random trees come from the palette and are sorted dark to light; `make_tree` stays on the canvas; a conductor's tuning reaches the tree's paint; random trees differ in every way, the wind blows both ways and the trunk always reaches the crown |
| `TestCluster` | 8 | Same inputs, same commands; one stroke per mark with the pressures sent; **exact marks land exactly where sent** (a ring of twelve on a circle); a mark's own color or the cluster's; settings passed on; `aspect` squashes the oval; `reach` and the label; random marks stay within reach |
| `TestPaintStyles` | 12 | Six styles; same seed, same mark; **the seed changes only the texture** (same number of commands); paint only (oils, `paint` mode); **options are obeyed** (exactly the hairlines and flecks asked for, for every style); no splatter when asked for none; **paint settings arrive** with only the small texture wander; defaults are used when none are sent; stays within `reach`; rotation and position move the mark; any brush works |
| `TestBackground` | 5 | Same inputs, same lines; color, paper kind and depth arrive; the seed changes only the wobble; the rows cover the canvas, overlap and run off its edges; names the brush and ends dry |
| `TestPoints` | 11 | The exact thirds, golden, diagonal and spiral points on 1200×900; the spiral winds in to its eye; every rule and mirror stays on the canvas; `mirror`; `pick_points` gives different points with a diagonal pair, and ordered; `nudge`, `fit` and `golden_sizes` |
| `TestPalettes` | 5 | Every palette is a list of hex colors (and there are more than 50); `load_palette` ignores case and keeps the file's spelling; an unknown palette stops with the names; `role_weights` are 60-30-10 and add up to 1; `luminance` |
| `TestComposition` | 9 | Same seed, same layout; the rule is one of the four and every point is on the canvas; a spiral's focal point is near its eye; **`anchor` keeps an object on the canvas** for many sizes and seeds, and goes to the point asked for; `clamp`; start points stay on the canvas and gather near the focal point; a flow path starts where asked and stays inside the margin; the flow changes smoothly |
| `TestCommands` | 6 | `brush_command`, `color_command`, `finish` (export, then save), `write_script` writes one line per command (comments as they are), `read_script` reads it back (and names the line that isn't a command), and `REPO` is where cargo runs |
| `TestRecordings` | 20 | `recordings.py`: **`shade` input** (`shade_swap` keeps each color's lightness in the shade's hue, black and white stay; `colors` wins over `shade`, which wins over `palette`; every recording in `recorded/` takes a `shade`); **paint thickness scales with `scale`** (by the 4th power when smaller, by the scale when bigger, at most 1; loading and length don't change); **`brush` input** (`picked_brushes` reads the `# brush:` lines; no brush = as recorded; a brush sent replaces every set_brush with that preset at the recorded size and paint settings, after the tool's starting brush, and the strokes stay the same); **`palette` input** (`palette_swap` matches colors by lightness, darkest to darkest, sharing when the palette is shorter; a converted function's `palette` maps only the colors it paints with, and `colors` wins over it); **picked and unpicked colors** (`color_use`: a set_color to the color in use isn't a pick; the eraser puts no color down; MultiColored colors and canvas picks count as picked) and `randomizers.recording_colors` (keeps picked, fills unpicked from the palette); **a converted function starts from oxide-run's starting brush** (oils, black, and each other tool's default brush the first time it switches to it); layer setup before the first stroke is left out; no values = no change; `x`, `y` put the middle there; `scale` scales paths, brush sizes and hatch spacing; `rotation` turns clockwise and makes a turned rectangle a lasso; `colors` swaps colors (any case); `reach`; file names become Python names; **a converted file gives back the recorded commands** (without the canvas and file commands) and moves them like `transform` |
| `TestFileLayout` | 3 | **Each conductor defines only its own logic** (`abstract.py`: `generate` and `main`; `abstract2.py` and `abstract4.py`: the same; `abstract3.py`: those and `_as_dict`); the conductors share one `cli`; each shared function lives in its own module (`palettes`, `composition`, `commands`, `makers`, `cli`) |
| `TestRandomizers` | 16 | Paint settings stay in their ranges; **loading and thickness cover 0 to 1**; every style's random options are accepted by that style; the slash leans both ways; counts are whole numbers; shape, cluster and background values work with their object files; same `rng`, same values; oils is the likeliest tool; `jitter_color`; `brushes.random_settings`; setting weights limit the randomness; loading leans low; a conductor's tuning reaches shapes, cluster marks and paint-style marks |
| `TestObjectFilesDoNotRandomize` | 4 | **The rule of the design** (see "Conductors and objects" in [[Oxide Abstract Generator]]): with every global `random` function replaced by one that fails, every object file still works (so none uses the global generator); `shapes` and `cluster` don't import `random`; the object files don't import `randomizers`; the old `random_*` functions are not in them |
| `TestConductor` | 7 | Same seed, same painting; the parts come in order; the paint-mark count is within `MARK_COUNT` and styles don't repeat with 6 or fewer; everything but splatter stays on the canvas (25 seeds); every command is well formed; works on other canvas sizes; the `make_*` functions (in `makers.py`) send values to the objects |
| `TestAbstract2` | 7 | the fall trees get their own size (from `falltree1`'s reach) and stay on the canvas; Same seed, same painting; background, then `PLANT_COUNT` plants on the "Plants" layer, then export and save (the header says the count); each plant is `plant1` as recorded at one size; plants stay on the canvas and turn up in all four quarters (25 seeds); a plant bigger than the canvas is centered; the command line lists the palettes |
| `TestAbstract4` | 5 | Same seed, same painting; background, then `MARK_COUNT` marks on the "Marks" layer, then export and save (the header says the count); each mark is `mark1` in shades of a palette color (named in its comment) at one size and stays on the canvas (10 seeds); the command line lists the palettes |
| `TestAbstract3` | 7 | Same seed, same painting; the number of trees is random, in range, and the header says it; sky, ground, trees, then export and save, in that order; the ground is never the sky color; far trees are hazed toward the sky; works on other canvas sizes |
| `TestGround` | 3 | The ground paints only below the horizon and reaches the bottom; same inputs, same commands; the random ground avoids the sky color |
| `TestAgainstTheApp` (`--app`) | 13 | `plant1` painted with every sixth brush in the app's list is accepted; `recordings.START_BRUSHES` match oxide-run's real starting brush for every tool; the brush list is real; `run_script` reports success and failure; real commands for shapes, every shape tool, random and exact clusters, every style with six brushes, random styles with random paint, the background on every surface, twelve whole paintings and eight from the second conductor, and that both command lines write a script named for their conductor: the app must accept every command |

- **The tests have teeth:** I checked that making a style use the global random generator (in memory) makes the rule test and the same-seed test fail, and that each failing style is reported by name.
- **If a test fails after a change:** read its name; it says what promise broke. For example `test_options_are_obeyed` failing for `block` means the block no longer paints the number of hairlines or flecks it was sent.
- **Adding a test for a new item:** add a class to `test_items.py` (and a case to `TestAgainstTheApp` if it should be checked against the real app). A new object file should also be added to the `TestObjectFilesDoNotRandomize` lists.
- **Not tested yet:** the four stroke layers (Ground, Shapes, Marks, Accent) in `abstract.py`, because they are switched off (`STROKE_LAYERS = False`).

## Painting an exact tree (every input by hand, 2026-10-18)
`tree.Tree` has no command-line flags; a conductor (or a short script like this one, run from the repo root) sends it every value. This one was run and paints a leaning trunk with three branches, three leaf dabs and one dry smear (the crown is only four dabs, so you can see each part). The output is only as random as you make it: nothing here is random except the `seed`-driven stroke texture.

```python
import sys
sys.path.insert(0, "scripts/abstract")
import pathlib

import brushes, commands, tree

brush = next(b for b in brushes.list_brushes() if b["name"] == "Bristle Flat")

t = tree.Tree(
    brush=brush,                                   # a brush dict from list_brushes()
    x=450, y=560,                                  # the BASE of the trunk, in canvas pixels
    height=420,                                    # base to the top of the crown
    colors={"light": "#D9B26B", "dark": "#1C2433"},  # lit trunk side; shadow side + branches
    trunk_width=40,                                # trunk width in pixels
    lean=12,                                       # degrees; positive tips right
    bow=0.06,                                      # trunk bend, share of its length
    crown_width=420,                               # crown width in pixels
    crown_shift=0.1,                               # crown sideways from the trunk top, share of crown_width
    trunk_share=0.55,                              # how much of the height is trunk
    crown_height=0.6,                              # crown height, share of height
    branches=[                                     # t, angle, length, bend, width
        {"t": 0.7, "angle": -50, "length": 0.28, "bend": 0.1, "width": 7},
        {"t": 0.85, "angle": 40, "length": 0.30, "bend": -0.1, "width": 6},
        {"t": 1.0, "angle": 5, "length": 0.22, "bend": 0.05, "width": 5},
    ],
    dabs=[                                         # u, v, length, width, heading, color, dry, roundness
        {"u": -0.5, "v": 0.3, "length": 0.08, "width": 10, "heading": -0.3, "color": "#1C2433", "dry": 0.2, "roundness": 0.4},
        {"u": 0.0, "v": 0.0, "length": 0.09, "width": 11, "heading": -0.2, "color": "#6F7D2A", "dry": 0.2, "roundness": 0.4},
        {"u": 0.4, "v": -0.3, "length": 0.08, "width": 10, "heading": -0.4, "color": "#C9A227", "dry": 0.2, "roundness": 0.4},
        {"u": 0.9, "v": -0.1, "length": 0.25, "width": 14, "heading": 0.2, "color": "#1C2433", "dry": 0.9, "roundness": 0.3},
    ],
    paint={"loading": 0.9, "thickness": 0.3, "opacity": 0.95},  # any paint setting; the rest use the defaults
    seed=1,                                        # texture only
)

cmds = [{"command": "new_painting", "width": 900, "height": 600},
        {"command": "set_paper", "color": "#E9E4D8", "kind": "panel", "depth": 0.1}]
cmds += ["# " + t.label] + t.commands() + [{"command": "export", "path": "/tmp/exact-tree.png"}]
commands.write_script(cmds, "exact-tree.jsonl")
commands.run_script(pathlib.Path("exact-tree.jsonl").resolve())
```

What each input means, and its range, is in [[Oxide Abstract Generator]] ("Trees"). Leave `crown_shift`, `trunk_share`, `crown_height` and `paint` out to use the defaults (0, 0.6, 0.64 and the paint-style defaults). For random values instead, call `randomizers.tree_args(...)` and send its dict: `tree.Tree(x=450, y=560, **args)`.
