Back to [[Oxide|Home]] · All tools: [[Oxide Tools & Brush Properties]] · See also [[Oxide Select Tool]]

*User documentation.* **Shortcut: F**

Click an area to fill it with the current color, like a paint bucket. The fill spreads to every connected pixel that looks like the one you clicked, and stops at anything different, such as a line.

![fill-test](Attachments/fill-test.png)
*Test render (not art): ink lines on the top layer, fills on a layer underneath. The blue half is wet paint.*

## How the area is found
- **Everything you see counts.** The edges come from all visible layers together, but the paint goes on the **current layer**. So you can draw ink lines on one layer, make a layer under it, and fill the shapes there. The lines stay untouched and clean on their own layer.
- Hidden layers are ignored, so lines on a hidden layer don't stop a fill.
- The paper's texture and the impasto lighting don't count, so the canvas weave doesn't break a fill up into specks.
- With a **selection**, the fill stays inside it. A click outside the selection fills nothing.
- The layer must be one you can paint on: not hidden, locked or the tracing layer. With **Lock transparency**, the fill only recolors paint that's already on the layer.

## Settings
| Setting | What it does |
|---|---|
| **Tolerance** | How different a color can be from the one you click and still be filled (0–100%, default 20%). 0% fills only exactly the same color. Raise it to fill across soft shading or paper-colored speckles; lower it if the fill leaks past a faint line. |
| **Grow** | Spreads the fill 0–10 pixels further (default 1). Lines have soft, anti-aliased edges; growing by a pixel or two tucks the fill under them, so no pale fringe shows between the fill and the line. |
| **Opacity** | How strongly the color covers (1–100%). |
| **Wet paint** | Off (default): flat, dry color, like **Select → Fill with Current Color**. On: the fill is wet paint, so you can blend into it afterwards with [[Oils & Acrylics\|Oxide Oils & Acrylics Tool]] (for example in Blend mode), or dry it later with **Dry layer** (⌘D). |

The settings are in Properties, and **Fill settings** can go in the Quick section (see [[Oxide UI Layout]]). The starting values are in **Settings → Tool starting values**.

## Tips
- **Line art and flat color:** ink on a top layer, then a "Colors" layer below it with Fill, Tolerance around 20% and Grow 1–2.
- **A gap in the outline lets the fill out.** Close the gap with a short stroke, or make a selection first to keep the fill in.
- **Undo** (⌘Z) takes back one fill at a time ("Undo Fill").
- A fill is recorded by **Record Actions**, and AI agents have a `fill` command (x, y, tolerance 0–1, grow, wet, opacity). See [[Oxide AI Agent Control]].

Two related tools are still to come: a Pastel tool and a separate Blend tool. For now, blend with Oils & Acrylics in Blend mode (key 4 or V), or with [[Smudge|Oxide Smudge Tool]].
