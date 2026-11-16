Back to [[Oxide|Home]] · See also [[Oxide Abstract2]] (the same idea with `plant1`) · [[Oxide Recording Workflow]] (how a recording becomes a function) · [[Oxide Abstract Commands]] · [[Oxide Progress]]

`scripts/abstract/abstract4.py` is the **fourth conductor** (2026-10-19, Kevin: "in abstract4 can you make a call for n number of times for mark1"). It paints **a background, then `mark1` `MARK_COUNT` times at random places**, all the same size, **each in shades of one random palette color** (since 2026-10-19, below), with the brushes it was recorded with. It is built like [[Oxide Abstract2]].

![abstract4-mark1-swan-7](Attachments/abstract4-mark1-swan-7.png)
*`abstract4.py --palette swan --seed 7`, before the palette was passed: eight `mark1`s in their recorded colors (some land on top of each other).*

![abstract4-mark1-palette-moss-7](Attachments/abstract4-mark1-palette-moss-7.png)
*`--palette moss --seed 7`, with `palette=colors` (before `shade`): each recorded color becomes the moss color of the same lightness. The green parts nearly vanish into the green background.*

![abstract4-mark1-shade-moss-7](Attachments/abstract4-mark1-shade-moss-7.png)
*`--palette moss --seed 7` now: each mark in shades of one moss color (red, gold or green). The places changed from the render above, because picking the shade takes a draw from `rng`.*

## What it paints
1. **The background:** a solid coat of a random palette color with a random brush and paper (`make_background`).
2. **The marks:** `mark1` (`recorded/mark1.py`, a long flat mark in oranges and tans, Sponge and Dry Brush), `MARK_COUNT` times on one layer, "Marks":
   - **Where:** a random place anywhere on the canvas, kept fully on it. `mark1` is long and flat (about 6 times wider than tall), so it is kept on by **its own box** (half its width or height, plus its widest brush, from each edge), not by its `reach`. The reach is a circle, and it would hold the marks to a band across the middle.
   - **Size:** all the same, set by `MARK_SIZE`, from `mark1`'s own `reach()`.
   - **Colors:** each mark picks one random color from the palette sent with `--palette` (`shade=rng.choice(colors)`), and every recorded color is repainted in that color's hue, keeping its own lightness (`recordings.shade_swap`). The comment names it: `# Mark at (256, 222) in shades of #C0392B`. Kevin asked first for the palette ("if you pass a palette, it would use that instead of the default color in the mark", `palette=colors`), then for this, on 2026-10-19.
   - **Brushes:** as recorded (`mark1.BRUSHES`).
   - A `dry` after each, so a mark painted over another doesn't smear into its wet paint.

The first line of each `.jsonl` says what it made (`# Abstract4: palette swan, seed 7, 8 marks`), and each mark has a comment with its place (`# Mark at (256, 222)`).

## The constants (top of the file)
| Constant | Default | Meaning |
|---|---|---|
| `MARK_COUNT` | `8` | how many marks: the "n" |
| `MARK_SIZE` | `0.5` | how big each mark is: how far it reaches from its middle, as a share of half the canvas's shorter side (1 = one mark just fits the canvas) |

**To change it:** in the `mark1.mark1(...)` line, take out `shade=shade` to paint the marks in their recorded colors, use `palette=colors` instead for the whole palette by lightness, pick `shade` once before the loop for one color for every mark (see [[Oxide Recording Workflow]]), or add `brush=...` for another brush (see [[Oxide Recording Workflow]]). For a random size or lean per mark, draw a `scale` or `rotation` from `rng` inside the loop (a rotated mark would need its box worked out again, or the reach instead).

## Run it
The header comment of `abstract4.py` lists every command from a recording to a painting (Kevin, 2026-10-19): record in the app, check it with `oxide-run`, convert it with `recordings.py` and paint its demo, run this conductor (palette, seed, count, size, list palettes), and run the tests.
```
python3 scripts/abstract/abstract4.py                       # random palette and seed
python3 scripts/abstract/abstract4.py --palette swan --seed 7 --run
python3 scripts/abstract/abstract4.py --count 5 --run --out ~/Desktop/abstract4
```

## Checked (2026-10-19)
- `TestAbstract4` (5 tests): same seed, same painting; the header says the count; background, then `MARK_COUNT` marks on the "Marks" layer, then export and save; changing `MARK_COUNT` changes the number; each mark is exactly `mark1` in shades of a palette color at the one size, and its comment names that color and stays on the canvas (10 seeds); the command line lists the palettes. `TestFileLayout` keeps `abstract4.py` to `generate` and `main`, with the shared `cli`.
- Painted `swan`, seed 7 (above) through oxide-run.

## Seen, and open
- The shade can be the background's color (both come from the palette); the mark still shows, lighter or darker than the background, but less. Leaving the background color out of the choice would fix it.
- Marks can overlap (random places, no minimum gap), as in seed 7. A minimum gap is an easy addition.
- `abstract4` is not yet in the `--app` tests (`TestAgainstTheApp`). The render above went through the app with every command accepted.
