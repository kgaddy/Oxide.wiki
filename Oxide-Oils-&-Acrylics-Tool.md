Back to [[Oxide|Home]] · All tools: [[Oxide Tools & Brush Properties]]

*User documentation.* **Shortcut: B**

Real wet paint. The brush carries a load of color that mixes with the wet paint already on the canvas, the way pigments mix (blue and yellow make green, not grey). It never runs out: a stroke is as solid at its end as at its start, and it starts and ends with a short taper that breaks up into dry bristle marks (Taper 0.2 on both ends, Rough ends 0.6). It piles up with real thickness that catches the light. One tool covers both oils and acrylics: the **Oiliness** slider moves it from acrylic-like (covers cleanly) to oil-like (blends into what's wet).

Paint stays wet until you dry it: **Dry layer** (⌘D, or the button in the panel). **Layer → Dry All Layers** (⇧⌘D) dries every layer at once. Dried paint is never picked up again, so you can glaze over it. The default brush is a natural, slightly worn round.

## Settings
Size, Opacity, Taper (with Both ends) and mouse Pressure: see [[Oxide Shared Brush Settings]].

## Wet paint settings
| Setting | What it does |
|---|---|
| **Paint modes** (keys 1–5) | How the brush treats the wet paint already on the canvas. See the next table. |
| **Loading** | How much paint is on the brush: how solid the stroke is. About 0.15 = a faint, streaky glaze that breaks into bristle marks and lets the paper and the paint underneath show; 0.65 mostly covers, with some streaks; 0.85 and up is solid. Going over a stroke again builds it up. ⌘-drag up and down on the canvas changes it. |
| **Oiliness** | Low = **acrylic**-like: covers the wet paint underneath and stays clean. High = **oil**-like: picks up the wet paint under it and blends it in, so colors mix and drag along the stroke. Dried paint is never picked up. |
| **Thickness** | Impasto: how thick the paint goes on. Thick paint keeps its brush marks and ridges, lit by the painting's light. 0 = flat paint, 1 = clear lit ridges (the Palette Knife lays paint on much thicker). How strongly thickness shows is set in the Paper panel (Impasto depth, Gloss, Shadows). |
| **Flat paint** | For blocking in. The paint goes on perfectly flat, whatever Thickness says (the slider greys out), and any thick paint the brush covers, wet or dried, is leveled flat. However often you go over an area, it never builds up. The checkbox is at the top of Properties and of the tool's Settings, and in the Quick section (the "Thickness / Flat paint" item). |
| **Dirty brush** | When on, the next stroke starts with the paint left on the brush from the last one, so colors carry over between strokes as with a real brush. A small swatch shows what's on the brush; **Clean** wipes it back to the chosen color. |

**Paint modes**
| Mode | Key | What it does |
|---|---|---|
| **Paint** | 1 | Lays the color down without mixing it with what's on the canvas. |
| **Mix** | 2 | Paint & Mix (the default): firm pressure paints, light pressure mixes your color with the wet paint. |
| **Blend+** | 3 | Paint & Blend: firm pressure paints, light pressure only blends what's there. |
| **Blend** | 4 | No paint of its own: light pressure blends, firm pressure smudges. **V** toggles it. |
| **Erase** | 5 | Removes paint with the oil brush's shape and texture. **A** toggles it. |

## Laying flat color (blocking in)
To block in an area with flat, even color that doesn't pile up when you go over it again:

1. Turn on **Flat paint** (the first checkbox at the top of Properties). The brush now adds no thickness at all, and it flattens thick paint it passes over, including paint you've already dried. Turn it off to get impasto back.
2. Set the paint mode to **Paint** (key 1). It covers what's under it instead of mixing with it, so repeated passes stay the same color.
3. Keep **Opacity** and **Loading** high, so one pass covers fully, and **Oiliness** low, so the brush doesn't smear the paint underneath around.

**Flat paint vs. Thickness 0.** Thickness 0 also adds no new height, but it leaves existing thick paint as it is: go over dried impasto and the ridges still show through. Flat paint levels it.

**A flat layer.** To keep a whole layer flat whatever brush you use, turn on **Own impasto depth** in the Layers panel and set it to 0. Nothing on that layer looks raised: good for a glaze or detail work over a thick underpainting.

The brush's shape (tip, edges, texture, pressure response) is set in the Brush Creator: see [[Oxide Tools & Brush Properties]].
