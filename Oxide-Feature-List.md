Back to [[Oxide|Home]] · See also [[Oxide Vision & Features]] · [[Oxide Development Plan]] · [[Oxide Progress]]

The features a natural-media painting app needs (2026-10-12), sorted by priority for Oxide's focus: **oils, acrylics, and pen & ink**. Statuses last checked against [[Oxide Progress]] on 2026-12-01.

**Tiers**
- **Core**: what makes Oxide Oxide; development plan milestones 1–6
- **v1**: needed to feel like a real app
- **Later**: nice to have
- **Out**: not planned (mostly watercolor flow effects, or outside Oxide's scope)

**Status:** ✅ done · 🟡 partly done · no mark = not started

## Brushes & paint
| Feature | Tier | Notes |
|---|---|---|
| Oils & acrylics (wet paint) | Core ✅ v1 | One combined tool; oiliness makes it oil-like or acrylic-like |
| Pigment color mixing | Core ✅ | Kubelka-Munk, spectral.js port; Edit → Natural Colors toggle |
| Impasto engine (thick paint) | Core ✅ | Relief map per layer, 2026-10-13; per-layer impasto depth ✅ 2026-10-13 |
| Lighting for impasto with soft shadows | Core 🟡 | Directional light + gloss + soft cast shadows + light height ✅ 2026-10-13; environment lighting later |
| Inks (pen & ink) | Core ✅ | Smooth pressure width (2026-10-14); **Taper** setting points both stroke ends (2026-10-14); nib angle via roundness + rotation |
| Engraving: Engraver brushes + Hatch tool | Core ✅ 2026-10-14 | Engraver / Engraver Fine / Engraver Bold presets; Hatch tool (H) fills between two drawn rails, Across or Along, with Edge rail, Fade, Slant, Bend, Wobble, Vary thickness, Break up, Move / nudge and Clear (2026-10-15). User guide: [[Oxide Hatch Tool]]; see [Oxide Brush Engine](Oxide-Brush-Engine#engraving-taper-and-hatching-2026-10-14). Later: a far-end edge rail, rotate/scale, one-step crosshatch |
| Brush line stabilization | Core ✅ | Pulled-string stroke smoothing + pressure smoothing in Window → Pen settings, 2026-10-13 |
| Bristle brushes | Core ✅ | Hair engine built 2026-10-13 (5 presets, Brush Creator controls, agents); see [[Oxide Brush Engine]] |
| Dirty brush (carries leftover color) | Core ✅ | Falls out of the pickup model |
| Multicolor brush for oils | v1 ✅ | MultiColored brush (⌥M), 2–6 colors, 2026-10-13. Saving color sets later. Its controls live in the Quick section (MultiColored brush item), not the Color panel (2026-12-04) |
| Blend & smudge tools | v1 🟡 | Smudge ✅ and Palette knife ✅ (2026-10-13); a separate Blend tool is a greyed-out placeholder in the tool rail |
| Fill tool | v1 ✅ | Paint bucket (F), 2026-11-30: area bounded by all visible layers, paint on the current layer; Tolerance, Grow, Opacity, Wet paint. See [[Oxide Fill Tool]] |
| Wet / dry the painting | v1 ✅ | Dry layer ⌘D, Rewet and Show wet in the panel; Dry all ⇧⌘D in the Layer menu; two buffers per layer |
| Express Oils (faster, simpler oils) | v1 | A lighter preset of the oil engine |
| Dry tools: pencil, marker, airbrush | v1 ✅ (basic) | Simple dab brushes |
| Texture tips + jitter | v1 ✅ | Sponge, Chalk, Splatter, Dry Brush, Rag, Speckle presets, 2026-10-13. Later: per-dab opacity jitter, dual tip |
| Color noise (hue / saturation / lightness shift per stroke, per bristle or per stamp) | v1 ✅ | 2026-12-01: Brush Creator → Color tab, or the Quick section; `set_brush color_noise…` for agents. Off with a MultiColored brush. See [Oxide Brush Engine](Oxide-Brush-Engine#color-noise-built-2026-12-01) |
| Scatter count, random flip X / Y | Later | Several dabs per stroke step; mirrored dabs. In the same section of [[Oxide Brush Engine]] |
| Pastels | Later | Needs paper-grain interaction; greyed-out placeholder in the tool rail |
| Favorite & recent brushes | v1 | Brush preset groups exist (2026-10-13), but no favorites or recently used list |
| Multi-select and drag to reorder brushes, colors, papers | Later | Long-press or ⌘/⇧-drag so items don't move by accident; the picked-up thumbnail grows a little |
| Brush creator (edit/save presets) | v1 ✅ | Brush Creator window, saved presets, preset groups (2026-10-13) |
| Volume presets (impasto thickness) | v1 | |
| Liquify tool | Later | |
| Metallic materials | Later | A specular channel on top of impasto |
| Gouache | Later | Opaque, matte; possibly a variant of acrylic |
| Watercolor | v1 🟡 | Watercolor tool (W), first version 2026-11-30: each stroke settles (spreading, crisp darker edges, granulation, wet-in-wet bleeding into wet paint), shown live while painting; glazing over dried paint mixes like transparent paint; clear water, lifting, drying over time and backruns (2026-11-30). Not a live fluid simulation: paint doesn't keep flowing after the stroke settles. See [[Oxide Watercolor Tool]] |
| Watercolor drips, live flow over time | Out | Needs a live fluid simulation |
| Tilting the canvas for flow, blowing wet paint | Out | Watercolor features |
| Masking fluid layer | Out | Watercolor feature |

## Canvas, layers & color
| Feature | Tier | Notes |
|---|---|---|
| Realistic papers & canvases (surface textures) | Core ✅ v1 | 6 procedural surfaces, lit; paint catches the tooth via grain/reach. See [[Oxide Paper & Canvas Surfaces]]. Import your own paper scan and deckled edges are greyed-out placeholders |
| Layers | v1 ✅ | Rename: double-click a layer in the list (or right-click → Rename…), or the Name field below it; Enter keeps it, Esc cancels (2026-10-14). A hidden layer's eye button shows a dimmed 👁 with a slash. Drag a layer up or down in the list to reorder it, or into or out of a group (2026-12-19); ⏶/⏷ still move one step |
| Layer settings (opacity, blend mode) | v1 ✅ | Opacity; 16 blend modes (2026-10-13), kept in PSD export |
| Layer groups | Later ✅ | ⌥⌘G, one level deep, group opacity (2026-10-13). Drag layers into and out of groups, and drag a group's header to move the whole group (2026-12-19). Name a group on its header: a new group's name is ready to type, or double-click the header (or right-click → Rename group…) (2026-12-19). Later: groups inside groups, group blend modes |
| Layer masks, clipping masks | Later | Masks were built 2026-10-13 and taken out of the app 2026-11-15 (the engine still has them, and old files still open masked). No clipping masks |
| Filter layers | Later | |
| Color picker / wheel | v1 ✅ | Pick from the painting: Picker tool (I), **Pick** button next to ⇄ Swap (one pick, then back to your tool), or hold **⌥** and click the canvas with any tool except Select (2026-10-14). Primary/secondary color + swap, Mix Color (X) (2026-10-13) |
| RYB color wheel | v1 ✅ | HSV / RYB switch above the wheel, 2026-10-13 |
| Classic color picker | v1 ✅ | Settings → Color picker: **Wheel** (hue ring) or **Classic** (saturation/brightness square with hue, saturation and brightness sliders); remembered (2026-11-19) |
| Color mixing palette (mix on a virtual palette) | v1 ✅ | Paint/Blend/Erase/Pick on a small second document; saved with the painting; palette library later |
| Named color groups | v1 ✅ | 2026-12-05: **New color group…** in the Color panel makes a named set of swatches ("Skin tones", "Sky"). **+** adds the current color; right-click a swatch to remove it; right-click a group's name to rename, reorder or delete it; click the name to fold it. Saved in the app settings, so they're in every painting. Also a Quick section item. See [[Oxide Progress]] |
| Color harmonies, gradient slider | Later | |
| Selection tools, magic wand, paint selection | Later 🟡 | Select tool (L): rectangle, ellipse, lasso, add/subtract/intersect, feather, invert, fill, clear; cut/copy/paste and transform the selection (2026-10-13). Not yet: magic wand / select by color, paint a selection, expand/contract, save/load selections |
| Selection: fill with the picked color, expand / contract, live feather, rough edges | Later | Picking a color while a selection is active fills it, and opacity can still change while it stays active. Expand/contract by a set amount (rings, frames, concentric shapes). Feather and the fill update live. **Roughness** breaks a feathered edge along the layer's impasto and the paper's grain, so a stencil-sharp shape looks painted into thick paint. Outline drawn around every selected pixel, not only half-selected ones |
| Clone tool | Later | (Fill tool ✅ 2026-11-30, see above) |
| Patterns & gradients | Later | |
| Gradient dithering | Later | Add a little noise to gradients so they don't band |
| Transform & warp | v1 🟡 | Move / scale / rotate / flip ✅ 2026-10-13 (⌘T), also on just the selection; deform, perspective, warp later |
| Canvas & image resize | v1 🟡 | Crop ✅ 2026-12-08: Image → Crop… (⌥⌘C, a box with handles; common art ratios such as 4 : 5, 3 : 4, 2 : 3, 5 : 7, 11 : 14, A paper and golden, portrait or landscape) and Crop to Selection; one undo step (see [[Oxide Cropping]]). Resize the image / canvas size later |
| Color management, soft proofing, gamut warning | Later | sRGB only (greyed-out profile choice in New Artwork) |
| Gamma correction, color filters, color range | Later | |
| Image color tracing | Later | |
| Fractal image processing | Out | |

## Interface
| Feature | Tier | Notes |
|---|---|---|
| Light & dark UI | v1 ✅ | Themes: Graphite (dark), Porcelain (light), Classic, plus your own theme files (2026-10-13). See [[Oxide Themes]] |
| Customizable interface (panels) | Later 🟡 | Two icon rails; each section opens as a popover you can drag, resize, and leave open together ✅ 2026-11-23 (replaced the draggable side panels); per-tool **Quick** section with the controls you choose (tool properties, colors, Dry) ✅ 2026-10-29 (see [[Oxide UI Layout]]) |
| Undo / redo | v1 ✅ | Essential |
| Zoom, pan, rotate the canvas | v1 ✅ | Zoom, pan, rotate (hold R + drag), flip and greyscale views, Fit to Window (2026-10-13/14) |
| Preview panel (navigator) | v1 ✅ | Navigator with the view box, rotate and flip controls |
| Straight line, ruler & perspective tools | v1 | Important for ink work. **Straight lines done 2026-12-04**: Shift-drag, Shift-click to join, ⌥ snaps to 15° (see [[Oxide Shared Brush Settings]]). Ruler and perspective still to do |
| Multiple reference images & reference guides | v1 🟡 | One Reference Image window ✅ 2026-10-13 (Window → Reference image); the photo is saved in each `.oxide` ✅ 2026-10-20; multiple images later. Ties in with Paint Project Studio ideas |
| **Tracing layer** (each stroke picks its color from a reference image at the stroke start; layer marked "T", locked) | v1 ✅ | |
| Custom keyboard shortcuts | v1 | |
| Full-screen mode | v1 | |
| In-app help | v1 ✅ | The wiki, bundled into the app (2026-11-18) |
| Instant paper preview | Later | |
| Hide on-screen status notifications | Later | A setting to turn off the pop-up status icons (file, layer, selection, undo, autosave) |
| View at print size | Later | |
| Multi-touch gestures | Later | |
| Retina display support | v1 ✅ | Retina on in the app bundle |
| Translations | Out | English only for now |

## Files
| Feature | Tier | Notes |
|---|---|---|
| Native file format (keeps height and wet data) | v1 ✅ | `.oxide` zip with dry and wet paint, thickness (relief and wet relief), groups and the reference photo |
| PNG, JPG, TIF, BMP, WEBP import/export with alpha | v1 ✅ (export) | All five with transparency, 16-bit, DPI. See [[Oxide Export Formats]]. Not yet: lossy WebP, ICC profiles |
| JPEG background color | Later | JPEG has no transparency: choose the color empty areas get on export, per export or as a default in Settings |
| Drag & drop images | v1 ✅ | Drop images, `.oxide`, brush files and scripts onto the window or the Dock icon; double-click `.oxide` in Finder; File → Open Recent (2026-10-13) |
| Iterative save (v1, v2, …) | v1 ✅ | ⌥⌘S |
| PSD import/export | v1 ✅ export / Later import | Layered PSD written by Oxide itself, verified with psd-tools |
| Height map export (16-bit EXR) | Later | Easy now that impasto exists. Color plus paint depth in one 16-bit EXR, for relief printing services or 3D lighting of the painting |
| Time-lapse recording | Later | Record Actions and stroke replay are the groundwork |
| Record Actions (save what you paint as an oxide-run `.jsonl` script) | v1 ✅ | Status bar ⏺ Record / File menu, 2026-10-18. See [[Oxide Abstract Commands]] |
| Import Script as Layer (paint a `.jsonl` onto a new layer) | v1 ✅ | File menu or drop the file, 2026-10-18. See [[Oxide Abstract Commands]] |
| Import `.reb` paintings (layers, wet paint, thickness) | v1 ✅ | File → Open, drop, or the `open` command, 2026-11-18. Wetness and thickness are best guesses. See [[Oxide Importing REB Paintings]] |
| Import layers from another painting | v1 ✅ | File → Import Layers from Painting…, 2026-12-10: pick a `.oxide` (or `.reb`), tick its layers; they go above the current layer as one undo step, with wet paint, thickness, masks, blend modes and groups. A painting of another size is centered (cropped if larger). Agents: `import_layers` |
| Import Photoshop (.abr) and Procreate (.brush, .brushset) brush tips | v1 ✅ | Tip shapes plus names, spacing and basic jitter (no pressure dynamics or grain; Procreate settings keys unverified); also GIMP .gbr/.gih and images. Procreate 2026-11-20. See [[Oxide Importing Brushes]] and [[Oxide Progress]] |
| Share/import brush presets | Later | |
| Image thumbnails | Later | |
| Scripting control | Later 🟡 | Headless MCP server for AI agents ✅ (see [[Oxide AI Agent Control]]); a live link that paints in the open window later |
| Windows / Linux / macOS, Apple Silicon | v1 🟡 | macOS Apple Silicon ✅; Windows and Linux builds compile and are in the release workflow but are untested (2026-10-23, 2026-11-21). No Developer ID signing, notarization or `.dmg` yet |
| Photoshop plug-in, gallery/social publishing | Out | Outside Oxide's scope |

## Oxide-specific ideas
- **AI agent control via MCP**: Claude and other agents can create, paint, mix, and export, and see snapshots. See [[Oxide AI Agent Control]]
- Deterministic stroke replay, which enables time-lapse and debugging
- Painting-aware link to Paint Project Studio references and swatches
