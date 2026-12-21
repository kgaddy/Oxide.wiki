Back to [[Oxide|Home]] · See also [[Oxide Development Plan]] · [[Oxide Feature List]]

How brush tips are made. Painting apps use **two different mechanisms** (noted by Kevin, 2026-10-12), and Oxide follows the same split.

## 1. Stamp brushes (standard and texture brushes)
**Stamp brushes:** standard and texture brushes are built by **stamping** a tip image repeatedly along the stroke.

**Oxide today:** this is what we already do, but with a *procedural* tip: a math ellipse with hardness, roundness, and angle (`Brush::coverage`). Each dab is a stamp.

**✅ Texture tips (built 2026-10-13)**: `oxide-engine/src/tips.rs`. Six tips generated in code (no image files, clean-room): **Sponge** (porous fbm blobs), **Chalk** (fine grain), **Splatter** (90 drops, more near the middle), **Dry brush** (streaks along the direction of travel, ragged ends), **Rag** (ridged noise, crumpled cloth), **Speckle** (sparse dots on a jittered grid). 256² masks made once on first use, sampled bilinearly in the tip's own frame (so size, roundness, angle and follow-stroke apply); hardness doesn't apply. **Jitter** per dab (seeded by the dab): angle (up to a full turn), size (down to 30%), scatter (up to one radius). Lessons: texture tips need **wide spacing (0.25–0.7)** or overlapping stamps fill each other's holes; the dry-brush tip needed a middle setting (too few streaks looked thin, too many filled in). **Imported tips** (2026-10-13): `Tip::Image` from Photoshop .abr (sampled tips), GIMP .gbr/.gih (multi-frame: a random frame per dab) and images (PNG tips); library in Application Support/Oxide/tips. **Procreate** .brush/.brushset (tip shape and name) and Photoshop names, spacing, roundness, angle and jitter were added 2026-11-20: see [[Oxide Importing Brushes]] and [[Oxide Progress]].

**Original plan (kept for reference): texture tips**
- A tip can be a **grayscale image** (an alpha mask) instead of the ellipse: sponge, dry brush, grunge, chalky, splatter, ...
- The stamp is **scaled** to the brush size and **rotated** by the angle. Later it can follow stroke direction or pen tilt.
- Per-dab **jitter** for natural variation (rotation, size, scatter). Optional and off by default.
- **Grain:** a separate paper/canvas texture that modulates how much paint lands, so paint catches the paper's tooth. Same mechanism, applied in canvas space instead of brush space.
- Presets stay **shapes only** (see [[Oxide Progress]], "Media vs. brush shapes"). A preset's shape gains a `tip` field: `Round` (procedural) or `Texture("sponge")`.
- **Clean-room:** we make our own tip images, either generated procedurally in code (noise, scattered dots, streaks) or painted by Kevin. Never copied from another app.

**Engine design sketch**
```rust
enum Tip {
    Round,                  // current procedural ellipse
    Texture(Arc<TipImage>), // grayscale mask, sampled with rotation + scale
}
// Brush::coverage(dx, dy) samples whichever tip is active.
// Everything downstream (wet paint, smudge, erase, undo) keeps working unchanged.
```

## 2. Bristle brushes (particle / strand engine)
**Bristle brushes** use a **particle-based strand engine**. The brush is simulated as many individual hairs.

**Why it matters for Oxide:** this is what makes an oil stroke look like a **real brush stroke**, with streaks, ridges, uneven paint, and split edges. It's probably the single biggest visual upgrade for oils and acrylics.

