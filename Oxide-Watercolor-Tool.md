Back to [[Oxide|Home]] · All tools: [[Oxide Tools & Brush Properties]] · See also [[Oxide Paper & Canvas Surfaces]]

*User documentation.* **Shortcut: W**

Transparent washes of watercolor. Each stroke goes down as wet, see-through color and **settles**. You see the settled look while you paint, so lifting the pen doesn't change how the stroke looks:
- The pigment spreads through the stroke's water and evens out, so a zig-zag of strokes becomes one wash.
- The wash ends in a **crisp edge** where the water stops, and pigment gathers along that edge, so it's a little darker there (**edge darkening**).
- Pigment sinks into the paper's valleys, so the paper's grain shows in the wash (**granulation**).
- If the stroke's water touches watercolor that is **still wet**, the colors **bleed** into each other (wet-in-wet), and the strokes **merge** into one wash: the dark edge only runs where the wash meets dry paper.
- The wash dries slightly **mottled**, a little uneven the way paper takes water, more so the wetter it was.
- Over watercolor that has **dried**, the new wash **glazes**: like a transparent film of pigment, it tints what's under it instead of covering it, so blue over yellow turns green.
- The paper stays **wet** after the stroke and **dries over time** (about 30 seconds for a soaked wash). Water dropped into a **half-dry** wash makes a **backrun**: a pale bloom with a dark, ragged edge.

![watercolor-test](Attachments/watercolor-test.png)
*Test render (not art), with default settings unless noted, on cold-press paper. Top row: a flat wash; red dropped into a wet yellow wash (wet-in-wet); blue glazed over a dried yellow wash, turning green where they cross. Middle: more Water and Granulation 0.9. Bottom: Water, Edge darkening and Granulation all 0.*

## Paint, Water, Lift
The three buttons at the top of the Watercolor properties:

| Mode | What it does |
|---|---|
| **Paint** | Pigment and water: washes, as above. |
| **Water** | Clear water, no pigment. On a **wet** wash it dilutes it into a soft, lighter patch. On a **half-dry** wash it makes a **backrun** (bloom). On **dried** paint it re-wets the paint without changing its look, so the next strokes can soften or bleed into it. |
| **Lift** | A damp brush that takes color off: wet paint lifts easily, dried paint gently (go over it again to lift more). Good for soft highlights, clouds and corrections. |

![watercolor-water](Attachments/watercolor-water.png)
*Test render (not art). Top left: two drops of clear water in a half-dry blue wash (backruns). Top middle: a stroke of clear water through a wet red wash, diluting it. Top right: a highlight lifted out of a dried green wash. Bottom: drops of clear water on a wash that is wet (left, no bloom), half-dry (middle, a bloom) and dry (right, no change).*

## Brushes
The Brushes panel has a **Watercolor** group. Each brush tapers or breaks up at its ends the way a soft-hair brush does, so strokes don't end in round blobs even with a mouse or trackpad:

