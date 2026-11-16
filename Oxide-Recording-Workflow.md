Back to [[Oxide|Home]] · See also [[Oxide Abstract Commands]] (every command, and the full lists of what is recorded and converted) · [[Oxide Abstract Generator]] (conductors and objects) · [[Oxide Abstract2]] (the first conductor that uses a recording)

How to paint a mark by hand in Oxide and have a conductor paint it for you: **record** it in the app, **convert** it to a Python function, and **call** that function from a conductor. The example throughout is `kg` (the letters "KG"), which `abstract2.py` painted as its last step until 2026-10-18; `abstract2.py` now paints `plant1` a set number of times (see [[Oxide Abstract2]]). Written 2026-10-18.

```
 Oxide app                    recordings.py                    a conductor
 ─────────                    ─────────────                    ───────────
 ⏺ Record → paint → ⏹ Stop  →  kg.jsonl → recorded/kg.py   →  from recorded import kg
 (saves kg.jsonl)             (one function: kg(...))          cmds += kg.kg(x, y, scale, colors=...)
```

![abstract2-kg-swan-7](Attachments/abstract2-kg-swan-7.png)
*The result: `abstract2.py --palette swan --seed 7`, with "KG" painted last in a palette color.*

## Step 1: Record it in the app
1. Open Oxide. **Start a new painting** for the recording: what's already on the canvas isn't saved in the script, so a blank canvas keeps it simple. Any size works; the conductor scales it later.
2. Click **⏺ Record** at the left end of the status bar (or **File → Record Actions**). The status bar turns into `⏹ Stop` and `⏺ REC · N strokes`.
3. Paint the mark. Every stroke is saved with its pen pressure, along with the tool, brush, color, layer and paper changes you make. Undo works: the script undoes too.
4. Click **⏹ Stop** (or **File → Stop Recording and Save…**) and choose where to save the `.jsonl` (for example `~/Desktop/kg.jsonl`). The file name becomes the function's name, so pick a short name with letters, numbers and underscores. If you cancel the dialog, it keeps recording.

**Tips for marks a conductor will use**
- **Pick colors, or don't, on purpose.** Colors you **pick** while recording are kept: the conductor paints them as you chose them. If you paint **without picking a color** (in the black Oxide starts with), the conductor fills that black in with a random palette color each time. So: pick colors for a mark that should always look the same (like `plant1`), leave it black for a mark that should take the painting's palette (like `kg`). Picking black on purpose doesn't count as a pick (it's already the color), so choose a near-black like `#131312` if you want black to stay.
- **Keep it on one layer** unless you need more: the conversion keeps later layer commands as recorded, and they refer to the recording's layer numbers, which mean something else inside a conductor's painting.
- **Brushes are fine:** the brush settings are saved, and the converted function sets them itself, so the mark looks the same wherever it's called. A brush that turns with the pen's tilt is recorded as one that follows the stroke.
- **Not recorded:** pen tilt and barrel rotation, images pasted from other apps, the mixing palette, and the view (zoom, rotate, flip). The full list is in [[Oxide Abstract Commands]] ("Recording a script in the app").