> **✅ Built 2026-10-13** (`oxide-engine/src/stroke/bristle.rs`). What shipped (the plan below is kept for reference):
> - **Settings** (`Bristles`, part of the brush *shape*, so presets carry them): **count** 4–300, **thickness** (0 = hairline gaps / scratchy, 0.5 = solid with fine streaks, 1 = fat hairs), **spread** (splay under pressure), **stiffness** (lag on curves). Shape, roundness (flat/filbert), angle and rotation mode come from the normal tip.
> - **Layout:** a sunflower spiral over the tip with a little jitter; fixed per hair count, so the same brush has the same hairs every stroke. Per stroke, each hair gets its own drying rate.
> - **Each step:** every hair moves toward its spot in the (turned, sized) tip with lag `0.25 + 0.75 × stiffness`; it touches only if its *reach* (≈ distance from the middle + jitter) is within the contact radius `(0.4 + 0.6 × pressure)`, so light pressure = middle hairs only; spread splays them by `1 + spread × (pressure − 0.5) × 0.6`. A touching hair draws a line of small round dabs from its last position.
> - **Paint per hair (oils):** its own color; picks up the wet paint right under it (oiliness), gets fed clean paint while the brush has some, runs dry at `amount^drain` (drain 0.5–1.6), so streaks break up unevenly. Pigment mixing on the canvas per hair (cached per color). Builds/plows impasto like stamps, so each hair leaves its own ridge.
> - **Dry media** with bristles draw the brush color per hair (dry-brush ink, etc.). **Erase** works hair by hair.
> - **Steps** are as long as a hair is thick (`max(spacing, hair radius × 0.7)`), so big brushes stay fast: ~0.2 ms (r 20, 60 hairs) to ~1.7 ms (r 100, 300 hairs) per 10 px of travel.
> - A follow-stroke tip waits until the brush moves before laying out its hairs (otherwise they swing round and draw hooks at the start).
> - **Turning (2026-12-03):** a follow-stroke tip turns as the brush **travels**, not per pen sample: it comes about 63% of the way round to a new direction over `0.75 × radius` px of travel (min 3 px), whatever the pen's sample rate. For the first stretch of that length it faces along the line from the stroke's start, so early pen wobble doesn't set it askew. A bristle tip treats directions half a turn apart as the same, so scrubbing back drags straight back instead of swivelling. Before this, a hand slowing into a corner or reversal sent many tiny samples that spun the hairs round on the spot and printed a disc.

**How it would work**
- A brush = **N bristles** (say 30–200), each a particle with:
  - an **offset** from the brush center (laid out to the brush shape: round, flat, filbert, ...)
  - its own **paint load** (runs dry independently, giving broken, dry-brush streaks for free)
  - its own **color** (so **Multicolor brush** comes naturally: load different bristles with different colors)
  - its own **stiffness and length**, so it lags and splays a little behind the brush center
- Each frame, every bristle **follows** the brush with some lag and draws a **thin line** from its previous to its new position, depositing and picking up paint (reusing the wet-paint logic per bristle).
- **Pen data drives it:**
  - **pressure** → bristles splay wider and more touch the canvas
  - **tilt** → which side of the brush touches
  - **rotation** → flat brushes turn
  - This ties into milestone 2 (XP-Pen).
- **Brush rotation follows stroke direction** for flat brushes, so the flat edge stays oriented like a real brush.
- Works naturally with impasto later: each bristle leaves a ridge in the height map.

**Engine design sketch**
```rust
struct Bristle { offset: Vec2, pos: Vec2, load: f32, color: Color, stiffness: f32 }
struct BristleStroke { bristles: Vec<Bristle>, /* + wet state */ }
// Alternative to Stroke for bristle presets; same begin/line_to API,
// so the app, undo, and layers don't care which engine painted.
```

## Done so far
- ✅ **Natural stamp tips** (2026-10-12): roughness (ragged edges), bristle streaks (fixed per stroke, along the stroke direction), lift-off taper, and dry-brush dropout. This is a procedural step toward both texture tips and bristles. See [[Oxide Progress]].

- ✅ **Rotation modes** (2026-10-13): None and Follow stroke work; Pen tilt and Pen rotation are waiting for milestone 2. The cursor shows the tip shape plus a direction line. See [[Oxide Progress]].

## Impasto model (built 2026-10-13)
How thick paint works in Oxide; details and test images in [[Oxide Progress]].

**Data, per layer:** `relief` = total paint thickness (0 flat … 2 max; 1 ≈ a thick loaded stroke) and `wet_relief` = the part of it that's still wet. Both travel with the paint through undo, Transform, Merge and `.oxide` files.

**Each dab of a wet stroke** (`ReliefDab`), in order:
1. **Plow** (only wet thickness): scrape wet paint from under the brush's middle and push it up into ridges along the edges (`4c(1 − c)`, strongest where the tip's coverage is half). Force by mode × pressure: Paint 0.5, Paint & Mix 0.45, Paint & Blend 0.35, Blend 0.2. The push can raise a pixel to at most `PILE_UP` (15) × the thickness this brush lays down there (`build × √coverage`), and never lowers it (2026-12-15, see below).
2. **Smear**: level the wet thickness toward what the brush is carrying (it picks up the wet thickness under it as it goes), by oiliness.
3. **Build**: fresh paint rises to `brush thickness × paint left × √coverage`, so bristle streaks leave soft grooves and a running-dry brush goes thinner.
4. Dried thickness is a base: new paint sits on top of it. Above 1.2 each new bit of paint adds less and less, easing toward 2 without reaching it (`soft_ceiling` in `canvas.rs`), so there's no flat cut-off.

