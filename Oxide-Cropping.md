Back to [[Oxide|Home]] · See also [[Oxide Feature List]] · [[Select|Oxide Select Tool]]

*User documentation.* **Shortcut: ⌥⌘C** (Image → Crop…)

Cropping cuts the whole painting down to a rectangle. Every layer keeps just the part inside the box, along with its wet paint, thickness, water and mask, and the canvas becomes that size. It's one undo step, so ⌘Z brings everything back.

## Crop with the box
**Image → Crop…** (⌥⌘C) puts a box on the canvas. Outside the box is dimmed, and thirds lines inside it help with composition. If something is selected, the box starts around the selection; otherwise it starts as the whole canvas.

- **Drag a handle** (corners and edges) to resize the box. Hold **Shift** to keep its proportions.
- **Drag inside** the box to move it.
- **Drag outside** the box to draw a new one.
- **Arrow keys** nudge the box 1 px (Shift: 10 px).
- **Enter**, **⌥⌘C** again, **double-click inside the box**, or the **Crop** button crops. **Esc** or **Cancel** leaves without cropping.

You can still pan, zoom and rotate the view while the box is up (Space-drag, pinch, R-drag).

The **Crop** panel opens at the top left of the canvas area, out of the way of the box; drag it by its title bar anywhere you like (it stays there the next time). It shows the box's position and size in pixels; type values to set it exactly. **Ratio** locks the box to a shape (see below). **Whole canvas** resets the box, and **Selection** fits it to the selection (and sets the ratio back to Free).

## Aspect ratios
The **Ratio** menu holds the proportions artists use most. Next to each one it lists the sizes that have that shape, so you can crop to fit a frame or a canvas you already have:

| Ratio | Common sizes |
|---|---|
| Free | any shape (the default) |
| Original | the painting's own proportions |
| 1 : 1 | square: 8×8, 12×12, 24×24 in |
| 4 : 5 | 8×10, 16×20, 24×30 in |
| 3 : 4 | 6×8, 9×12, 12×16, 18×24 in |
| 2 : 3 | 4×6, 12×18, 20×30, 24×36 in |
| 5 : 7 | 5×7, 10×14, 20×28 in |
| 11 : 14 | 11×14, 22×28 in |
| 1 : √2 | A paper: A5, A4, A3, A2 |
| 1 : 1.618 | the golden rectangle |
| 1 : 2 | panoramic: 10×20, 12×24, 18×36 in |
| 9 : 16 | screen: phone, 1080×1920 px |

When you pick a ratio, the box takes that shape around its middle, as big as fits on the canvas. It keeps the box's current orientation, so on a wide painting 4 : 5 comes out as 5 : 4. Original follows the painting's orientation. **Portrait** and **Landscape** under the menu turn the box (they're greyed out for Free and 1 : 1).

While a ratio is set, every handle drag and every W or H you type keeps the box to it. The label under the box shows the ratio next to the size, for example `1600 × 1280 px · 5 : 4`.

## Crop to Selection
**Image → Crop to Selection** crops straight to the rectangle around what's selected, with no box to adjust. A selection that isn't a rectangle (an ellipse or a lasso) crops to the box around it, and the selection stays where it was on the cropped painting.

## Good to know
- Cropping changes the painting's size in pixels. The DPI stays the same, so the print size shrinks with it (the status bar shows both).
- Paint outside the box is gone after cropping (it isn't kept beyond the edge), but undo restores it.
- The paper texture stays fixed to the canvas, not the paint, so after a crop the grain sits slightly differently under paint that was already there. It's hard to see on most surfaces.
- AI agents and scripts crop with the `crop` command (see [[AI Agent Control|Oxide AI Agent Control]]).