## Step 2: Check the recording (optional)
Two ways to see what you recorded:
- **In the app:** **File → Import Script as Layer…** (or drop the `.jsonl` on the window) paints it onto a new layer of the open painting. One ⌘Z removes it.
- **From the terminal:** add an export line to the end of the `.jsonl`, then run it:
  ```sh
  echo '{"command": "export", "path": "/Users/kevingaddy/Desktop/kg.png"}' >> ~/Desktop/kg.jsonl
  cd /Users/kevingaddy/Documents/Rust/Oxide
  cargo run -q --release -p oxide-agent --bin oxide-run -- ~/Desktop/kg.jsonl
  ```
  (The conversion in step 3 leaves `export` and `save` lines out, so it's fine to leave this in.)

## Step 3: Convert it to Python
From the repo root:
```sh
python3 scripts/abstract/recordings.py ~/Desktop/kg.jsonl
# -> scripts/abstract/recorded/kg.py
```
Options: `--name NAME` for another function and file name, `--out FOLDER` for another folder (default `scripts/abstract/recorded/`).

Paint the converted file on its own to check it: `python3 scripts/abstract/recorded/kg.py --run --out ~/Desktop` (it paints on the canvas size you recorded on).

**What the file holds** (open `recorded/kg.py` to see it):

| Name | What it is |
|---|---|
| `kg(x=None, y=None, scale=1.0, rotation=0, colors=None)` | The function. Returns the list of commands that paint the mark |
| `reach(scale=1.0)` | How far the paint reaches from its middle at that scale, in pixels, to place it on the canvas |
| `ORIGIN` | The middle of the strokes (the center of the box around them), where it was painted |
| `SIZE` | The canvas it was recorded on, for example `(3600, 3600)` |
| `COLORS` | The colors it uses: the keys you can swap with `colors` |
| `PICKED` | The colors you picked while recording: painted as they are by default |
| `BRUSHES` | The brushes you picked while recording, by name (from the app's `# brush: <name>` lines), for example `['Bristle Flat']`; `[]` if you painted with the starting brush |
| `UNPICKED` | `["#000000"]` if some strokes were painted without picking a color, else `[]`: the conductor fills these from its palette |
| `REACH` | `reach()` at scale 1 |

The function's inputs:

| Input | What it does |
|---|---|
| `x`, `y` | Where the middle of the mark goes. Leave them out to paint it where it was painted |
| `scale` | Size: 1 = as painted. Brush sizes scale too, and paint thickness (impasto) by the scale to the 4th power when smaller, so a smaller copy looks like the original shrunk. Loading, oiliness and opacity stay as recorded |
| `rotation` | Degrees clockwise around the middle. The stroke paths turn; a brush with a fixed tip angle keeps its angle |
| `colors` | `{recorded hex: new hex}`. Colors not in the dict stay as recorded |
| `brush` | A brush dict from `brushes.list_brushes()` (or just its name, `"Round Hard"`): every stroke is painted with it instead, at the recorded sizes and paint settings (opacity, loading, oiliness, thickness). Leave it out to paint with the brushes picked while recording (`BRUSHES`), exactly as they were set, tweaks included |
| `palette` | A list of hex colors (a conductor's `palette["colors"]`). Every color the recording paints with becomes the palette color of the **same lightness**: both are sorted dark to light and matched along that line, so the darkest recorded color gets the palette's darkest, the lightest its lightest. Several recorded colors share a palette color when the palette is shorter. Nothing random. `colors` wins over `palette` for the colors it names |

**What the conversion changes**
- **Leaves out** what belongs to the conductor: `new_painting`, `set_paper`, `export`, `save` (and `open`, `snapshot`, the read-only commands), plus layer commands before the first stroke, which only set up the recording's own canvas.
- **Adds a start:** the function first sets the tool, brush and color the recording began with (oils, black, the default brush), and resets each other tool's brush the first time it switches to it. Without this, the mark would paint with whatever brush the conductor used last.
- **Nothing in it is random.** It follows the rule for object files: the conductor decides every value (see "Conductors and objects" in [[Oxide Abstract Generator]]).

**Converting again overwrites the file.** If you change `kg.py` by hand, save it under another name first, or convert with `--name`.

## Step 4: Use it in a conductor
This is what `abstract2.py` does. Four small pieces:

**1. Import it** (at the top, with the other imports):
```python
from recorded import kg
```

**2. Add a switch** (with the conductor's other constants) for anything you'll want to adjust:
```python
# How big kg is: how far it reaches from its middle, as a share of half the canvas's
# shorter side (1 = it just fits).
RECORDING_SIZE = 0.8
```

**3. Paint it** in `generate`, before the `finish(...)` line (and import `recording_colors` from `randomizers`):
```python
    # Last, on its own layer: the kg recording, scaled to RECORDING_SIZE, placed by pick_place (kept on
    # the canvas by anchor). Colors picked while recording stay; strokes painted without picking one
    # get a random palette color (recording_colors).
    scale = RECORDING_SIZE * min(width, height) / 2 / kg.reach()
    x, y = comp.anchor(kg.reach(scale), point=pick_place(rng, comp))
    swap = recording_colors(rng, kg, colors)
    painted_in = ", ".join(swap.values()) or "its recorded colors"
    cmds += [f"# Recording: kg in {painted_in}", {"command": "add_layer", "name": "Recording"}]
    cmds += kg.kg(x=x, y=y, scale=scale, colors=swap)

    # Finish by exporting a PNG and saving the editable .oxide file.
    return cmds + finish(png_path, oxide_path)
```
What each line does:
- **`scale`**: a recording made on another canvas size needs scaling. `kg` was painted on 3600 × 3600 and reaches 917 px from its middle; on a 1200 × 900 canvas, `0.8 * 900 / 2 / 917` is about 0.39, so it reaches 360 px. Without this it would land off the canvas.
- **`comp.anchor(...)`**: picks the spot. `pick_place` gives a strong point of the composition (or anywhere, see `STRONG_POINT_SHARE`), and `anchor` nudges it and moves it in just far enough that the whole mark (its `reach`) stays on the canvas. To put it somewhere exact instead, pass your own `x, y`, for example `x, y = width / 2, height / 2`.
- **`recording_colors(rng, kg, colors)`** (in `randomizers.py`, since it's random): keeps the colors you picked while recording (`kg.PICKED`) and gives each unpicked one (`kg.UNPICKED`, the starting black) a random palette color. `kg` was painted without picking a color, so it gets `{"#000000": <a palette color>}`; `plant1` picked all 13 of its colors, so it gets `{}` and paints as recorded. To recolor picked colors too, send your own dict, for example `colors={"#BD6153": accent}`.
- **Or hand it the palette:** `plant1.plant1(x=x, y=y, scale=scale, palette=colors)` repaints the whole recording in the painting's palette, keeping its light and shadow (darkest to darkest). This is what `abstract2.py` does for `plant1`. Use it for a mark whose colors should follow the painting; leave it out to keep the recorded colors.
- **Or one color, in shades** (Kevin, 2026-10-19): `mark1.mark1(x=x, y=y, scale=scale, shade=rng.choice(colors))` repaints every recorded color in the hue of that one color, each keeping its **own lightness** (`recordings.shade_swap`): a one-color version, dark parts still dark and light parts still light. Black and white stay black and white. Note that the result is about as light as the recording, so the chosen color itself may not appear as it is. `shade` wins over `palette`, and `colors` wins over both (`recordings.color_swap`). Every converted function has it, including the ones converted before (they were patched).

![recording-shade-mark1](Attachments/recording-shade-mark1.png)
*`mark1` as recorded (top left); with `palette=moss` (middle left); with `shade=` moss's green `#4F7329` (bottom left), blue `#2E6B8F` (top right) and moss's red `#C0392B` (middle right); and `plant1` with `shade="#2E6B8F"` (bottom right).*
- **Brushes work like colors:** with no `brush`, the recording paints with the brush you picked (and any changes you made to it in the app). Send one to paint it with another: `plant1.plant1(x=x, y=y, scale=scale, brush=brush)`, where `brush` comes from the conductor (for example `brushes.random_brush(rng, brush_list)`, so the randomness stays in the conductor). The swap changes the brush's shape (preset) only: the recorded sizes and paint settings stay, and the tool's starting brush comes first, so grain and pressure don't carry over from the conductor's last brush. Thin, light strokes depend most on the brush: in the sample below, the plant's stem is shorter with Round Hard and almost gone with Sponge.

![recording-brush-swap](Attachments/recording-brush-swap.png)
*`plant1` as recorded (Bristle Flat), then `brush="Round Hard"` and `brush="Sponge"`.*

- **Each recording needs its own `scale` and place**, worked out from its own `reach()`: reusing another recording's `x, y, scale` sizes it wrong and can push it off the canvas.
- **`add_layer`** keeps the mark on its own layer, above everything else, so it doesn't smear into wet paint below and you can hide it in the `.oxide` file.

**4. Order matters for seeds.** Every `rng` call uses up random numbers, so the same seed paints the same painting only as long as the calls come in the same order. Adding the recording **at the end** (as here) keeps everything before it as it was for each seed; putting it in the middle changes what comes after.

**Variations**
- Turn it at random: `kg.kg(x=x, y=y, scale=scale, rotation=rng.uniform(-30, 30), colors=...)`. Ask `kg.reach(scale)` first; turning doesn't change the reach.
- Paint it several times: put the four lines in a loop, each time with its own `pick_place` and color.
- Exact values: send fixed numbers for an exact effect (`kg.kg(x=600, y=450, scale=0.3)`); nothing inside picks values for you.
- Several recorded colors: send a dict with each one, for example `colors={"#000000": dark, "#C2151B": accent}`.

**Why thickness scales (2026-10-18):** thick paint is built up in fixed height units, and the light shades it by its slope from one pixel to the next. Painted smaller, the same height over fewer pixels makes steeper, shinier ridges; where strokes pile up, the paint reaches the engine's height limit; and your original, seen shrunk, averages its fine ridges away. So a small copy looked dark, shiny and heavily loaded although the loading was the same. `scale` now thins the paint **by the scale to the 4th power when smaller** (by the scale when bigger, at most 1). The power was matched by eye: at 0.39× (`falltree1`) the 1st, 2nd and 3rd powers still left a glossy crown; the 4th looks like the recording. Loading, length, oiliness and opacity always stay as recorded.

**Give each recording its own size.** Work out `scale` from that recording's own `reach()`. Reusing another recording's scale can make it tiny, and at a few pixels across the brush can't make hairs or steps thinner than half a pixel, so the paint piles up into a lump whatever the settings:

| Recorded (shrunk) | At `plant1`'s scale (about 40 px) | Own size, before the thickness fix | Own size, now |
|---|---|---|---|
| ![falltree1-original](Attachments/falltree1-original.png) | ![falltree1-at-plant1-scale](Attachments/falltree1-at-plant1-scale.png) | ![falltree1-own-scale-thickness-linear](Attachments/falltree1-own-scale-thickness-linear.png) | ![falltree1-own-scale-thickness-fixed](Attachments/falltree1-own-scale-thickness-fixed.png) |

## Step 5: Test it
`test_items.py` has a test for each conductor. For `abstract2.py`, `TestAbstract2.test_the_kg_recording_is_painted_last_on_the_canvas_in_a_palette_color` checks, over 20 seeds, that the recording comes last before export and save, has its 5 strokes on its own layer, uses one palette color, and stays on the canvas (`recordings.bounds` gives the box around its strokes). Copy that test for a new conductor, and add the new switch to the test class's `PINNED` dict so experimenting with it doesn't break the tests.

```sh
python3 scripts/abstract/test_items.py TestAbstract2       # this conductor's tests
python3 scripts/abstract/test_items.py                     # all the fast tests
```

## Step 6: Run the conductor
```sh
python3 scripts/abstract/abstract2.py --palette swan --seed 7 --run --out ~/Desktop/abstract2
```
The first line of the script says what it made; the recording's comment line says which color it got (`# Recording: kg in #4F6FAF`).

## When something's wrong
| What you see | Why, and what to do |
|---|---|
| The mark isn't in the painting | It's off the canvas: a recording from a bigger canvas needs `scale` (see step 4). Check `kg.SIZE` and `kg.reach()` |
| It paints with the wrong brush or color | It was converted before 2026-10-18's fix. Convert it again (step 3) |
| The background layer is renamed "Layer 1" | Same: convert it again |
| `ModuleNotFoundError: No module named 'recorded'` | Run the conductor from the repo root as in step 6, or check that `scripts/abstract/recorded/__init__.py` exists (the converter makes it) |
| Strokes look thinner or coarser than in the app | Brush sizes scale with `scale`; a small scale makes thin lines. Raise `RECORDING_SIZE`, or record the mark smaller in the app |
| Your edits to `kg.py` are gone | Converting again overwrites the file (step 3) |
| A line in the recording fails in oxide-run | `Import Script as Layer` in the app shows the first failing line and its number |

## The pieces, and where they live
| Piece | File |
|---|---|
| Record button, menu item, save dialog | `crates/oxide-app/src/app/recording.rs` |
| What gets recorded | `crates/oxide-commands/src/recorder.rs` |
| Import Script as Layer | `crates/oxide-commands/src/script_layer.rs`, `crates/oxide-app/src/app/files.rs` |
| The converter and `transform` | `scripts/abstract/recordings.py` |
| Reading a `.jsonl` in Python | `commands.read_script` in `scripts/abstract/commands.py` |
| Converted recordings | `scripts/abstract/recorded/` |
| The example conductor | `scripts/abstract/abstract2.py` |

## Open ideas
- `randomizers.recording_args` and `makers.make_recording`, so any conductor can pick a recording, size, place, turn and recolor it at random with one call (like `make_cluster`).
- A conductor that picks from several recordings at random.