### Does paint build up if I keep painting one spot? (2026-10-14)
**No: it lays one coat, it isn't a pump.**
- **Wet paint fills to one coat, then stops.** Each dab only *raises* the paint toward its target (`brush thickness × paint left × √coverage`; `if target > h` in `canvas.rs`). The first pass lays a full coat; going over it again while it's wet doesn't pile it higher.
- **Scrubbing wet paint moves it around instead of adding.** Over wet thick paint the brush **plows** (scrapes from under its middle, pushes ridges up along its sides) and **smears** (levels toward what it carries). Going back and forth leaves little peaks where the brush turns around (the spiky ends you see at the top and bottom of a scrubbed stroke), like dragging a real loaded brush to and fro.
- **The brush never runs out (2026-11-14):** a loaded brush paints the same from the start of a stroke to its end. (It used to empty as it travelled, set by a **Length** setting; that was removed. See below.)
- **Thickness builds up in layers, as with real paint:** once paint is dry (Dry button), new wet paint sits *on top of* the dried thickness, so every layer adds height, easing toward the ceiling (total `MAX_RELIEF = 2.0`, about two full coats).

**Length removed; tapered ends instead (2026-11-14).** Paint running out mid-stroke was true to life but got in the way, so `Brush::length` and the per-dab drain are gone: `WetPaint.amount` is the brush's Loading for the whole stroke (0 only for an empty brush: smudge, Blend mode, a scraping knife), and bristle hairs no longer dry out one by one. Strokes now get their shape from the **taper** instead: Oils & Acrylics starts with Taper 0.2 on both ends and no lift-off (lift-off fades and breaks up the end, which looked like running out). A stroke shorter than the taper gets a taper that fits it (`Brush::taper_fit`): all its dabs are still held back at pen-up, so a tap paints a full dab and a short stroke swells to a body. A start-only taper holds dabs back too, for the same reason.