| Brush | What it's for |
|---|---|
| **Wash Round** (the tool's starting brush) | General washes; comes to a point at both ends |
| **Pointed Round** | Smaller shapes and edges; a sharper point |
| **Rigger** | Long thin lines: branches, rigging, grasses |
| **Flat Wash** | Broad, even washes with square ends (turns with the stroke) |
| **Mop** | Big soft washes and skies |
| **Dry Wash** | Broken, streaky strokes for texture (water, bark, sparkle) |

![watercolor-presets](Attachments/watercolor-presets.png)
*Test render (not art): one stroke with each brush at constant pressure. Top: Wash Round, Pointed Round, Rigger. Bottom: Flat Wash, Mop, Dry Wash.*

A brush's ragged edge and streaks also shape where it wets the paper, so the settled wash keeps them.

## Settings
| Setting | What it does |
|---|---|
| **Size** | The brush's radius in pixels. |
| **Pigment** | How strong the wash is (default 50%). Low values give pale, transparent washes; build darker values with more layers. |
| **Water** | How far the pigment spreads when the stroke settles, and how far it bleeds into wet paint (default 0.5). 0 = the stroke stays where you put it. |
| **Edge darkening** | How much pigment gathers at the edge of the wash (default 0.5). |
| **Granulation** | How much pigment settles into the paper's grain (default 0.3). Strongest on Rough or Cold press paper; on smooth paper it only adds a faint speckle. |
| **Dries by itself** | Washes dry over time (default on, 30 s for a soaked wash; 5–120 s). Off = they stay wet until you Dry the layer. The setting counts for every watercolor layer, whichever tool you're holding. Drying pauses while you paint. |
| **Taper**, **Pressure** | As on every brush: see [[Oxide Shared Brush Settings]]. Pen pressure changes the size and the pigment. |

The modes, Water, Edge darkening, Granulation and drying can go in the Quick section ("Water, edges & granulation"). The starting values are in **Settings → Tool starting values**. Brush presets work as on other tools; a soft-edged round brush works best.

## Wet and dry
- A wash goes through three stages as it dries: **wet** (new strokes bleed into it), **half-dry** (clear water or a wetter stroke makes a backrun), and **dry** (new strokes glaze over it with crisp edges). Drying takes about 30 seconds by default (**Dries by itself**).
- **Dry layer** (⌘D) or the Dry button dries it at once. **Rewet** makes dried paint workable for oils-style blending (it doesn't make it flow; clear water does). **Show wet paint** tints wet areas blue.
- **Wet-in-wet:** paint into a wash that's still wet for soft blends.
- **Backruns:** let a wash dry about halfway, then drop clear water (or a wetter stroke) into it.
- Drying over time isn't an undo step. Undoing a stroke brings back the paint and its water as they were before it.
- **Glazing:** dry the layer, then paint over it. The new wash has crisp edges, doesn't disturb what's underneath, and mixes with it like layered transparent paint (blue over yellow = green). Drying again keeps the look.
- **Undo** (⌘Z) takes back a stroke and its settling together.

## Tips
- **Flat wash:** a big brush, broad zig-zag strokes that overlap while wet.
- **Glaze on the same layer.** Glazing works over dried paint on the **same layer**. A wash on a separate layer above lies on top like an ordinary transparent color; to make a separate glaze layer mix with what's below, set its blend mode to **Multiply** (Layers panel → Blend).
- Watercolor shows the paper, so the surface matters: try **Rough** or **Cold press** paper, and raise **Paper texture** in the Paper panel.

## How it works (and its limits)
Each stroke's water and pigment settle in the area around the stroke. While you paint, Oxide shows the stroke settled (for a very long stroke, only the part around the pen, so painting stays smooth); when you lift the pen it settles for good: a short simulation spreads the pigment through the damp paper, then gathers it at the edges and into the paper's valleys. A glaze is computed as light filtered through the wash: the two colors' reflectance spectra multiply (with the wash's strength as the power, like a thinner film), which is why blue over yellow comes out green rather than grey. It doesn't keep flowing afterwards. This keeps strokes fast (about 8 ms for a typical stroke, about 60–75 ms for one across most of an A4 page at 300 dpi), lets undo work stroke by stroke, and makes the result exact and repeatable, so recordings and AI agents get the same painting every time.

Each layer keeps a **water map** (how wet the paper is), saved in the `.oxide` file. A watercolor stroke soaks the paper under its whole tip; the water then dries at a steady rate, and where it's gone, the wet paint on it dries too. A **backrun** spreads from the new water into half-dry paper along a ragged path (some places let it through faster than others), up to a distance that grows with **Water**; inside it the half-settled pigment is pushed outward, so it's paler there and piles up in a darker band at the edge. Oil paint has no water, so watercolor doesn't bleed into wet oil paint. The code is in `crates/oxide-engine/src/watercolor.rs`.

The effects grow with the brush: a size-90 brush spreads, darkens its edges and blooms five times as far as the default size-18 one, so washes look alike at any size.

Not yet: drips and tilting the paper, and pigments that stain (lift less) versus ones that lift easily.

**AI agents:** `set_tool watercolor`, then `set_brush` with `water`, `edge_darkening`, `granulation` (0–1) and `opacity` for the pigment strength; `set_paint_mode` paint / water / lift. Washes don't dry by themselves in scripts: `let_dry` with `seconds` dries them (30 s = fully dry; about 15 s = half-dry, ready for a backrun). Recordings from the app include the drying as `let_dry` lines. See [[Oxide AI Agent Control]].
