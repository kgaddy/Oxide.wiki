Back to [[Oxide|Home]] · See also [[Oxide Brush Engine]] (how it works inside) · [[Oxide Feature List]] · [[Oxide Paper & Canvas Surfaces]]

*User documentation (2026-10-14).* The overview: how tools and brushes fit together, the settings every tool shares, and the Brush Creator. Each tool has its own page (table below).

## How tools and brushes fit together

A **tool** is a *medium*: it decides how the paint behaves (wet oil you can push around, crisp dry ink, grainy pencil). A **brush** is the *shape* of the tip: its size, edge and texture. You can use any brush with any tool: pick a tool in the Tools panel, then pick a brush in the Brushes panel.

Each tool remembers its own brush and settings, so switching from Oils to Ink and back brings back the oil brush exactly as you left it. The current brush's name and size show above Properties. "(edited)" means you changed it since picking it.

All painting tools use the current color, chosen with the color wheel, the swatches, the Mixing Palette or a pick from the canvas.

## The tools

Each tool has its own page.

| Tool | Key | In short |
|---|---|---|
| [[Oils & Acrylics\|Oxide Oils & Acrylics Tool]] | B | Wet paint that mixes, blends and builds up thick |
| [[Ink\|Oxide Ink Tool]] | N | Crisp, solid lines that swell and thin with pressure |
| [[Pencil\|Oxide Pencil Tool]] | P | Soft, grainy lines that catch the paper's tooth |
| [[Marker\|Oxide Marker Tool]] | M | Translucent strokes that build up where they overlap |
| [[Airbrush\|Oxide Airbrush Tool]] | U | A soft, faint spray that builds up gradually |
| [[Eraser\|Oxide Eraser Tool]] | E | Removes paint, wet or dry, including its thickness |
| [[Smudge\|Oxide Smudge Tool]] | S | Pushes existing paint around without adding any |
| [[Knife\|Oxide Knife Tool]] | K | Palette knife: lays thick smooth paint, or scrapes wet paint off |
| [[Hatch\|Oxide Hatch Tool]] | H | Engraving-style shading: evenly spaced lines between two guide curves |
| [[Select\|Oxide Select Tool]] | L | Choose the area that painting is allowed to change |
| [[Picker\|Oxide Picker Tool]] | I | Pick a color from the painting |

## Settings every brush tool shares
Size, Opacity, Taper (with Both ends and Reverse) and mouse Pressure: see [[Oxide Shared Brush Settings]].

## Brush Creator (Brushes panel → Brush creator…)

Edits the *shape* of the current tool's brush. A live preview stroke shows every change. Save the result under a name and group to reuse it with any tool.

### Stroke tab
| Setting | What it does |
|---|---|
| **Size** | The brush radius, as in Properties. |
| **Spacing** | The distance between the brush's dabs, as a fraction of its width. Small = a smooth, continuous stroke; large = a row of separate stamps (useful with texture tips). |
| **Rotation** | How the tip turns as you paint. **None:** keeps its angle (calligraphy nib). **Follow stroke:** turns with the stroke direction (flat brushes, knives). **Pen tilt:** turns toward where the pen leans. **Pen rotation:** turns with the pen's barrel (falls back to tilt). The pen options act like None with a mouse. |
| **Jitter angle** | Turns each dab to a random angle (1 = any angle). Makes texture tips look natural instead of stamped. |
| **Jitter size** | Makes each dab a random size, down to 30% at 1. |
| **Scatter** | Throws each dab off the stroke's path, up to one brush radius at 1. |
| **Lift-off** | How much the end of a stroke thins, fades and breaks up as the brush lifts off the canvas, like a real brush running out of contact. 0 = the stroke ends abruptly. |
| **Taper** (with Both ends / Reverse) | As in Properties. |
| **Size ← pressure** | How much pen pressure changes the size: 0 = not at all, 1 = a light touch makes a very thin line. |
| **Opacity ← pressure** | How much pen pressure changes the opacity: 0 = not at all, 1 = a light touch is very faint. |

### Shape & Grain tab
| Setting | What it does |
|---|---|
| **Tip** | **Round** is a smooth ellipse. The others stamp a texture: sponge, chalk, splatter, dry brush, rag, speckle, or tips you imported. Turn on Jitter angle so the texture doesn't repeat visibly. |
| **Import brushes…** and **Picture as tip…** (full guide: [[Oxide Importing Brushes]]) | Brings in tips from other apps: Photoshop brushes (.abr), Procreate brushes (.brush, .brushset; tip shape only), GIMP brushes (.gbr, .gih), or images (PNG, JPEG, TIFF, WebP) drawn black on white, white on black or on transparency. Imported tips can be deleted again. |
| **Hardness** (Round tip) | 0 = a soft, fuzzy edge; 1 = a crisp edge. Texture tips have their own edges. |
| **Roundness** | 1 = round; lower = flat, like a chisel brush or calligraphy nib. |
| **Angle** | The tip's rotation in degrees (matters for flat tips with Rotation set to None). |
| **Roughness** | Ragged, grainy edges instead of a perfect outline. |
| **Bristle streaks** | Streaks along the stroke, like the marks of a real brush's hairs. |
| **Grain** | How much the paper texture shows in the stroke. High = the paint catches only the tooth of the paper (dry brush, pencil); 0 = ignores the paper completely. |
| **Bristle brush** | Turns the tip into separate hairs. Each hair carries its own paint, lags a little and leaves its own ridge in thick paint. Off = a stamped tip. |
| **Bristles** | How many hairs. Few = sparse, scratchy strokes; many = full strokes with fine streaks. |
| **Thickness** (bristles) | How thick each hair is: 0 = thin hairs with gaps between them (scratchy), 0.5 = solid with fine streaks, 1 = fat hairs. |
| **Spread** | How much the hairs splay apart when you press harder. |
| **Stiffness** | Stiff hairs follow the brush exactly; soft hairs lag and fan out on curves. |
| **Brush name / group** | Saves the brush under a name, in a group of the Brushes panel. Type a new group name to start a new group. To regroup a brush you already have (for example one you imported), right-click it in the Brushes panel → **Move to group**, then pick a group or choose **New group…** and type a name in the dialog. |
