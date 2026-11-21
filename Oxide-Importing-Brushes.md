Back to [[Oxide|Home]] · See also [[Oxide Tools & Brush Properties]] · [[Oxide Feature List]]

How to import brushes from Photoshop, Procreate, GIMP and plain images into Oxide.

## What you can import

| File | From | What comes across |
|---|---|---|
| **.abr** | Photoshop brush packs | Every sampled tip in the pack, with its name, spacing, roundness and angle, plus angle jitter, size jitter and scatter when the brush uses them |
| **.brush** | Procreate (one brush) | The brush's tip shape and name, plus spacing and jitter when the file gives them |
| **.brushset** | Procreate (a pack) | One tip per brush, in the pack's own order |
| **.gbr** | GIMP | One tip |
| **.gih** | GIMP | One tip with several variations (each dab picks one at random) |
| **PNG, JPEG, TIFF, WebP, BMP** | Any image | The image as a tip. Black on white, white on black or a transparent background all work |

Oxide imports the **tip**: the shape that is stamped along your stroke. It does not copy the other app's whole brush engine, so some things stay behind:

- **Pressure and tilt curves** are not imported. Set them in Oxide's [[Oxide Shared Brush Settings|brush settings]].
- **Textures and grain** (Procreate's grain, Photoshop's texture and dual brush) are not imported. Oxide has its own paper grain: see [[Oxide Paper & Canvas Surfaces]].
- **Photoshop brushes that have no image** (the "computed" round and soft brushes) are skipped. Oxide's own round brush already does that job.
- **Color, wetness and mixing** always come from Oxide's paint, not from the file.

## How to import

Any of these ways works, and you can pick several files at once:

1. **File → Import Brushes…** (just under Import Script as Layer), or **Brush Creator → Shape & Grain → Import brushes…**. A file-open window shows only brush files (`.abr`, `.brush`, `.brushset`, `.gbr`, `.gih`) and starts in your Downloads folder, then remembers the last folder you used. Pick one or several.
2. **A picture as a tip:** **Brush Creator → Shape & Grain → Picture as tip…** opens the same kind of window, showing pictures (PNG, JPEG, TIFF, WebP) instead.
3. **Drag the files onto the Oxide window.** An overlay tells you what will happen.
4. **Agents:** the `import_tip` command takes a file path. See [[Oxide AI Agent Control]].

## After importing

Brushes come in **as they are**: Oxide uses what the file says and doesn't ask you to set anything up. Change them afterwards in the Brush Creator.

- The first imported tip becomes your **current tip**, and it takes the spacing, roundness, angle and jitter from its file.
- Every imported tip is also saved as a **brush preset**, in a group named after the file, for example **Imported: Foliage**. Pick it from the brush presets like any other. To tidy them up, right-click a brush → **Move to group**, then choose a group or **New group…** and type a name. **Delete brush** removes it.
- All tips also appear in the Brush Creator's **Tip** menu, after the built-in tips.
- Tips are kept between sessions, so you import a file once.
- **Remove tip** in the Brush Creator deletes an imported tip.

## Tips for good results

- **Spacing:** texture-like tips (foliage, sponge, splatter) need wide spacing, around 0.25 to 0.7, or the stamps fill each other in. Files that carry a spacing are used as they come; for the rest, Oxide starts at 0.25.
- **Names:** many packs name their tips "1", "2", "3". Oxide then calls them "<file> 1", "<file> 2" and so on.
- **Big tips** are cropped to the painted part and scaled down to at most 512 pixels on the long side.
- **Jitter:** if every stamp looks the same, raise **Jitter** in the Brush Creator (angle, size or scatter).
- **Several variations** (from a `.gih`) show as "N variations" in the Brush Creator.

## If something doesn't work

- **"No brush tips found"**: the file has no tip images. This is normal for Photoshop packs made only of computed brushes.
- **"This .abr file is version N, which Oxide can't read yet"**: only Photoshop brush files of version 1, 2 and 6 to 10 are supported.
- **"Not a Procreate brush file"**: a `.brush` or `.brushset` is a zip file, so a damaged download or a renamed file shows this.
- **The tip is inverted** (a hole where paint should be): this only happens with images. Use a version with a transparent background, or with the paint clearly different from the border.
- **Spacing or jitter looks off for a Procreate brush:** Oxide reads these settings from the file on a best-effort basis. Adjust them in the Brush Creator.
