Back to [[Oxide|Home]] · See also [[Oxide Vision & Features]] · [[Oxide Development Plan]]

The features a natural-media painting app needs (2026-10-12), sorted by priority for Oxide's focus: **oils, acrylics, and pen & ink**.

**Tiers**
- **Core**: what makes Oxide Oxide; development plan milestones 1–6
- **v1**: needed to feel like a real app
- **Later**: nice to have
- **Out**: not planned (mostly watercolor, or outside Oxide's scope)

## Brushes & paint
| Feature | Tier | Notes |
|---|---|---|
| Oils & acrylics (wet paint) | Core ✅ v1 | One combined tool; oiliness makes it oil-like or acrylic-like |
| Pigment color mixing | Core ✅ | Kubelka-Munk, spectral.js port; Edit → Natural Colors toggle |
| Impasto engine (thick paint) | Core ✅ | Relief map per layer, 2026-10-13 |
| Lighting for impasto with soft shadows | Core 🟡 | Directional light + gloss + soft cast shadows + light height ✅ 2026-10-13; environment lighting later |
| Inks (pen & ink) | Core ✅ | Smooth pressure width (2026-10-14); **Taper** setting points both stroke ends (2026-10-14); nib angle via roundness + rotation |
| Engraving: Engraver brushes + Hatch tool | Core ✅ 2026-10-14 | Engraver / Engraver Fine / Engraver Bold presets; Hatch tool (H) fills between two drawn rails, Across or Along, with Edge rail, Fade, Slant, Bend, Wobble, Vary thickness, Break up, Move / nudge and Clear (2026-10-15). User guide: [[Oxide Hatch Tool]]; see [Oxide Brush Engine](Oxide-Brush-Engine#engraving-taper-and-hatching-2026-10-14) |
| Brush line stabilization | Core | Pulled-string style smoothing |
| Bristle brushes | Core ✅ | Hair engine built 2026-10-13 (5 presets, Brush Creator controls, agents); see [[Oxide Brush Engine]] |
| Dirty brush (carries leftover color) | Core ✅ | Falls out of the pickup model |
| Multicolor brush for oils | v1 | Load several colors on the brush |
| Blend & smudge tools | v1 (smudge ✅) | Smudge is close to the smear engine |
| Wet / dry the painting | v1 ✅ | Dry layer ⌘D, Rewet and Show wet in the panel; Dry all ⇧⌘D in the Layer menu; two buffers per layer |
| Express Oils (faster, simpler oils) | v1 | A lighter preset of the oil engine |
| Dry tools: pencil, marker, airbrush | v1 ✅ (basic) | Simple dab brushes |
| Pastels | Later | Needs paper-grain interaction |
| Favorite & recent brushes | v1 | |
| Brush creator (edit/save presets) | v1 | Presets as files (TOML/JSON) |
| Volume presets (impasto thickness) | v1 | |
| Liquify tool | Later | |
| Metallic materials | Later | A specular channel on top of impasto |
| Gouache | Later | Opaque, matte; possibly a variant of acrylic |
| Watercolor simulation, drips, granulation | Out | Out of scope: needs a fluid simulation |
| Tilting the canvas for flow, blowing wet paint | Out | Watercolor features |
| Masking fluid layer | Out | Watercolor feature |

## Canvas, layers & color
| Feature | Tier | Notes |
|---|---|---|
| Realistic papers & canvases (surface textures) | Core ✅ v1 | 6 procedural surfaces, lit; paint catches the tooth via grain/reach. See [[Oxide Paper & Canvas Surfaces]] |
| Layers | v1 ✅ | Rename: double-click a layer in the list (or right-click → Rename…), or the Name field below it; Enter keeps it, Esc cancels (2026-10-14). A hidden layer's eye button shows a dimmed 👁 with a slash |
| Layer settings (opacity, blend mode) | v1 | |
| Layer groups | Later | |
| Layer masks, clipping masks | Later | |
| Filter layers | Later | |
| Color picker / wheel | v1 | Pick from the painting: Picker tool (I), **Pick** button next to ⇄ Swap (one pick, then back to your tool), or hold **⌥** and click the canvas with any tool except Select (2026-10-14) |
| RYB color wheel | v1 | Painter-friendly; pairs with pigment mixing |
| Classic color picker | v1 | Settings → Color picker: **Wheel** (hue ring) or **Classic** (saturation/brightness square with hue, saturation and brightness sliders); remembered (2026-11-19) |
| Color mixing palette (mix on a virtual palette) | v1 ✅ | Paint/Blend/Erase/Pick on a small second document; saved with the painting; library later |
| Color harmonies, gradient slider | Later | |
| Selection tools, magic wand, paint selection | Later | |
| Clone & fill tools | Later | |
| Patterns & gradients | Later | |
| Transform & warp | v1 🟡 | Move / scale / rotate / flip ✅ 2026-10-13 (⌘T); deform, perspective, warp later |
| Canvas & image resize | v1 | |
| Color management, soft proofing, gamut warning | Later | |
| Gamma correction, color filters, color range | Later | |
| Image color tracing | Later | |
| Fractal image processing | Out | |

## Interface
| Feature | Tier | Notes |
|---|---|---|
| Light & dark UI | v1 | egui handles this |
| Customizable interface (panels) | Later 🟡 | Two icon rails; each section opens as a popover you can drag, resize, and leave open together ✅ 2026-11-23 (replaced the draggable side panels); per-tool **Quick** section with the controls you choose (tool properties, colors, Dry) ✅ 2026-10-29 (see [[Oxide UI Layout]]) |
| Undo / redo | v1 ✅ | Essential |
| Zoom, pan, rotate the canvas | v1 | Not listed, but essential |
| Preview panel (navigator) | v1 | |
| Straight line, ruler & perspective tools | v1 | Important for ink work |
| Multiple reference images & reference guides | v1 🟡 | One Reference Image window ✅ 2026-10-13 (Window → Reference image); the photo is saved in each `.oxide` ✅ 2026-10-20; multiple images later. Ties in with Paint Project Studio ideas |
| **Tracing layer** (each stroke picks its color from a reference image at the stroke start; layer marked "T", locked) | v1 ✅ | |
| Custom keyboard shortcuts | v1 | |
| Full-screen mode | v1 | |
| Instant paper preview | Later | |
| View at print size | Later | |
| Multi-touch gestures | Later | |
| Retina display support | v1 | Comes with wgpu/winit scaling |
| Translations | Out | English only for now |

## Files
| Feature | Tier | Notes |
|---|---|---|
| Native file format (keeps height and wet data) | v1 ✅ | `.oxide` zip; height and wet data to be added later |
| PNG, JPG, TIF, BMP, WEBP import/export with alpha | v1 ✅ (export) | All five with transparency, 16-bit, DPI. See [[Oxide Export Formats]] |
| Drag & drop images | v1 | Import via the File menu works; drag & drop still to do |
| Iterative save (v1, v2, …) | v1 ✅ | ⌥⌘S |
| PSD import/export | v1 ✅ export / Later import | Layered PSD written by Oxide itself, verified with psd-tools |
| Height map export (16-bit EXR) | Later | Easy once impasto exists |
| Time-lapse recording | Later | Stroke replay makes this natural |
| Record Actions (save what you paint as an oxide-run `.jsonl` script) | v1 ✅ | Status bar ⏺ Record / File menu, 2026-10-18. See [[Oxide Abstract Commands]] |
| Import Script as Layer (paint a `.jsonl` onto a new layer) | v1 ✅ | File menu or drop the file, 2026-10-18. See [[Oxide Abstract Commands]] |
| Import `.reb` paintings (layers, wet paint, thickness) | v1 ✅ | File → Open, drop, or the `open` command, 2026-11-18. Wetness and thickness are best guesses. See [[Oxide Importing REB Paintings]] |
| Import Photoshop (.abr) and Procreate (.brush, .brushset) brush tips | v1 ✅ | Tip shapes plus names, spacing and basic jitter (no pressure dynamics or grain; Procreate settings keys unverified); also GIMP .gbr/.gih and images. Procreate 2026-11-20. See [[Oxide Importing Brushes]] and [[Oxide Progress]] |
| Share/import brush presets | Later | |
| Image thumbnails | Later | |
| WebSocket / scripting control | Later | PhotoCraft has a JSON control channel to study |
| Windows / Linux / macOS, Apple Silicon | v1 | Rust + wgpu give this for free |
| Photoshop plug-in, gallery/social publishing | Out | Outside Oxide's scope |

## Oxide-specific ideas
- **AI agent control via MCP**: Claude and other agents can create, paint, mix, and export, and see snapshots. See [[Oxide AI Agent Control]]
- Deterministic stroke replay, which enables time-lapse and debugging (PhotoCraft does this)
- Painting-aware link to Paint Project Studio references and swatches
