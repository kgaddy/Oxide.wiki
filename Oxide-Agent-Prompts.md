Back to [[Oxide|Home]] · See also [[Oxide AI Agent Control]]

How to have Claude (or another MCP agent) paint with Oxide, plus example prompts.

## Setup (once)
In Terminal:
```sh
claude mcp add --scope user oxide -- /Users/kevingaddy/Documents/Rust/Oxide/target/release/oxide-mcp
claude mcp list        # should show "oxide … connected"
```
- `--scope user` makes Oxide available in every Claude Code session, in any folder
- Start a **new** Claude Code session afterwards (`claude`). Sessions started earlier don't see new MCP servers.
- The first time Claude uses each Oxide tool, Claude Code asks permission (allow once, or allow all Oxide tools)
- If the binary was rebuilt, it's picked up the next time a session starts it. Rebuild with `cargo build --release -p oxide-agent`.

## How it works
- You ask in plain English; Claude turns it into Oxide commands (`describe`, `new_painting`, `set_color`, `set_brush`, `stroke`, `snapshot`, `save`, `export`…)
- Claude paints **headless** (no window). Results appear when it saves or exports:
  - `.png`: open in Preview
  - `.oxide`: open in **Oxide (File → Open)**. Layers are kept and **oil paint is still wet**, so you can keep blending and finish by hand (Claude does the underpainting, you finish).
- Watching Claude paint live in the open Oxide window = **phase 2** (not built yet)

## Tips for good results
- **Be specific:** size, paper (`canvas`, `linen`, `cold_press`, `panel`…), pigments, order of work (background first, dry, then details)
- **Ask it to check itself:** "take a snapshot after each stage and fix anything that looks off"
- **Pigments** by name from Oxide's list (Ultramarine Blue, Burnt Umber, Yellow Ochre, Titanium White, Cadmium Red, Alizarin Crimson, …) or as hex for your own paints
- **Mixing palette:** "add Ultramarine Blue and Burnt Umber to the mixing palette, mix a near-black, use it for the dark accents"
- **Existing paintings:** "open ~/Desktop/study.oxide, add an ink layer, outline the trees"
- **Acrylic vs. oil:** it's one Oils & Acrylics tool. **Low oiliness (0.15–0.25)** = acrylic (covers, little blending); **high oiliness** = oil (blends, drags). Drying between stages mimics acrylic's fast drying.

## Example prompts

### Quick sunset (oils)
```
Using Oxide, paint a 900×600 oil sketch of a sunset over a calm lake on
canvas. Use Cadmium Orange, Alizarin Crimson, Ultramarine Blue and
Titanium White. Block in the sky first, dry it, then paint the water with
reflections on a new layer. Check your work with snapshots as you go, then
save it to ~/Desktop/sunset.oxide and export ~/Desktop/sunset.png.
```

### Acrylic from a reference photo, in the style of John Singer Sargent
```
Using Oxide, make an acrylic painting from my reference photo at
~/Downloads/IMG_0482.jpg, in the style of John Singer Sargent's
alla-prima oil sketches.

First look at the photo and describe its main shapes, light direction
and value structure. Then:

Setup
- New painting 1200×900 (match the photo's aspect ratio), canvas
  paper, depth 0.3, toned paper color #C9B9A0.
- Tool: oils. For an acrylic feel use low oiliness (0.15–0.25),
  loading ~0.9. Flat brushes: roundness 0.35,
  rotation follow_stroke, streaks ~0.5, roughness ~0.3.
- Limited palette: Titanium White, Yellow Ochre, Cadmium Red,
  Alizarin Crimson, Burnt Umber, Ultramarine Blue. Put them on the
  mixing palette with their names, then mix a warm dark
  (Ultramarine + Burnt Umber) there.

Painting, like Sargent
1. Block in the big shapes with a large flat brush (size 40–60):
   darks and mid-tones first, a few broad strokes each, no detail.
   Paint the background around the subject.
2. Snapshot, compare with the photo, fix the drawing and values.
3. Dry the layer. On a new layer, model the forms with confident,
   directional strokes that follow the form, mid-size brush (15–25).
   Leave some underpainting showing. Keep edges varied: soft where
   forms turn away, sharp where light meets shadow.
4. Snapshot again and compare.
5. Final layer: only a handful of precise accents and the brightest
   highlights with thick, loaded, single strokes (paint mode "paint"),
   plus the darkest darks. Fewer strokes is better: Sargent's
   economy matters more than detail.

Check with a snapshot after every stage and correct anything that
drifts from the photo. Save to ~/Desktop/sargent-study.oxide and
export ~/Desktop/sargent-study.png.
```
**Why it's written this way:**
- **Acrylic:** low oiliness makes the paint cover; drying between stages mimics acrylic's fast drying
- **Sargent's method:** a toned ground, a limited palette, big shapes first, few confident strokes, varied (lost and found) edges, highlights last
- **Snapshots vs. the photo:** Claude checks its own work at each stage

