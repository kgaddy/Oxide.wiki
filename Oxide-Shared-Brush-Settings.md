Back to [[Oxide|Home]] · All tools: [[Oxide Tools & Brush Properties]]

*User documentation.* These settings appear in the Properties panel for every painting tool: [[Oils & Acrylics|Oxide Oils & Acrylics Tool]] · [[Ink|Oxide Ink Tool]] · [[Pencil|Oxide Pencil Tool]] · [[Marker|Oxide Marker Tool]] · [[Airbrush|Oxide Airbrush Tool]] · [[Eraser|Oxide Eraser Tool]] · [[Knife|Oxide Knife Tool]] · [[Hatch|Oxide Hatch Tool]]. (The Eraser has all of them except Pressure. Smudge has Size and Pressure, with Strength in place of Opacity.) Each tool's own settings are on its page.

| Setting | What it does |
|---|---|
| **Size** | The brush's radius in pixels (0.5–200). Keys **[** and **]** make it smaller and larger, or **⌘-drag** left and right on the canvas. |
| **Opacity** | How opaque each stroke is. Low values let you build up color gradually. |
| **Taper** | Makes strokes come to a clean point, like an engraved line, even with a mouse. 0 = off. Higher values make a longer point (at 1, about 8 brush widths, at most 300 px). Unlike Lift-off, the point stays crisp instead of fading or breaking up. |
| **Rough ends** (in the Taper box; not on Hatch) | The ends of the stroke break up into dry, streaky bristle marks, strongest at the very end and fading into the solid stroke. Works with or without a taper: with one it covers the tapered part, without one the last few brush widths. **Both ends** picks whether both ends or only the finish are rough. 0 = clean ends. Oils & Acrylics starts at 0.6. |
| **Both ends** (appears right under Taper once it's above 0; on the Hatch tool it's at the top, greyed out while Taper is 0) | On: both ends of the stroke come to a point. Off: the stroke starts full size and tapers to a point where it ends. |
| **⇄ Reverse** (Hatch tool only, when Both ends is off) | Picks which end gets the point. Off: the stroke starts full size and tapers where it ends. On: it starts at a point and ends full size. With Hatch, Break up moves to that end too. |
| **Pressure** | The pressure used when you paint with a **mouse** (a pen uses its real pressure). Lower it for thinner, lighter mouse strokes on tools that respond to pressure. |

## Straight lines
Every painting tool (and the Eraser, Smudge and Knife) can paint a straight line:
- **Shift + drag**: press where the line starts and let go where it ends. While you drag, a guide shows the line at the brush's width; the paint goes on when you let go, as one stroke (one undo step), with the brush's taper and lift-off like any other stroke.
- **Shift + click**: paints a line from where your last stroke ended to the click. Click again with Shift to keep going, joining point to point.
- Hold **⌥** as well while dragging to snap the angle to 15° steps (horizontal, vertical, 45°, …).
- With a pen, the whole line is painted at the firmest pressure you used during the drag (so easing off as you lift doesn't thin the end). Use Taper or Lift-off for pointed or fading ends.

The brush's shape (tip, edges, texture, pressure response) is set in the Brush Creator: see [[Oxide Tools & Brush Properties]].

## Starting values (Settings)
Every tool starts with the same values each time Oxide opens. To change what a tool starts with, open **Oxide → Settings…** (**⌘,**; on Windows and Linux: **Edit → Settings…**):
- Pick a tool with the icons at the top (every tool except Select and the Picker).
- Choose its starting **Brush**, then set Size, Opacity (Strength for Smudge), Taper, the paint mode, Loading, Oiliness and Thickness (Oils & Acrylics), Spread or Scrape (Knife), how much **pen pressure** changes size and opacity, and **Paper grain**.
- Changes are saved right away and used the next time Oxide opens. The tool you're painting with doesn't change.
- **Use Current**: start with the tool exactly as it's set up right now.
- **Use Now**: set the tool to these values now, too.
- **Reset**: go back to the built-in values. The label next to the tool's name shows "(your values)" or "(built-in values)".
- Hatch's own settings (line spacing and so on) and the mouse **Pressure** slider aren't part of the starting values yet.

## Quick section
To avoid scrolling, the **Quick** popover (the lightning button on the left rail) shows just the controls you use for the current tool, such as Size and Loading, the pigment swatches and the **Dry** buttons. Each tool has its own list. Click **✎ Edit** in its title bar to add items (tool properties, colors, wet paint), drag them into order, or take them out; **Reset** brings back the usual list. Leave the Quick popover open while you paint (it stays open until you close it); the full Properties and Brush presets popovers are on the same rail.
