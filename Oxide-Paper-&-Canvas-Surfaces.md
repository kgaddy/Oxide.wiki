Back to [[Oxide|Home]] · See also [[Oxide Brush Engine]] · [[Oxide Feature List]] · [[Oxide Progress]]

**Status:** ✅ first version built 2026-10-13: six surfaces, depth, scale, light, grain/reach interaction, undo, save. Not yet: friction, wet settling, preview thumbnails, imported papers. See [[Oxide Progress]].

## How another app does it (Kevin's notes, 2026-10-13)
another app handles paper textures through **high-fidelity, physics-based simulation derived from real-world materials**. Instead of applying a **flat overlay**, it treats the canvas as a **3D surface with depth and friction**, which directly affects how digital paint **flows and settles**.

What that means:
- The paper isn't a picture laid over the painting. It's a **height field** (hills and valleys of the tooth or weave) with **friction**.
- The brush **interacts** with that surface:
  - A light or dry stroke **catches on the peaks** and skips the valleys. That's the broken, sparkly texture of dry-brush on rough paper or canvas.
  - A loaded, wet stroke **fills the valleys** and covers more evenly.
  - Wet paint **flows and settles** into the low spots (more dramatic for watercolor; subtle for oils).
- The surface is **lit**, so you see the paper's relief, and later the paint's relief (impasto) on top of it.
- Real-world surfaces: hot-pressed (smooth), cold-pressed, rough watercolor paper, canvas weave, linen, panel, toned papers.

## Plan for Oxide
### 1. The surface model (engine)
- A **`Paper`** = **height map** (0..1 per pixel, tiled across the canvas) + **friction** + **color/tone** + **scale**
- Generated **procedurally** (clean-room: our own, never another app's assets):
  - **Smooth / hot press:** fine low-amplitude noise
  - **Cold press:** medium-scale bumpy noise (layered value/Perlin noise)
  - **Rough:** larger, deeper bumps
  - **Canvas / linen:** woven pattern of over-under threads plus fiber noise
  - **Panel / gesso board:** nearly flat with faint brush marks
  - Optionally **imported** from a grayscale photo of real paper Kevin scans himself
- Tileable, so it repeats seamlessly across any canvas size

### 2. Paint ↔ surface interaction (brush engine)
- Per pixel, the deposit is shaped by **height vs. how "deep" the brush reaches**:
  - `reach` = f(loading / paint left, pressure later, oiliness, brush hardness)
  - deposit × smoothstep(1 − reach, ..., height) → paint lands on peaks first, then fills valleys as reach grows
- **Friction** slows smearing and pickup on rough surfaces (more drag, more broken strokes)
- **Dryness** (from [[Oxide Brush Engine]] / natural tips) and **lift-off** combine with the surface: running-dry strokes skip valleys, giving dry-brush scumbling on canvas texture
- **Wet paint settling:** optionally let wet paint creep slightly into valleys over time (subtle for oils; skip at first)
- Interacts with **Dry layer**: dried paint doesn't flow. The surface still affects new strokes on top.

### 3. Rendering
- **Light the surface:** compute normals from the height map, then simple directional lighting (Lambert + a little specular) so the tooth/weave is visible
- Thin paint **shows the surface through it**. Thick paint (impasto, milestone 6) **builds its own height on top** of the paper height, and the same lighting shows both. Impasto depth and gloss controls plug in here.
- A **"Show paper texture"** toggle and a **light direction** setting
- Performance: lighting the whole canvas every frame on the CPU may be slow. A good candidate to move to the **GPU (wgpu shader)**: height → normal → lit color. Possibly the first GPU piece of Oxide.

### 4. UI
- **Paper selector** at the bottom of the Layers panel
- **Paper settings:** type, scale/grain size, roughness (height strength), friction, paper color (already exists)
- **Instant paper preview**: live thumbnail of each paper while choosing
- Changing paper should be **undoable** and **saved in `.oxide` files** (paper type + parameters, or the height map itself if imported)

### 5. Data & files
- `document.toml` gets a `[paper]` section: `kind`, `scale`, `strength`, `friction`, `color`, and optionally `height = "paper/height.f32"` for imported papers
- Old files without `[paper]` load as **smooth paper** (current behavior)

## Suggested order (tomorrow)
1. Procedural height maps for 3–4 paper types + a lit paper display (no paint interaction yet). You'll *see* the paper.
2. Paint ↔ height interaction (peaks first / fill valleys) + friction
3. Paper selector UI + save/load + undo
4. Later: wet settling, imported scanned papers, GPU lighting, impasto on top

## Open questions for Kevin
- Which surfaces matter most for oils, acrylics, and ink? Probably **canvas weave**, **linen**, **panel/gesso board**, **smooth bristol** (ink), and a **cold-press** paper.
- Should the paper texture be visible on blank areas, or only show through paint?
- Fixed light direction, or adjustable?
