Back to [[Oxide|Home]] · All tools: [[Oxide Tools & Brush Properties]]

***

<table align="center">
  <tr>
    <td align="center">
      <img width="346" height="392" alt="Screenshot 2026-11-18 at 10 19 21 AM" src="https://github.com/user-attachments/assets/fc199b3b-9749-4a63-8dae-37d5e92022d9"><br>
      <em>Hatch Feature</em>
    </td>
    <td align="center">
      <img width="432" height="503" alt="Screenshot 2026-11-18 at 10 33 04 AM" src="https://github.com/user-attachments/assets/5b349000-0bca-4537-806c-01fe03535fe8"><br>
      <em>Adding with Edge Rail</em>
    </td>
  </tr>
</table>

**Shortcut: H**

Shading made of many evenly spaced lines, the way wood and steel engravings are shaded. Instead of drawing each line, you draw two guide curves called **rails**, and Oxide fills the space between them with crisp ink lines that bend to follow both rails. Each line uses the Hatch brush (by default a 2 px line that tapers at both ends), so the brush's Size and Taper shape every line.

**How to hatch**
1. Drag the first rail along one side of the shape (for a leaf, along the midrib).
2. Drag the second rail along the other side (the leaf's edge). The hatch appears. The rails show in blue while you draw.
3. Change any setting and the hatch you just made redraws to match, until you draw a new rail or do something else.

**Moving a hatch:** right after you make a hatch, turn on **✥ Move** (under the hint in Properties) and drag on the canvas to slide the hatch, rails and all. It's redrawn in the new place, so the paint under it isn't dragged along. The **arrow keys** nudge it 1 px (**Shift+arrows**: 10 px), with or without Move. Turn Move off to draw a new hatch.

Press **Esc** or click **Clear rails** to drop rails you've started. Right after a hatch, **Remove hatch** takes it back (the same as Undo).

The rails can be drawn in either direction. Oxide turns one around if needed so the lines never cross.

## Settings
Size, Opacity, Taper (with Both ends and Reverse) and mouse Pressure: see [[Oxide Shared Brush Settings]].

## Hatch settings
At the top of Properties: **Lines**, **Edge rail**, and the taper's **Both ends** / **⇄ Reverse** (greyed out while Taper is 0), so you set up the kind of hatch first. The Taper slider itself stays with the brush settings.

| Setting | What it does |
|---|---|
| **Lines: Across / Along** | **Across:** lines run from one rail to the other, like shading across a leaf from the midrib to the edge. **Along:** lines run beside the rails, bending gradually from the shape of one into the other, like lines down a stem. |
| **Edge rail** (Along only) | When on, you draw a third rail after the two (shown in orange): the curve the lines start on, like the round edge of a form, instead of a straight line between the rails' first points. Draw it across the gap from rail to rail; it can run past them. Drawn near the rails' far end, the lines end on it instead. |
| **Spacing** | The distance between lines in pixels (1–60). Closer lines make a darker tone. |
| **Fade** | Each line thins from start to end: toward the second rail for Across, toward where you finished drawing the rails for Along. 0 = even lines. |
| **Slant** (Across only) | Leans the lines along the rails, toward where you finished drawing them, like veins angling toward a leaf's tip. 0 = straight across; negative leans the other way. |
| **Bend** (Across only) | Curves every line to one side. 0 = straight. |
| **Wobble** | A hand-made look: lines bow slightly and stop a little short of the rails at random. 0 = perfectly ruled. |
| **Vary thickness** | Uneven line widths, like a hand-cut engraving: some lines a little thicker or thinner than others, and each line swelling and thinning gently along its length. 0 = even lines. Works with Fade, Taper and Break up. |
| **Break up** | Lines break into dashes and then dots as they thin out toward their pointed end, the way engravers show light falling on a form. 0 = solid lines; higher values make the breaking reach further along each line. With Taper on both ends, both ends break up. With Reverse, it moves to the start. Fade adds extra breaking where lines get thin. |

See also [[Oxide Ink Tool]] for crisp single lines, and Taper in [[Oxide Shared Brush Settings]] for the point on each line.

The brush's shape (tip, edges, texture, pressure response) is set in the Brush Creator: see [[Oxide Tools & Brush Properties]].