**Rough ends (2026-11-14).** `Brush::rough_ends` (0..=1) breaks the ends of a stroke up like a drying brush, with or without a taper. The end zone is `Brush::ends_length()` (the taper's length, or `min(6 × radius, 120)` px without a taper; Taper ends picks the ends), and `Brush::end_closeness` goes from 1 at the end point to 0 at the zone's edge (`(1 − t)^0.6`, the same shape as `(1 − taper size)^0.3`). `rough_end_dryness = rough_ends × closeness` feeds the same dryness as lift-off (weak bristle streaks drop out, the paint only catches the paper's peaks), and for bristle brushes fewer hairs touch. The streak pattern is now laid out for the stroke's full-size radius (`DabTexture::pattern_radius`), so streaks stay put while the taper or lift-off shrinks the dabs; before, each dab's pattern scaled with its radius and the overlapping dabs filled the gaps in.

### No flat tops on scrubbed thick paint (2026-12-11)
**Problem:** painting over one area again and again with a fully loaded bristle brush (Bristle Filbert, high Loading) ended up with a smooth, flat top: the bristle texture went away and the patch looked like a plateau.

**Why:** the plow's push (paint shoved up along each hair's sides) raises the paint with every pass. With 64 hairs almost every pixel is at the edge of some hair, so scrubbing pumped the paint up until it hit the hard cap of 2, which cut it off flat. Measured over a 30 × 30 px patch after 10 crossing strokes, 85% of the pixels sat at exactly 2.0.

**Fix:** the hard cap became a soft ceiling (`soft_ceiling` in `canvas.rs`): above 1.2, new paint adds less and less, easing toward 2, while the plow can still carve furrows anywhere. In the test patch, ~160 of 900 px end up near the top instead of ~790, and the bristle ridges stay lit. Test: `scrubbing_thick_paint_keeps_its_texture_instead_of_a_flat_top`.

**Tried and dropped:** scaling the push by each dab's strength as well. It stopped the pumping but made the push tiny, and smaller still with a light pen touch in Paint & Blend (less paint per dab). The oiliness smear then levelled the surface, and strokes came out with almost no impasto.

### Thin paint grew bumps when worked over (2026-12-15)
**Problem:** oil paint with almost no Thickness (0.001), scrubbed back and forth with many overlapping strokes, grew big raised blobs with lit rims and shadows.

**Why:** the plow's push adds `2.5 × the average wet thickness under the brush` along the brush's edges each dab, but only scrapes `thickness × plow` from under its middle. It adds more than it moves, so the height under the brush grows by a factor every dab. Any thickness at all, however small, grew until the ceiling stopped it. Measured in a painting from a script: a layer painted at Thickness 0.001 (fresh paint about 0.0001 high) reached 2.0 on 12% of the canvas. The same pumping made moderate Thickness paint much thicker than its setting: a Bristle Filbert layer at Thickness 0.3 averaged 1.16 over the whole canvas, and small strokes at Thickness 0.05–0.3 left beads at 2.0.

**Fix:** the push is limited (`PILE_UP` in `canvas.rs`): it can raise a pixel only up to 15 × the thickness this brush lays down there (`build × √coverage`, the same shape as fresh paint, so bristle grooves keep a lower limit than ridges and the top isn't flat), and it never lowers a pixel. At 15, Thickness 1 can still pile up to about the ceiling.
- A single stroke is unchanged (within 1.5% in height and ridges, stamped and bristle, Paint and Paint & Mix, Thickness 0.5 and 1). Only paint worked over many times is limited.
- After the fix, the Thickness 0.001 layer peaks at 0.001; the Thickness 0.3 layer averages 0.40 with its bristle streaks; the beads are gone. Palette knife layers come out the same.
- **Tried and dropped:** limiting the push to the thickest wet paint under the brush plus this dab's thickness. Bristle brushes still grew (each hair is a dab, so 64 hairs add 64 × a little). A hard limit at one height also left flat plateaus.
- Test: `plowing_thin_paint_over_and_over_doesnt_grow_bumps` (stamped and bristle; fails without the limit at 2.0).

### Smooth pen pressure and ink tapers (2026-10-14)
**Problem:** with ink, the width followed pen pressure only in steps ("blocky"), and lines stopped at full width instead of thinning out as the pen lifted.

**Why:** the tablet sends ~200+ readings a second, but the app used only the *latest* one, once per frame, and only the frame's final position. Pressure jumped once per frame, and the lift (pressure easing off to 0) arrives in the same frame as the pen-up, so it was never painted.

**Fix:**
- `pen.rs` keeps **every** pressure reading while touching (up to 64 between frames) and the app takes them each frame (`PenInput::take_samples`).
- The canvas takes **every** position egui saw this frame (its `PointerMoved` events) and spreads the frame's readings along them in order (`pen::spread`), so each point has its own pressure. The engine already blends pressure between points dab by dab.
- On pen-up, the last frame's moves and readings are painted **before** the stroke finishes, so the line thins out as you lift.
- Ink's size response to pressure is now full (`size_pressure` 1.0, was 0.85): a light touch thins the line to 10% of its width (was 24%), so tapers have room.

### Lift-off without lag: the stroke preview (2026-10-14)
**Lift-off** tapers the end of a stroke when you let go. To do that the engine has to *hold back* the last dabs (up to 1.5 brush widths, at most 60 px) until it knows where the stroke ends. Dabs also only go down every **spacing** step. Both are in canvas pixels, so the paint used to trail behind the cursor: Kevin's "test" brush (lift-off 0.94, spacing 0.56, 90 bristles) trailed by ~70 canvas px, which is ~27 screen px at fit but **~560 screen px at 800%**. It felt like lag, but the app was running at full speed (benchmark: under 2 ms of work per frame).

**Fix:** every frame, `Stroke::preview` paints the held-back dabs plus one at the cursor at full strength, using a *copy* of the stroke (so paint load, picked-up color and bristles aren't changed), after saving the pixels underneath. Next frame (and on pen-up), `Preview::restore` puts those pixels back before the real stroke continues. On pen-up the real tapered ending replaces the preview. The finished stroke and undo are exactly as before. Cost: ~1 ms per frame with the 90-bristle brush; still 120 Hz at every zoom.

### Big brushes without lag (2026-11-24)
Big brushes lagged: at radius 200 the engine needed ~38 ms per frame (about 26 frames a second) on a 2480 × 3508 painting, before drawing the screen. A headless timing of one drag frame (put the preview back, paint the new dabs, paint a new preview, flatten the changed area for the screen) showed two causes. Each dab's pixels were painted on **one CPU core**, and the tip's angle (`sin`/`cos`) was worked out again **for every pixel**. The preview also saved and put back a box twice as wide as the brush can reach.

**Fix:**
- A dab of 64 × 64 pixels or more paints its rows on **all cores** (rayon). No pixel of a dab depends on another, so the result is the same as painting the rows one by one. Smaller dabs (and each bristle hair) stay on one core, where handing out rows would cost more than it saves.
- The tip angle's `sin`/`cos` is worked out once per dab (`Brush::coverage_turned`, `textured_coverage_turned`).
- The preview's box is the brush's true reach: radius × (1 + scatter) + 2 px. Pressure, taper, jitter and lift-off only shrink a tip. Bristle brushes keep the wider box (2 × radius + 6), because their hairs splay and trail behind.
- Putting the preview back no longer copies the wet paint just to count it.

**Result** (milliseconds per frame, a brisk drag with the default Oils & Acrylics brush, release build):

| Radius | Before | After |
|---|---|---|
| 14 | 3.0 | 2.5 |
| 50 | 8.2 | 3.1 |
| 100 | 17.2 | 3.8 |
| 200 | 38.5 | 7.4 |

The finished painting is **bit-for-bit the same** as before at every size (same checksum of every buffer and of the flattened image). A bristle brush at radius 200 takes ~13 ms. What's left at big sizes is mostly the preview, which paints the held-back taper dabs again every frame.

**Other tools:** Erase removes thickness (wet and dried). Ink, pencil, marker and airbrush add none; over wet paint they dry the color and the thickness under them. Dry Layer turns wet thickness into dried; Rewet makes it all wet again.

**Lighting** (on screen and in exports): the stacked thickness of all visible layers gives a slope (averaged over 1 and 2 px), lit from the paper's Light angle at 40° height: brightness 0.35–1.8× by how much a slope faces the light, plus a gloss highlight (`cos³²`, minus what flat paint would get, so only slopes shine). Thick paint hides up to 85% of the canvas weave. Settings: Impasto depth and Gloss (Paper panel), Thickness (Properties).

**Cast shadows** (2026-10-13): from each pixel, step up to 24 px toward the light; if the stacked thickness (× steepness) rises above the ray (which climbs `tan(light height)` per pixel), the pixel is shaded by up to 55% × Shadows, softer for paint just above the ray and for distant casters; the ray stops once it's above the thickest paint in the window. Redraws reach 26 px around a change.

**Ideas not built yet:** per-bristle ridges from the bristle engine, heightmap export, a "keeps flowing" brush option (see above). (Per-layer impasto depth and the palette knife were built 2026-10-13.)

## Engraving: taper and hatching (2026-10-14)
Kevin wants drawings that look like wood or steel engravings: lots of parallel lines that follow the form and come to a point at both ends. Ink could only taper when the pen lifted, and every line had to be drawn by hand.

**Taper** (a brush setting, Properties and Brush Creator → Stroke, 0–1): both ends of every stroke come to a clean point, even with a mouse. Unlike lift-off, the end doesn't fade or break up.
- Each end's length is `taper × 16 brush radii`, at most 300 px.
- The start: dabs are sized by how far along the stroke they are (`1 − (1 − t)²`, a quick swell like a burin cut).
- The end: the engine holds back that many dabs (like lift-off) and sizes them by their distance from the end on pen-up. The live preview already draws the point at the cursor, so what you see while drawing is what you get.
- **Both ends** checkbox (under the slider, added 2026-10-14): off = the stroke is full size at one end and tapers to a point at the other. **⇄ Reverse** picks which end: off, it starts full and ends at a point; on, it starts at a point and ends full, and a hatch's Break up moves to the start with it. For hatch lines the end is the second rail (Across), or where you finished drawing the rails (Along). Engine: `Brush::taper_ends` (`TaperEnds::Both / Start / End`); only the end needs dabs held back. Agents: `set_brush taper_ends "both" / "start" / "end"`. Since 2026-10-15 these are always shown, greyed out while Taper is 0 (picking a preset often sets Taper to 0, which used to make them vanish). On the Hatch tool they sit at the top of Properties with Lines and Edge rail.

![Oxide Taper Ends Test](Attachments/Oxide-Taper-Ends-Test.png)
*Hatch lines with taper 0.9: both ends, end only, start only (Reverse).*
- Presets in a new **Engraving** group: Engraver (3 px, taper 0.6), Engraver Fine (1.5 px, 0.8), Engraver Bold (6 px, 0.5).

**Hatch tool** (H): drag a guide curve ("rail") along one side of a shape, then another along the other side, and evenly spaced lines fill between them. Code: `oxide-commands/src/hatch.rs` (shared by the app and the `hatch` agent command), `oxide-app/src/app/hatch.rs` (the tool).
- **Lines:** Across (rail to rail, like a leaf from midrib to edge) or Along (beside the rails, morphing from one to the other, like down a stem).
- **Spacing** (px), **Fade** (each line thins from start to end: Across, toward the second rail; Along, toward where you finished the rails. Fixed 2026-10-14: Along used to thin whole lines toward the second rail instead. Uses pressure, so the brush's size-pressure must be on, which it is for Hatch), **Slant** (lines lean toward where you finished the rails, like veins toward a leaf tip), **Bend**, **Wobble** (lines bow and stop short a little so it looks hand-cut).
- The hatch tool's own brush starts as a 2 px Engraver line (taper 0.6), so each line tapers.
- Until you do anything else, changing any setting (or the size, color, taper) redraws the last hatch in place: it undoes it and paints it again with the same rails and wobble. Esc lets go of a half-drawn first rail.
- Rails drawn in opposite directions are turned around automatically, and drawn rails are smoothed so hand jitter doesn't show.
- The whole hatch is one undo step.
- **Break up** (slider 0–1, added 2026-10-14; first a checkbox, which is now 0.5): lines break into dashes, then dots, as they thin, the way engravers show light on a form. Each line is solid at first, breaks over its last `0.9 × amount` (with a taper at **both ends**, over `0.45 × amount` at each end, so at 1 both ends break up and only the middle stays solid) (and, with Fade, wherever it has thinned past `0.6 × (1 − amount)`), with dashes shrinking from ~12 line widths to a dot and gaps widening from ~1 to ~3 widths, a little random. The pieces are painted as short untapered strokes sized by the line's own taper, so the line keeps its pointed shape and short dashes don't vanish.

![Oxide Hatch Leaf Test](Attachments/Oxide-Hatch-Leaf-Test.png)
*Test render (oxide-run): top half spacing 7, fade 0.6, slant 1, bend 0.3; bottom half spacing 8, fade 0.5, slant 1, bend −0.3; rails stroked with a 2.5 px Engraver.*

![Oxide Hatch Break Up Test](Attachments/Oxide-Hatch-Break-Up-Test.png)
*The same leaf with Break up 0.5.*

![Oxide Hatch Break Up Range](Attachments/Oxide-Hatch-Break-Up-Range.png)
*Break up 0.15, 0.5 and 0.9 (fade 0.5, spacing 7).*

- **Edge rail** (Along only, checkbox, added 2026-10-14): after the two rails, drag a third (drawn in orange) across the gap: the curve the lines start on, like the round edge of a form, instead of the straight line between the rails' first points. It can run past the rails (only the part between them is used); drawn near the rails' far end, the lines end on it instead. The lines ease back into the plain two-rail shape by their other end (a Coons patch on three sides). Engine: `hatch_lines_with_edge`; agents: `hatch edge [[x, y], …]`.

![Oxide Hatch Edge Rail](Attachments/Oxide-Hatch-Edge-Rail.png)
*Along, without and with an edge rail (the circle).*

- **Clear button** (added 2026-10-14, under the hint in Properties): **✖ Clear rails** drops the rails drawn so far (same as Esc); after a hatch, while it can still be redrawn, it becomes **✖ Remove hatch**, which takes the hatch back (Undo).

- **Move** (added 2026-10-15): while the last hatch is live, **✥ Move** makes canvas drags slide its rails (edge too) and the arrow keys nudge it (1 px, Shift 10 px); it's redrawn by the same undo + repaint as a setting change, so paint under it stays put. Rotate/scale aren't built.

- **Vary thickness** (slider 0–1, added 2026-10-15): each line gets a random overall width (±25% at 1) times two slow sine swells along it (±45%, repeating every ~60–500 px, random phases). Done in `vary_width`: the brush is enlarged by the biggest possible swell and size_pressure set to 1, and each point's pressure is recomputed so the size = brush's own pressure response (where Fade lives) × the variation. Its own random seed, so it doesn't reshuffle Break up. Agents: `hatch vary`.

![Oxide Hatch Vary Thickness](Attachments/Oxide-Hatch-Vary-Thickness.png)
*Vary thickness 0, 0.5 and 1.*

**Ideas not built yet** (from the same discussion): a "Broken line" option for ordinary brush strokes (hatches have Break up), a white-line engraver for scratchboard, Repeat Last Stroke, a Threshold command (pure black and white for print), crosshatch (a second hatch at an angle in one step).

## Palette knife (built 2026-10-13)
A tool of its own (**Knife, K**), using the wet engine with `Brush.knife`:
- **Spread** (loaded): fresh paint is **flat-topped** (`ReliefDab.flat`: full thickness wherever the blade covers more than 35%, no √coverage grooves), no bristle streaks (no tip texture), **strong plowing** (0.85 × pressure) with **sharp edge ridges** (push 3.5× the wet thickness under it). Running low, it skips over the canvas tooth (higher grain, via `reach`) instead of breaking into streaks.
- **Scrape** (empty, Blend-like): wet paint under the blade comes off (`ReliefDab.scrape`, by blade coverage, up to 95% per pass) and it re-deposits only 15% of what it drags: a thin smeared film. Dried paint is untouched.
- **Blade units:** a pixel is under a thin blade only for the blade's thickness, so knife effects are per `step / (2 × radius × roundness)`, i.e. one pass of the blade = the full effect at any spacing. (First version used the radius: the scrape removed only ~25%.)

## MultiColored brush (built 2026-10-13)
Shortcut ⌥M. `Brush.colors` (2–6) are loaded **side by side across the tip** (along the tip's own x axis, which is across the stroke for follow-stroke brushes): even bands with short soft seams (`multicolor::band_at`).
- **Stamped tips:** each pixel of a dab takes the band color for its position across the tip (`DabStyle.bands`, with a pigment per band for pigment mixing). The brush's wet paint keeps one color per band: each band picks up the wet paint under **its own part of the tip** (a first version picked up the whole tip's average and washed the stripes out), and is fed by its own loaded color.
- **Bristle brushes:** each hair is loaded with the band color where it sits; everything else is per hair already.
- **Blending:** the loaded colors drift toward their (pigment) average by `1 − (1 − 0.045 × (0.5 + oiliness))^travel` per step, so oily paint mixes on the brush faster; first version (0.08) went muddy by mid-stroke.
- A MultiColored brush starts each stroke clean (no dirty-brush carry-over).

## Color noise (built 2026-12-01)
A brush shifts its own color a little as it paints, so strokes don't look like flat digital color: lively, streaky paint, grass and leaves with their light and shade already in, without changing the color by hand. Jitter (angle, size, scatter) changes a dab's shape; color noise changes its color. How to use it: [[Oxide Tools & Brush Properties]] (Color tab).

![color-noise](Attachments/color-noise.png)
*Test render (not art), off on the left, on on the right. Top: per stroke (oils, round, hue 0.15, lightness 0.6), each grass blade its own shade. Middle: per bristle (Bristle Flat, hue 0.08, lightness 0.35), streaks of different shades. Bottom: per stamp (marker, Sponge, hue 0.27, lightness 0.57), every dab different.*

**Settings** (`oxide_engine::ColorNoise`, in `Brush.color_noise` and `BrushShape.color_noise`, so it's saved with brush presets and each tool's settings):
- **On/off** (`enabled`), kept separate from the strengths so turning it off and on keeps them.
- **Mode** (`NoiseMode`): **Per stroke**: each stroke gets one new color; works with every brush. **Per bristle**: each hair of a bristle brush gets its own shade, in a new order each stroke; bristle brushes only. **Per stamp**: each dab gets its own shade; stamped tips only. A mode that doesn't fit the brush does nothing (`NoiseMode::fits`), and the UI greys it out.
- **Hue, Saturation, Lightness**, each 0–1. The shift goes both ways around the picked color: hue up to ±180° at 1, chroma × (1 ± strength), and OKLab lightness ± 0.35 × strength. Each amount is uniform random in that range. A chroma beyond what sRGB can show is brought back by bisection at the same lightness and hue, so colors near the edge of the gamut barely get richer and the saturation noise mostly shows on the duller side. Each part has a direction (`NoiseDir`: both, up or down; in files `hue_dir` / `saturation_dir` / `lightness_dir`, written only when not both): both draws −1..1, up 0..1 and down −1..0 before the strength is applied.

**How it works** (`oxide-engine/src/color_noise.rs`)
- The shift happens in **OKLCH** (perceptual, so a lightness step looks the same size for every hue). Each of the three values gets its own uniform random number in −1..1, taken from a seed. A color the screen can't show keeps its hue and lightness and loses chroma until it fits (a bisection). The result goes through pigment mixing like any picked color.
- **Per stroke:** `Stroke::begin_at` shifts the brush color once, from the stroke seed. That becomes the stroke's `color`, so it is the wet brush's loaded paint, or a dry brush's color for every dab.
- **Per stamp:** `stamp_color` shifts each dab's paint from its dab seed. On a wet brush only the paint laid down is shifted: the brush's own paint and its pickup aren't, so the noise doesn't wander off over a long stroke.
- **Per bristle:** after the hairs are laid out, each hair's loaded paint and its current paint are shifted, from the stroke seed and the hair's index. The hairs are the same every stroke but the seed isn't, so the shades land on different hairs each time.
- **Same colors every time:** the seeds are the same ones the jitter uses (from where the stroke starts). Replays, oxide-run scripts and Record Actions therefore give exactly the same colors.
- **Off with a MultiColored brush** (`Brush::noise_in`), because its colors are already chosen.
- **Works with a dirty brush.** The plan said to switch it off, but the dirty brush is on by default, so that would have hidden the feature most of the time. A dirty tip starts with the last stroke's paint and cleans up toward this stroke's (shifted) color, as it already does for a plain color.

**Agents and scripts:** `set_brush` takes `color_noise` (true/false), `color_noise_mode` ("stroke", "bristle", "stamp") and `color_noise_hue` / `_saturation` / `_lightness` (0–1). `color_noise_hue_dir` (both / forward / back), `color_noise_saturation_dir` (both / richer / duller) and `color_noise_lightness_dir` (both / lighter / darker) pick a direction; up / down also work. `info` and `list_brushes` show `color_noise` (null when off). Record Actions writes the changes. A converted recording's starting brush (`START_BRUSHES` in `recordings.py`) sets `color_noise: false`. Recordings converted before that are still recognized.

**Not done (from the plan):** a separate floating Color Noise panel. The controls are in the Brush Creator's **Color** tab, and you can add them to any painting tool's **Quick** section, which can stay open while you paint. Metallic paint (high lightness noise on glossy paint gives a metallic look) waits for metallic materials.

**Related brush ideas from the same review** (also not built):
- **Scatter count**: how many dabs each step of the stroke puts down (1 = today). With some scatter and size jitter you get clusters of dabs instead of a single row. That thickens and widens the stroke, and it multiplies nicely with per-stamp color noise. Without scatter it mostly costs speed.
- **Random flip X / Y**: mirror a dab at random along its own x or y axis, so an uneven tip (fan, foliage) repeats less. The axes are the tip's own, so they swap visually when the tip is turned. A second (dual) tip would flip along with it.

## Order to build (proposal)
1. **Pigment mixing** (milestone 5): improves every brush type, including bristles, since each bristle mixes paint
2. **Texture-stamp tips** + paper grain: smaller step that extends what we have
3. **Bristle engine**: bigger and the most rewarding, best once pen pressure and tilt work (milestone 2)
4. ✅ **Impasto** (milestone 6): height from stamps (bristle streaks make ridges), plus lighting, impasto depth, and gloss (2026-10-13). Real bristles will add their own ridges later.

## Open questions
- How many bristles before it gets slow on the CPU? This may be the point where painting moves to the **GPU** (wgpu compute).
- Do stamp brushes and bristle brushes share one preset list (tagged by type), or separate "Texture Brushes / Bristle Brushes" groups, such as two tabs in the Brush Creator?

## Loading = how solid the stroke is (2026-11-14)
Kevin checked Loading at 15 / 65 / 84 / 100: in Oxide every Loading above 0 came out almost opaque, because wet dabs composited *over* each other and ~25 overlap at every pixel (spacing 0.04), so a weak dab still piled up. Now:
- **Build-up instead of stacking:** wet dabs set `DabStyle::flow = Some(share)`, with `opacity` = how solid the finished stroke is. In `dab_with`, `strength = 1 − (1 − opacity)^(share × min(1, 3 × coverage))`, so anywhere the brush covers fairly well builds up to exactly the stroke's opacity whatever the spacing (`Brush::spacing_share` = step / brush width); only the soft rim stays lighter. Bristle hairs use share 0.3 (about three of a hair's dabs overlap). Other dabs keep `flow: None` (`coverage × opacity`).
- **The curve:** `loaded_cover(L) = 1 − (1 − L)^1.6` (0.15 → 0.23, 0.65 → 0.81, 0.84 → 0.95, 1 → 1), plus what an oily brush smears.
- **Low loading drags:** `loading_dryness(L) = 0.7 × (1 − L)²` feeds the dry-brush dryness (weak bristle streaks drop out, the paint catches the paper's peaks); bristle brushes get fewer hairs touching.
- **Taps:** a single dab has nothing to build up with, so it lays down the full amount (`Stroke::placed`, `flow_share`). Wet brushes therefore always hold back their latest dab until the next one or `finish` (dry brushes still hold nothing back).
- Over wet paint, low loading glazes and mixes with it; full loading covers.
- **Firm brushes cover dab by dab:** `Flow` also carries `firm` (set opacity × `loaded_cover`, before pen pressure). From 0.85 to 1 the strength eases from the build-up to plain `coverage × opacity`. Thin layers over different wet paint each pigment-mix, so a fully loaded brush built up in layers turned yellow-over-blue green; firm brushes now simply cover. Paint & Mix lays `0.8 + 0.2 × pressure` of the fresh paint.