## Reference photos (added 2026-10-13)
Add to a prompt: *"import my photo with import_image reference: true, then paint on the layer above; start each stroke on the color you want, use pick_color from: reference for exact colors, and lock transparency on finished layers before recoloring."*

Originally a gap: Claude judged colors by eye and estimated coordinates. Status of the planned additions (see [[Oxide AI Agent Control]]):
1. ✅ **`import_image`** (`reference: true` → **tracing layer**, [[Oxide Feature List]] §13)
2. ✅ **`pick_color` `from: "reference"`**: exact colors sampled from the photo
3. ⬜ Optionally **`reference_snapshot`**: the photo at the same scale as the canvas, for side-by-side comparison


## First real run: Sargent-style acrylic of Kevin's dog (2026-10-13)
**Prompt:** the Sargent acrylic prompt above, with `~/Downloads/IMG_0482.jpg` (Kevin's cream/apricot dog with a red polka-dot collar; warm wood floor with sun stripes on the left, grey curtain on the right).
**How it ran:** in the Claude Code session that built Oxide (started before the MCP server existed), so Claude sent the **same commands through `oxide-run`** in 6 scripts (one per stage). Each saved the `.oxide` and exported a PNG that Claude looked at before the next stage.
**Result:** `~/Desktop/sargent-study.oxide` (layers Block-in, Modelling, Accents; wet paint; palette with notes) and `~/Desktop/sargent-study.png`.

![oxide-sargent-dog-final](Attachments/oxide-sargent-dog-final.png)

| Stage | What happened |
|---|---|
| Setup | 1000×1024 (the photo is nearly square, so not 1200×900), canvas depth 0.3, toned ground #C9B9A0, oils with oiliness 0.2 / loading 0.9 / length 0.8, flat brush following the stroke |
| Palette | 6 pigments added with names in the notes. **First warm-dark mix failed** (picked from the blue end, #283971). **Redone:** umber and ultramarine overlapped with an oily brush, then Blend, giving **#3C3A34, a warm near-black** ✔ |
| 1. Block-in | Layout right; but the ears came out as thin sticks, eyes and nose were slivers (a flat brush is wrong for round features), the collar was too thin, and no sun stripes |
| 2. Corrections | Ears as broad masses, round-brush features, collar band, sun stripes (too even, like blinds), the head top carved with background. Mistake: vertical dark floor strokes read as **fence posts** |
| 3. Dry + Modelling layer | Fur following the skull, strands in the ears, bigger eyes. Mistakes: floor strokes **ran into the dog**; chest fur ticks looked like a **picket fence** |
| 4. Compare & correct | Repainted the ear and chest, glazed the stripes back. Thin streaky strokes left gaps ("woven basket") |
| 4b + 5. Solid repaint + Accents layer | **Paint mode** + a round brush to cover; then pupils, catchlights, nose light, head and chest lights, polka dots, the collar ring. Mistake: the cover-up **erased the left part of the collar** |
| 6. Fix | Collar end, strap, and ring restored; a few broken fur strokes |

<img src="Attachments/oxide-sargent-dog-stage1.png" width="300"> <img src="Attachments/oxide-sargent-dog-stage3.png" width="300">

**Kevin's verdict:** "looks like a 6 year old did it. Don't do it again." Hand-placed coordinate strokes give crude, cartoonish results. **Claude won't paint artwork for Kevin again**; the effort goes into the tools (the lessons below).

**Lessons for Oxide** (become backlog items):
1. **Reference photo support** is the biggest win: `import_image` (reference/tracing layer), `pick_color` from it, `reference_snapshot`. Claude placed every shape by estimating coordinates and judged colors by eye.
2. **Region/fill helpers** for agents: "fill/scumble this polygon with strokes" instead of dozens of hand-placed strokes (which left gaps or ran outside the shape).
3. **Lock transparency / masks / selections**: a cover-up pass shouldn't be able to wipe out finished details (the collar).
4. **Canvas texture is too strong** even at depth 0.3 (the weave shows through everything). Tune it, plus separate paper vs. paint texture visibility.
5. **For a Sargent look**: the **bristle engine** + **impasto** (thick, lit, loaded strokes), and **fewer, larger, more decisive strokes**. Flat brushes with `follow_stroke` + streaks get partway there.
6. **Prompt tips learned:** use **round brushes for eyes and noses**; when covering, use **paint mode** with overlapping strokes; mix darks on the palette by **overlapping** paints with an oily brush, then Blend; keep floor/background strokes **away from the subject's edge** (or paint the background before the subject).

The scripts for all 6 stages (`stage1–6.jsonl`, plus the Python that generated them) are in `Attachments/sargent-dog-scripts/`, a worked example of driving Oxide with JSON commands.
