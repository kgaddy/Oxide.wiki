Back to [[Oxide|Home]] · See also [[Oxide Feature List]] · [[Oxide Paper & Canvas Surfaces]] · [[Oxide Progress]]

Oxide can open `.reb` paintings, a layered zip format written by another natural-media painting app, and turn them into Oxide paintings you can keep working on.

## How to use it

- **In the app:** File → Open (the dialog shows `.oxide` and `.reb`), or drop the `.reb` on the window or the Dock icon.
- **From an agent or script:** the `open` command / MCP tool takes a `.reb` path too.

The painting opens as a new, **unsaved** Oxide painting. Save asks where to put the `.oxide` file, and the original `.reb` is never written to.

## What comes across

| From the `.reb` | In Oxide |
|---|---|
| Canvas size | Same size in pixels |
| Paper color | Paper color |
| Paper name and texture strength | Paper kind picked from the name (rough, cold press, hot press, canvas, …) and depth from the strength |
| Layers, bottom to top | Layers in the same order |
| Layer name, opacity, visibility, lock, lock transparency, blend mode | Same settings |
| The active layer | The current layer |
| Layer colors | Dry and wet paint, placed exactly where they were |
| Wetness map | Wet paint (best guess, see below) |
| Thickness map | Impasto relief (best guess, see below) |

Not imported: the deckled paper border, stencils, perspective and ruler guides, the paper texture tile (Oxide uses its own paper of the matching kind), and the `masked` layer flag (probably "clip to the layer below", which Oxide doesn't have yet).

## Wet paint and thickness are best guesses

The file format isn't documented, so these two were worked out by looking at real files. They may need tuning.

- **Wetness:** each pixel has a wetness of 0–255. Oxide splits the pixel into wet paint over dry paint in that proportion, so it looks exactly the same but the wet part still blends with the next stroke. A layer saved without drying comes in almost entirely wet.
- **Thickness:** each pixel has a thickness of up to about 800 units, with typical strokes around 100. Each stroke is stored as a flat-topped step. The source app renders thickness very subtly: paper grain shows through and there are no ridges. Oxide's lighting turns the steps into hard embossed outlines, so the importer does two things:
  1. It smooths the map (`RELIEF_BLUR`, a radius of 3 pixels, three box-blur passes).
  2. It multiplies the result by `RELIEF_SCALE` (1/5000), so typical strokes become about 0.02 relief: just a hint of body.

  The wet share of the relief follows the wetness.

How the thickness setting was tuned on a real painting, compared against a screenshot from the source app:

| Scale, smoothing | Result |
|---|---|
| 1/200, none | Heavy impasto everywhere |
| 1/1000, none | A hard embossed edge around every stroke |
| 1/1000, radius 6 | Soft bumps that the original doesn't have |
| 1/2500, radius 4 | Faint bumps; the paper grain is partly filled in |
| 1/5000, radius 3 | Close to the original (chosen) |
| No thickness | Also close, but strokes have no body at all |

To tune them, change `RELIEF_SCALE`, `RELIEF_BLUR` or the wetness mapping in `crates/oxide-commands/src/reb.rs`.

## The file format

A `.reb` is a zip archive:

```text
artwork.xml            canvas size, paper, layer list (bottom first), guides
layerN.png             a layer's colors: 8-bit RGBA, straight alpha
layerN_flow.dat        wetness, one byte per pixel
layerN_structure.dat   thickness, one or two bytes per pixel
paper.png              256×256 grayscale paper texture tile
canvas.png             a small thumbnail of the whole painting
```

- **Layer PNGs** are cropped to the painted area. A PNG text chunk with the keyword `offset` and the value `"x y"` gives where the crop's top-left corner sits on the canvas. With no chunk, the PNG starts at the canvas's top-left.
- **`.dat` files** start with a 4-byte tag:
  - `ZERO`, then a u32 count: all zeros.
  - `BBOX`, then six big-endian u32 values (x0, y0, x1, y1 inclusive, grid width, grid height), then a type tag, a u32 count and the values for just that box.
  - A bare type tag, a u32 count and values for the whole grid.

  The type tags are `UCHA` (u8) and `UI_2` (big-endian u16).
- **The thickness grid** is the canvas size. **The wetness grid** has a 4-pixel border on every side, so it's 8 pixels wider and taller than the canvas.
- **Paper color** is written `#AARRGGBB`.

The importer lives in `crates/oxide-commands/src/reb.rs`. Its tests build small `.reb` files in memory and check that offsets, wetness, thickness and layer settings come through, and that a partly wet pixel looks the same after it's split.
