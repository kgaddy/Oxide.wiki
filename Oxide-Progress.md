Back to [[Oxide|Home]] · See also [[Oxide Development Plan]] · [[Oxide Setup]]

A running log of what was built, how to run it, and Rust concepts learned along the way.

## How to run
```sh
cd path/to/Oxide
cargo run -p oxide-app      # open the painting window
cargo test                  # run the engine tests
```
The first build takes about a minute while Cargo downloads and compiles the libraries. After that, builds take seconds.

## Project layout
```
Oxide/
├── Cargo.toml              workspace: lists the crates + build settings
├── crates/
│   ├── oxide-engine/       the paint engine (no UI code)
│   │   └── src/
│   │       ├── lib.rs      public API: Canvas, Color, Brush, Stroke
│   │       ├── canvas.rs   pixel grid, dabs, alpha blending
│   │       ├── brush.rs    brush settings + soft-edge falloff
│   │       └── stroke.rs   evenly spaced dabs between mouse points
│   └── oxide-app/          the desktop app (eframe = egui + wgpu)
│       └── src/main.rs     window, tool panel, mouse → strokes
```

---

## 2026-10-12: Milestone 1 (window + canvas) ✅ first version

**Built**
- A Cargo workspace with two crates: `oxide-engine` (library) and `oxide-app` (binary)
- **Engine:**
  - `Canvas`: a 1200×800 RGBA pixel grid
  - `Brush`: color, size, hardness, opacity, spacing
  - `Stroke`: places dabs at even spacing so fast mouse moves leave no gaps
  - Soft brush edges use a smoothstep falloff, with at least 1px of fade so even hard brushes are antialiased
- **App:** a window with a tool panel on the left (color picker, sliders for size, hardness, opacity, and spacing, a Clear button) and a centered white canvas on a gray background. Paint with the mouse (or the XP-Pen as a mouse, without pressure yet).
- **5 unit tests** covering coverage falloff, dab placement, edge safety, and no gaps in fast strokes. All pass.
- Debug builds are lightly optimized (`opt-level = 1`, with libraries at `2`) because per-pixel painting is laggy in a fully unoptimized build.
- Git repo initialized (`.gitignore` excludes `/target`). Not committed yet.

**Libraries:** eframe / egui **0.36.2** (wgpu backend).

**Gotchas hit**
- egui 0.36 changed its API, so older tutorials won't match:
  - `eframe::App` now uses `fn ui(&mut self, ui: &mut egui::Ui, frame)` instead of `fn update(&mut self, ctx, frame)`
  - `egui::SidePanel::left(...)` became `egui::Panel::left(...)`, and `.default_width()` became `.default_size()`
  - Panels are shown with `.show(ui, …)` instead of `.show(ctx, …)`

**How it works (simple version)**
1. Each frame, egui asks the app to draw its UI.
2. While the mouse button is held on the canvas, the app converts the mouse position to canvas pixels and either starts a `Stroke` or extends it with `line_to`.
3. The engine updates the pixel grid in memory (on the CPU).
4. If anything changed, the whole canvas is re-uploaded to the GPU as a texture and drawn.
   - This is simple but not the fastest approach. Later we'll upload only the changed region, or paint directly on the GPU.

**Rust concepts used (good to study next)**
- **Crates and workspaces**: splitting code into a library and an app (Rust book ch. 7 and 14)
- **Modules** with `mod` / `pub use` to control what's public (ch. 7)
- **Structs and `impl` blocks**: `Canvas`, `Brush`, `Stroke` (ch. 5)
- **Traits**: `Default` for `Brush`, and `eframe::App` for the app (ch. 10)
- **`Option<T>`**: `stroke: Option<Stroke>` means "maybe a stroke in progress" (ch. 6)
- **`match` on tuples**: `match (pointer_down, pos) { (true, Some(pos)) => … }` (ch. 6)
- **Borrowing**: `&self` vs `&mut self`, and `&mut self.canvas` passed into `Stroke` (ch. 4)
- **Slices**: `&[u8]` and `chunks_exact_mut(4)` to walk pixels 4 bytes at a time
- **Unit tests** with `#[cfg(test)]` and `#[test]` (ch. 11)

**First test (2026-10-12):** ✅ Painting works. Hard, soft, low-opacity, and wide-spacing (dotted) strokes all behave as expected.
- ~~Issue: the canvas (1200×800) doesn't fit beside the tool panel at the default window size, so the right edge is cut off.~~ **Fixed:** the canvas now scales to fit the window (keeping its shape, with a 16px margin) and resizes with it. Mouse positions are divided by the scale to get canvas pixels, and the texture uses LINEAR (smooth) filtering when scaled. Zoom and pan are still to come.
- Issue: no custom Dock icon yet. The app shows up as a generic "oxide-app" in Cmd+Tab and is easy to lose.
- Running with `!` inside Claude Code ends the app when the command ends. Run it from Terminal instead.

**Ideas noticed for later**
- Add zoom and pan (v1 feature). Fit-to-window is the default view for now.
- Rust note: clippy (`cargo clippy`, Rust's linter) suggested `as_chunks_mut::<4>()` over `chunks_exact_mut(4)`. It gives fixed-size `[u8; 4]` arrays, so a pixel can be assigned with `*pixel = rgba`. Run clippy often; it teaches idiomatic Rust.
- No undo yet (milestone 7).

**Next:** try it out and tweak the feel, then milestone 2 (XP-Pen pressure + smoothing).

---

## 2026-10-12: Interface, first pass ✅
Decided to build the **interface before the engine** (see [[Oxide UI Layout]]).

**Built**
- **Menu bar:**
  - File: New canvas ⌘N, Quit ⌘Q (Open/Save greyed out)
  - Edit: Undo/Redo greyed out ("milestone 7")
  - View: Fit ⌘0, Actual size ⌘1, Zoom in ⌘=, Zoom out ⌘−
  - Window: show/hide left and right panels
  - Help: shortcut cheat sheet
- **Left column** (collapsible sections):
  - **Tools**: Brush (B), Eraser (E), Picker (I). Knife, Blend, Smudge, Fill, and Select are shown greyed out as a visible roadmap.
  - **Properties**: color chip, Size (logarithmic slider), Hardness, Opacity, Spacing. Greyed-out **Loading** and **Oiliness** wait for wet paint (milestone 4).
  - **Brush presets**: Round Hard, Round Soft, Ink Fine, Ink Bold, Pencil, Marker, Airbrush, Dotted. Each button shows a **preview stroke painted by the real engine** at startup.
- **Center workspace:**
  - Warm off-white paper (1600×1100) with a drop shadow on a dark gray background
  - Round **brush outline cursor** that shows the size before painting
  - **Zoom:** pinch or ⌘+scroll, centered on the cursor. **Pan:** two-finger scroll, Space+drag, or middle-drag.
  - Strokes can start off the paper edge
- **Right column:**
  - **Navigator**: thumbnail with a blue box showing the visible area. Click or drag it to move the view. Zoom % slider, plus Fit, 100%, −, and + buttons.
  - **Color**: custom **hue ring + saturation/value square** wheel, RGB sliders, **18 classic pigment swatches** (Titanium White, Yellow Ochre, Burnt Sienna, Ultramarine, Phthalo Green, …; hover for names), and a **Recent** row (last 10 colors painted).
  - **Layers**: placeholder ("milestone 7")
- **Theme:** dark grays with a blue accent
- **Shortcuts:** `[` and `]` change brush size. Letter shortcuts are ignored while typing in a field.
- The **eraser** paints with the paper color for now; real erasing comes with layers.

**Code layout (oxide-app)**
```
src/main.rs            starts the window
src/app.rs             app state, View (zoom/pan), menu bar, shortcuts, theme
src/app/canvas_view.rs workspace: painting, picking, zoom/pan, cursor
src/app/panels.rs      left + right panels, preset thumbnails
src/color_wheel.rs     the hue ring + SV square widget (reusable)
src/tools.rs           Tool enum, brush presets, pigment swatches
```

**Rust concepts used**
- **Child modules see private fields.** `app/panels.rs` and `app/canvas_view.rs` add `impl OxideApp` blocks and can use its private fields because they're submodules of `app`.
- **`enum` + `match`**: `Tool` (ch. 6). `const` arrays for presets and swatches.
- **Closures**: `let point = |t| {...}` in thumbnails; `ui.horizontal(|ui| ...)` everywhere in egui
- **Iterators**: `.iter().zip().enumerate()`, `.map().collect()` for thumbnails, `[..].map()` for RGB (ch. 13)
- **`if let` chains** (`if cond && let Some(x) = ...`), a new Rust 2024 feature that clippy suggested
- **Destructuring**: `fn to_color32([r, g, b]: [f32; 3])`, `Color { a: 1.0, ..color }` (struct update syntax)
- egui keeps small bits of widget state in **temp memory** (`ui.data_mut(|d| d.insert_temp(..))`). The color wheel uses it to remember whether you grabbed the ring or the square.

**Notes**
- The color wheel keeps **HSV separately** from the brush's RGB, so the hue doesn't snap to red when you drag saturation to 0.
- I can't screenshot the app from Claude Code (no Screen Recording permission), so Kevin does the visual checks.

---

## 2026-10-12: Brush creator, saved presets, real layers ✅

**Engine (oxide-engine)**
- **Float pixels.** Layers now store **32-bit float, premultiplied** RGBA instead of 8-bit.
  - Very light strokes (Airbrush at 6%) now build up smoothly. 8-bit rounding used to stall them.
  - Premultiplied alpha makes blending one simple formula: `src + dst × (1 − src_alpha)`.
  - Memory: about 28 MB per 1600×1100 layer. Fine for now.
- **Fixed a hidden bug.** The old 8-bit blend darkened soft edges when painting on a *transparent* layer (it mixed toward black). A test now guards this.
- **Flat/angled tips.** `Brush` has **roundness** (1 = round, lower = flat ellipse) and **angle**, giving calligraphy nibs and flat brushes.
- **`DabMode::Paint` / `DabMode::Erase`.** The eraser really removes paint now (makes the layer transparent) instead of painting paper color.
- **New `Document` + `Layer`.** A paper color plus a stack of layers, with:
  - add, delete (always keeps one), move up/down, visibility, opacity
  - `composite_pixel` (used by the picker) and `composite_rgba8(region)` (used for the screen)
- **Dirty regions (`Region`).** Each layer tracks the rectangle that changed. The app recomposites and re-uploads **only that rectangle** (`texture.set_partial`), not the whole canvas every frame.
- **15 engine tests:** round trips, soft edge on transparent layers, light strokes build up, erase, dirty regions, layer order and visibility, can't delete the last layer, flat tip shape and rotation.

**App (oxide-app)**
- **Layers panel** (right): top-to-bottom list, 👁 show/hide, click to select, + new, 🗑 delete, ⏶/⏷ reorder. Active layer **name** and **opacity**, plus a **paper color** picker at the bottom.
  - Painting on a hidden layer is blocked (🚫 cursor and a warning).
- **Layer menu:** New, Delete, Move up, Move down.
- **Brush Creator window** (Window menu or the "Brush creator…" button):
  - Live preview stroke rendered by the engine
  - Tabs: **Stroke** (size, spacing), **Shape & Grain** (hardness, roundness, angle), **Paint** (opacity)
  - Greyed-out future settings with hover notes: smoothing, pressure, grain, bristles, loading, oiliness, smudge
  - **Save as preset**: type a name and click Save
- **Saved presets** go to `~/Library/Application Support/Oxide/brushes/<name>.toml`. They load at startup and appear in the presets grid. **Right-click** one of your presets to delete it. Built-ins can't be deleted.
- **New built-in presets:** **Ink Nib** (flat, 45°, calligraphy) and **Flat**. 10 built-ins total.
- **3 app tests:** safe file names, TOML round trip, and older preset files missing roundness/angle still load.

**Example preset file**
```toml
name = "Ink Nib"
radius = 7.0
hardness = 0.95
opacity = 1.0
spacing = 0.04
roundness = 0.2
angle = 45.0
```

**Code layout additions**
```
oxide-engine/src/document.rs   Document + Layer stack, compositing
oxide-engine/src/region.rs     dirty rectangles
oxide-app/src/presets.rs       built-in + saved presets, preview rendering
oxide-app/src/app/layers.rs    Layers panel
oxide-app/src/app/brush_creator.rs  Brush Creator window
```

**Rust concepts used**
- **serde**: `#[derive(Serialize, Deserialize)]` turns a struct into TOML and back. `#[serde(default = "one")]` fills in fields missing from older files.
- **Error handling**:
  - `Result<T, E>` and the `?` operator in `save()` (Rust book ch. 9)
  - `.map_err(|e| e.to_string())` to convert error types
  - `let Some(dir) = ... else { return Ok(()) };` (let-else)
- **Iterator chains**: `read_dir → filter_map → filter → collect` to find `.toml` files
- **Collect actions, then apply them.** The Layers panel records clicks into `Option`s while drawing the list and changes the list *afterwards*. Rust's borrow checker won't let you modify a `Vec` while iterating over it, and this is the standard way around that.
- **Disjoint field borrows**: `let creator = &mut self.brush_creator;` and `&mut self.brush` at the same time is OK because they're different fields
- **`std::mem::take`**: read a flag and reset it in one step
- **`#[derive(Default)]` on enums** with `#[default]` marking the default variant

---

## 2026-10-12: Undo/redo + saving ✅
(XP-Pen pressure postponed: the tablet isn't with me.)

**Undo / redo** (⌘Z / ⇧⌘Z; the Edit menu shows what will be undone, e.g. "Undo Paint")
- Covers: strokes, erasing, new, delete, and move layer, show/hide, layer opacity, rename, paper color, imported images
- **One stroke = one undo step.** At pen-down the engine snapshots the active layer. At pen-up it stores only the **rectangle the stroke touched** (before + after pixels), so a small stroke costs a small amount of memory.
- **Slider drags merge into one step** (opacity, paper color). The step closes when the mouse button is released.
- **Renames are one step**, committed on Enter or click-away rather than per letter
- Limits: 200 steps or 1 GB of history; the oldest steps are dropped first
- **How it works:** undoing an edit *returns its opposite edit*, which goes on the redo stack, and redo does the same in reverse. One function (`Document::flip`) handles both directions. (Engine: `history.rs` + `document.rs`.)

**Files** (File menu)
- **New** ⌘N, **Open…** ⌘O, **Save** ⌘S, **Save As…** ⇧⌘S
- **Save Iteration** ⌥⌘S: `sky.oxide` → `sky_001.oxide` → `sky_002.oxide`, keeping every version.
- **Import Image as Layer…** ⇧⌘I: PNG/JPEG on a new layer, centered (cropped if bigger). Undoable.
- **Export PNG…** ⇧⌘E: the flattened painting
- **Unsaved-changes safety:** a ● in the window title when modified. New, Open, Quit, and the window's close button ask **"Save changes?"** (Save / Don't save / Cancel). Undoing back to the saved state clears the ●.
- **Status bar** (bottom): canvas size, zoom %, active layer, plus the last message ("Saved …", errors in red)
- Native file dialogs via the `rfd` crate

**The `.oxide` file format** (engine `file.rs`) is a zip archive:
```
mimetype         "application/x-oxide" (stored first, like OpenRaster)
document.toml    format_version, size, paper color, active layer, layer list
layers/0.f32     raw float pixels per layer (premultiplied RGBA, little-endian), compressed
```
- Full float precision, so nothing is lost on save and reopen (a test checks pixels survive exactly)
- It's a zip so future versions can add **wetness and impasto height** files per layer
- `format_version` lets newer Oxide files be rejected with "please update" instead of loading wrong

**Bug fixed along the way:** ⌘Q called `send_viewport_cmd` *inside* egui's `input_mut` closure, which holds a lock on the context and could freeze the app. Shortcuts are now **collected first and run afterwards** through one `Command` enum that the menus share too.

**Tests: 29 total** (25 engine + 4 app)
- Undo/redo of strokes, one step at a time
- A new edit clears redo
- Deleted layers come back with their paint
- Add/move/rename/visibility undo
- A slider drag is one step
- Unsaved-change tracking
- Save→load round trip
- Rejecting non-Oxide files
- Iteration file names

**Rust concepts used**
- **`VecDeque`**: a double-ended queue, so the oldest history can be dropped from the front cheaply
- **Moving values into and out of enums.** `Edit::RemoveLayer { layer }` *owns* the deleted layer, and undo moves it back into the document. Nothing is copied.
- **Custom error type.** `FileError` implements `Display`, `Error`, and `From<io::Error>` / `From<ZipError>`, so `?` converts errors automatically.
- **Generic functions**: `save<W: Write + Seek>(writer: W)` works with a file *or* an in-memory buffer (`Cursor<Vec<u8>>`) in tests
- **The borrow checker in action**: `doc.layers.push(doc.blank_layer())` fails because it borrows `doc` mutably twice in one expression. Split it into two lines.
- **Byte conversion**: `f32::to_le_bytes` / `f32::from_le_bytes`, and `as_chunks::<16>()` for 16-byte pixels
- **`Option::get_or_insert_with`** for the rename buffer; `std::mem::replace` to swap a value and keep the old one
- **egui gotcha:** `consume_shortcut` ignores *extra* Shift/Alt, so ⇧⌘S must be checked **before** ⌘S

**Next options:** canvas rotation, dockable panels, or engine work (wet paint, pigment mixing, impasto). XP-Pen when the tablet is back.

---

## 2026-10-12: Milestone 4, wet paint (first version) ✅

**What it does**
- **Loading** (0–1): how much paint the brush holds. At 1 it never runs out. Lower values make the stroke **fade and run dry**, like a real brush.
- **Oiliness** (0–1): how much the brush **picks up and drags** wet paint already on the canvas. Higher means more blending.
- **Dirty brush** (on by default): paint the brush picked up **stays on it for the next stroke**. A color chip shows what's on the brush, and **Clean** wipes it. Choosing a new color also cleans it.
- **Smudge tool (S)**: no paint of its own, just drags what's there. Its **Strength** slider appears in Properties.
- **New wet presets:**
  - **Oil Round**, **Oil Flat**, **Oil Thin**: oily, blending, medium loading
  - **Acrylic**: high loading, low oiliness, so it mostly covers
  - **Acrylic Dry**: runs dry fast, for broken, scumbled strokes
  - **Palette Knife**: very flat tip, very oily, drags paint
- Properties panel has a **Wet paint** section. The Brush Creator **Paint** tab has Loading and Oiliness.
- Old preset files still load: missing fields default to loading 1, oiliness 0.

**How it works (engine `stroke.rs`, per dab)**
1. **Sample** the paint under the dab: an average weighted by the brush shape (`Canvas::sample_under`).
2. **First touch:** a nearly empty brush becomes mostly whatever it lands in. That's how a smudge starts without painting its own color.
3. **Pick up:** mix some of the sampled paint into the brush color. The rate comes from oiliness.
4. **Deposit:** lay down the brush color with strength = paint left + smear (oily brushes keep dragging paint even when empty).
5. **Use up paint:** the amount left drops based on (1 − loading).
- All rates are scaled by **distance travelled** (in brush radii), so changing spacing doesn't change the look.
- All mixing goes through one function, **`mix_paint`** in `paint.rs`. For now it's a plain RGB blend: blue + yellow = gray. **Milestone 5 swaps in pigment mixing there**, and everything that mixes upgrades at once.

**Tests: 35 total** (31 engine + 4 app). New: dry vs. wet detection, low loading fades, smudge drags red without adding its own color, an oily brush picks up color and stays dirty, erasing ignores wet settings, mixing endpoints.

**Known limitations (for later)**
- The smear **averages** the paint under the brush, which looks like blending, not like dragging texture. A "smear" mode that copies pixels along the stroke would keep more texture (Krita's approach).
- Wet brushes sample only the **active layer**. Smudging on an empty layer does nothing.
- Paint never **dries**. Everything is always wet. A "Dry" button comes with impasto/wet layers.

**Rust concepts used**
- **`bool::then_some`**: `(condition).then_some(value)` gives `Some(value)` or `None` in one line
- **`let ... else`** for early return when there's no wet paint
- **Struct update syntax** in presets: `BrushPreset { loading, oiliness, ..preset }`
- **`Option::filter`**: `self.carried_color.filter(|_| self.dirty_brush)`
- **Destructuring a struct in a `let`**: `let Some(Region { x0, y0, x1, y1 }) = ... else { return }`

---

## 2026-10-12: Media vs. brush shapes (design change) ✅
**Kevin's point:** brush presets should be **shapes only**. Oil and acrylic are **media**: they can use the same brush, but the paint moves differently. So oils and acrylics are **one combined tool** with impasto depth, gloss, multicolor brush, and dirty brush options (and no glaze property).

**Now**
- **Tools = media:** **Oils & Acrylics** (B), **Ink** (N), **Pencil** (P), **Marker** (M), **Airbrush** (A), plus Eraser (E), Smudge (S), Picker (I). Pastel is greyed out for later.
- **Brush presets = shapes only** (size, hardness, spacing, roundness, angle): Round, Round Hard, Round Soft, Fine, Flat, Filbert, Chisel, Nib, Knife, Broad Soft, Dotted. **Any tool can use any preset**, and the panel says which tool you're choosing shapes for. Thumbnails are drawn in plain ink, so they show only the shape.
- **Medium settings live in Properties**, per tool:
  - **Oils & Acrylics:** Opacity, **Loading**, **Oiliness** (low = acrylic-like and covers; high = oil-like and blends), **Dirty brush**, plus greyed-out **Impasto depth**, **Gloss** (milestone 6), and **Multicolor brush** (later). No glaze.
  - **Ink / Pencil / Marker / Airbrush:** Opacity (dry media)
  - **Smudge:** Strength
- **Each tool remembers its own brush** (shape + settings). Switch Oils → Ink → Oils and your oil brush comes back.
- **Brush Creator** edits the current tool's **shape** (Stroke + Shape & Grain tabs). The live preview is painted with the current medium, so oils show their fade and blend. The Paint tab is gone; those settings belong to the medium.
- Saved presets store only the shape. Old preset files still load; extra fields like opacity and loading are ignored.

**Code**
- `tools.rs`: `Tool` enum (8 tools), `BrushShape`, `ToolState { shape, opacity, loading, oiliness }`, `ToolState::brush(tool, color)` builds the engine `Brush`. Only `Tool::OilsAcrylics` turns on loading/oiliness (`is_wet_medium`).
- `app.rs`: `color` (shared by all tools) + `tool_states: [ToolState; Tool::COUNT]` indexed by `Tool::index()`
- Engine unchanged: it still takes one flat `Brush`. The shape/medium split is an app-level idea.

**Tests: 37** (31 engine + 6 app). New: tool indexes, and only oils are wet (the same settings on Ink stay dry), smudge adds no paint.

**Rust concepts used**
- **`[T; N].map(f)`**: `Tool::ALL.map(Tool::default_state)` builds one state per tool
- **Enum as array index**: `self as usize` on a field-less enum gives its position
- **`matches!` macro**: `matches!(self, Tool::Ink | Tool::Pencil | ...)`
- **serde ignores unknown fields** by default, which keeps old files loading after a format change

---

## 2026-10-12: Natural, imperfect brushes ✅
**Kevin's request:** a brush that isn't perfectly round or flat, with random-looking edges as the brush lifts off the canvas.

**Three new brush-shape settings** (Brush Creator; saved in presets)
- **Roughness** (Shape & Grain tab): ragged outline plus grainy edge pixels. Each dab's edge wobbles differently, so the stroke edge looks irregular.
- **Bristle streaks** (Shape & Grain tab): a pattern of strong and weak "hairs" across the brush. It's **fixed for the whole stroke**, so it draws streak lines **along** the stroke like real bristles. It follows the stroke direction, smoothed so mouse jitter doesn't scramble it.
- **Lift-off** (Stroke tab): when you release, the **end of the stroke thins, fades, and breaks into streaks**, like a brush lifting off.
  - How: the engine **holds back the last ~1.5 brush widths of dabs** (max 60 px) and paints them on pen-up with shrinking size and opacity and increasing dryness. Side effect: the stroke trails the cursor slightly while painting.
  - Works with the mouse now. With the XP-Pen, pressure will drive it naturally later.
- **Running dry breaks up too.** As oil paint runs out, weak bristles drop out first, giving dry-brush streaks. Dryness is measured relative to the paint the stroke *started* with, so a lightly loaded brush starts clean. A test caught the first version getting this wrong.

**New natural presets:** Worn Round, Rough Round, Bristle Flat, Dry Flat, Worn Filbert, Scruffy, Rough Knife. The **Oils & Acrylics default brush** is now slightly worn (roughness 0.35, streaks 0.45, lift-off 0.6).

**Engine**
- New `tip.rs`:
  - `Brush::textured_coverage(dx, dy, px, py, &DabTexture)` gives the ragged outline (angular noise), edge grain (pixel hash), and bristle streaks (1-D value noise across the stroke), plus dry dropout
  - `DabTexture { dir, stroke_seed, dab_seed, dryness }`
- **Deterministic randomness.** A small integer hash function, no random-number crate. The stroke seed comes from the start position, so the same stroke always paints the same way. That's needed for tests and future stroke replay or time-lapse.
- `Stroke::finish(canvas, brush)` must be called at pen-up to paint the held-back tail. The app and preset previews call it.
- Plain brushes (roughness 0, streaks 0, lift-off 0) take the old fast path, unchanged.

**Tests: 44** (38 engine + 6 app). New tests:
- A plain brush isn't textured
- A rough edge varies around the tip but the center stays solid
- Streaks vary *across* the stroke but not *along* it
- A dry brush drops bristles
- Same seed gives the same result
- Lift-off holds back the end until pen-up, then it's thinner than the middle
- A natural brush's stroke edge is uneven while a perfect brush's is even

**Possible tuning / later**
- If big natural brushes feel laggy: the textured tip does more math per pixel (atan2 + hashes). Fixes: precompute a tip mask per stroke, or move dabs to the GPU.
- Lift-off length and curve may need tuning once Kevin tries it.
- This is a "fake" bristle look done with stamps. The real **bristle strand engine** ([[Oxide Brush Engine]]) will go further.

**Rust concepts used**
- **Wrapping integer math**: `wrapping_mul` and `wrapping_add` for the hash. Normal `*` panics on overflow in debug builds.
- **`f32::to_bits()`**: turns a float's raw bits into a `u32` (used as a seed)
- **`VecDeque`** as a queue: `push_back` new dabs, `pop_front` the oldest
- **A borrow trick**: `let lifted; let brush = if fade < 1.0 { lifted = ...; &lifted } else { brush };` declares the variable *before* the `if` so the reference lives long enough

---

## 2026-10-12: Drying paint (Wet Media) ✅
**Kevin asked:** is there a Dry button that dries the paint and locks it in? There wasn't (all paint stayed wet forever). Now there is.

**What you get** (new **Wet Media** panel on the right, above Layers)
- **Dry layer** ⌘D: locks in the active layer's paint. Wet brushes now **glide over it** and paint on top without picking it up or smearing it.
- **Dry all** ⇧⌘D: every layer
- **Rewet**: makes the layer's paint workable again ("wet the layer")
- **Show wet paint**: tints wet areas blue
- The panel says whether the current layer has wet paint. The same commands are in the **Layer** menu.
- Undoable ("Undo Dry layer"). Undoing a stroke also restores wet and dry exactly.
- **Saved in `.oxide` files**: wet paint is still wet when you reopen.
- **Which media are wet:** Oils & Acrylics paint **wet**. Ink, Pencil, Marker, and Airbrush paint **dry**, and painting dry media over wet paint dries the paint underneath first. **Smudge** works on wet *and* dry paint, and leaves wetness as it was.

**Design: two buffers per layer (a wet buffer and a dry one)**
- My first attempt kept a per-pixel "wetness" number on one combined pixel buffer. **Two tests failed and showed the flaw:** wet paint was already mixed into the dry paint under it, so a wet brush still picked up the *dry* color beneath.
- **Fix:** each layer now has a **dry buffer** (locked-in paint) and a **wet buffer** on top. What you see is wet over dry.
  - Wet brushes deposit into, and pick up from, **only the wet buffer**
  - **Dry** merges wet into dry and empties the wet buffer. **Rewet** does the reverse.
  - Erase removes from both
- Undo for Dry/Rewet stores both buffers of the affected layers (big, but within the 1 GB history cap)
- File format: `layers/N.f32` = dry paint, plus optional `layers/N.wet.f32` = wet paint (only written if the layer has any)

**Tests: 50** (44 engine + 6 app). New tests:
- Wet paint sits on top and only it is picked up; Smudge sees both
- Dry media dries the wet paint it covers
- An oily brush glides over dry paint (picks up nothing)
- Dry/undo/redo/rewet
- Undoing a stroke restores wetness
- Drying already-dry paint isn't an undo step
- Wet paint survives save→load

**Rust concepts used**
- **Generic helper functions**: `read_rows<T: Copy>(buffer: &[T], ...)` works for any pixel type
- **`type` aliases**: `type Buffers = (Vec<[f32; 4]>, Vec<[f32; 4]>);` (clippy suggested it for readability)
- **`std::mem::swap`**: exchange two big buffers instantly, without copying, used for drying and its undo
- **Nested destructuring in loops**: `for (i, (dry, wet)) in &mut layers`
- **Tests catching a design flaw, not just a bug.** The failing test said "dry paint must not be picked up", which made the problem with the one-buffer idea obvious.

**Ideas for later**
- Paint that **dries over time** (an auto-dry timer, or acrylic drying faster than oil)
- **Fast dry** and **Wet the layer** variants, and per-medium drying speeds

---

## 2026-10-13: Fix: new colors looked dirty over wet paint
**Kevin's report:** picking a new color, the paint still looked dirty, even with **Dirty brush** unchecked. After **Dry**, strokes were clean.

**Cause** (not the Dirty brush setting; that worked): mixing with *wet paint on the canvas*.
1. **Touchdown mixing was too strong.** When an oil brush landed on wet paint, it instantly took **(1 − loading)** of the color underneath, about 25% at the default loading of 0.75. That rule was meant for Smudge (an empty brush) but hit every oil brush.
2. **The brush never reloaded.** Once the tip picked up color, it kept it for the whole stroke.
- After Dry there was no wet paint to pick up, so strokes looked clean, which explains what Kevin saw.

**Fix (engine `stroke.rs`)**
- **Gentle touchdown.** An empty brush (smudge) still becomes what it lands in. A loaded brush only mixes **(1 − paint left) × oiliness**.
- **Reloading from the reservoir.** Each dab, the tip is pulled back toward the clean **loaded** color, by **paint left × (1 − 0.7 × oiliness)**:
  - full brush → stays mostly its own color, blending at the edges
  - running dry → reloads less and gets dirtier (realistic)
  - **oily** paint → holds picked-up color longer (smeary oil); **lean** paint (low oiliness) → stays clean (acrylic-like)
- **Dirty brush is now a *starting tip color*** (`Stroke::begin_with_tip`), not a replacement for the brush color. The next stroke starts with the leftover color and **cleans up as you paint**. Before, the leftover color became the brush's loaded color, so it never cleaned.
- **Unchecking Dirty brush** now also clears the leftover color (and its chip).
- Oiliness tooltip updated: low = covers wet paint and stays clean; high = picks up and blends; dried paint is never picked up.

**Tests: 53** (47 engine + 6 app). New tests:
- A loaded brush stays mostly its own color over wet paint
- A brush cleans up after leaving wet paint
- A dirty tip starts dirty, then cleans
- A test tuned along the way showed the first fix made **very oily** brushes too clean, which is why reloading now slows with oiliness

**Tuning knobs if it still feels off:** touchdown factor, refresh rate `0.6`, oiliness damping `0.7` (all in `Stroke::paint`).

---

## (Done) Planned for 2026-10-14: paper & canvas surfaces
Plan is in [[Oxide Paper & Canvas Surfaces]]. Paper should be a **3D surface with depth and friction** (physics-based, from real materials), not a flat overlay, so paint catches on peaks, fills valleys, and settles.
Start with: procedural height maps for a few paper types + lit display → then paint/surface interaction → then the paper selector UI.
Also requested: **more export formats** (PNG with transparency, JPEG quality and background, BMP, TIFF, WebP, layered PSD). Plan in [[Oxide Export Formats]].
Still queued after that: pigment mixing (milestone 5), bristle engine, impasto (milestone 6), XP-Pen pressure (when the tablet is back).

---

## 2026-10-13: Paper & canvas surfaces (first version) ✅
Plan: [[Oxide Paper & Canvas Surfaces]]. Paper is now a **3D surface with depth**, not a flat overlay (friction comes later).

**Choices made** (Kevin's open questions, with the usual defaults)
- The texture **shows on blank paper**, not only through paint
- Light from the **top-left** by default, **adjustable**
- **Six surfaces:** Smooth (hot press), Cold press, Rough, Canvas, Linen, Gesso panel
- **New paintings start on Canvas** (depth 0.4), since Oxide is oils-first. Older files open as smooth paper.

**What you get**
- **Paper panel** (right, under Layers): surface type, **Depth** (0 = smooth), **Scale** (bump/weave size), **Light** direction, and paper **Color** (moved here). The Layers list shows "Paper: Canvas" at the bottom.
- **Paint feels the surface.** Each brush has a **Grain** setting (Brush Creator → Shape & Grain; it was a disabled placeholder before):
  - **high grain** = catches the tooth and skips the valleys (pencil, dry brush)
  - **0** = ignores the paper
  - Tool defaults: Pencil 0.9, Oils 0.6, Marker 0.3, Ink 0.2, Airbrush 0.1, Eraser and Smudge 0
- **Reach:** how deep into the valleys paint gets.
  - **Oils:** a loaded brush fills the valleys. As it runs dry, or lifts off, it only catches the peaks, giving **dry-brush scumbling** over the weave for free.
  - **Dry media:** a firmer (more opaque) touch reaches deeper
- Changing the paper is **undoable** ("Undo Paper texture"; slider drags merge into one step) and **saved** in `.oxide` files
- **Presets and grain:** built-in shapes **don't change** a tool's grain (Pencil stays grainy when you pick "Flat"). Presets you save **do** store grain.

**How it works (engine `paper.rs`)**
- Each surface is a **512×512 seamless height tile** (0 = valley, 1 = peak) repeated across the canvas:
  - **Paper:** layered *value noise* (fBm) at different sizes. Rough = bigger, deeper, rounded bumps.
  - **Canvas/Linen:** a computed **over-under weave** (threads as sine bumps, alternating which is on top), with lumpy threads for linen and fiber fuzz. Thread spacing snaps so the weave tiles perfectly.
  - **Panel:** stretched noise for faint horizontal gesso brush marks
  - Noise lattices wrap at the tile edge, so there are **no seams** (tested)
- **Depth** squashes the valleys toward the top (depth 0 = perfectly flat, and generation is skipped)
- **Lighting:** the slope from neighboring heights gives a brightness factor (0.6–1.25) for faces tilted toward or away from the light. It's precomputed per tile and applied when compositing, so **paper and thin paint both show the relief**. Exports include it.
- **Paint acceptance:** `surface_acceptance(height, grain, reach)`. Paint lands where the surface is higher than `(1 − reach) × grain`, with a soft edge.
- Every layer shares the document's paper (`Arc<Paper>`, a reference-counted shared pointer). The canvas consults it only when the brush has grain > 0.

**Tests: 59** (53 engine + 6 app). New tests:
- Every surface kind generates valid, visible texture
- Depth 0 is perfectly flat
- The texture tiles seamlessly
- A dry touch catches peaks while a loaded brush fills valleys
- A paper change is undoable and lights the paper
- A grainy brush on rough paper covers only part of its area
- Surface settings survive save→load

**Not yet / next steps on paper**
- **Friction** (rough surfaces slowing smears and pickup)
- **Wet paint settling** into valleys over time
- **Instant paper preview** thumbnails in the selector
- **Imported (scanned) paper**
- Thick paint **covering** the texture (impasto, milestone 6)
- Moving lighting to the **GPU** if slider drags feel slow. Each change regenerates the 512² tile on the CPU.

**Rust concepts used**
- **`Arc<T>`** (atomically reference-counted pointer): one `Paper` shared by many layers without copying. `.clone()` just bumps a counter.
- **`#[serde(default = "PaperSettings::flat")]`**: a function as the default for a missing field, so older files load as smooth paper
- **`Option<f32>` with `skip_serializing_if`** for a preset's optional grain
- **Procedural noise**: hashing lattice points, smooth interpolation, fBm octaves, wrapping indices with `%` to tile

## (Superseded) Next session
Kevin's verdict on the paper first (does the canvas weave look right? which surface needs tuning?). Then: **export formats** ([[Oxide Export Formats]]) or **pigment mixing** (milestone 5). Later: bristle engine, impasto, XP-Pen pressure.

---

## 2026-10-13: New Artwork dialog (pick paper and size at the start) ✅
**Kevin's request:** pick a paper type when starting, in a **New Artwork** dialog.

**What you get:** a dialog **at startup** (unless turned off) and on **File → New** (⌘N)
- **Left:** **Open…**, a **Recent** list (click to open; hover shows the full path; missing files greyed out), **Clear List**
- **Canvas Size:**
  - Width/Height with **Keep ratio**, in **pixel / cm / inch**
  - **DPI** (72/96/150/200/300/600 or type your own)
  - **Portrait / Landscape**
  - Changing DPI in cm/inch keeps the *physical* size (more pixels); in pixel mode it keeps the pixels
- **Canvas Size Info:** pixels, cm, inches, plus **≈ MB per layer** (orange warning over 1 GB). Each layer needs 32 bytes per pixel (dry + wet paint in floats).
- **Size presets** in **Print / Screen / ★ Favorites** tabs:
  - Print: A4 Default (200 DPI = 1654×2339), A4 300, A3, A5, Letter, **canvas-board sizes 8×10, 9×12, 11×14, 12×16, 16×20, 18×24**, Quarter and Half Sheet
  - Screen: HD, QHD, 4K, Square, Instagram, iPad Pro, Sketch
  - ☆/★ to favorite; **⊕** saves the current size under a name; **⊖** removes a custom size
  - Presets keep the current orientation
- **Canvas:** a live **lit preview** of the surface, with surface type, Depth, Scale, Paper color
  - The preview **follows Portrait / Landscape** (110×150 or 150×110, re-rendered at that size so the texture isn't stretched; added 2026-11-04). It sits in a fixed 150×150 slot so flipping doesn't move the controls below it.
- **Color profile:** greyed out ("sRGB, color management coming later")
- **Don't show on startup**, Cancel, OK
- New paintings **remember their DPI** (saved in `.oxide`, needed for print-size exports later)

**Remembered between runs** in `~/Library/Application Support/Oxide/settings.toml`: recent files (from Open and Save, max 10), favorites, custom sizes, last New Artwork choices, show-on-startup. The canvas behind the dialog at startup uses your last choices.

**Bug found while testing: crash on launch.** `Texture "canvas" has size 1654x2339, but the maximum texture side is 2048`.
- egui/wgpu limits one GPU texture to 2048 px per side by default, and the new A4 default is bigger
- **Fix: tiled display.** New `tiles.rs` (`TiledTexture`) splits the flattened painting into **1024×1024 tiles**. Only the tiles overlapping a change are re-uploaded, and tiles off screen aren't drawn. The navigator draws the same tiles. Big canvases (A3 at 300 DPI, 16×20 in) now work.
- Lesson: test at the real default size. The old default (1600×1100) happened to fit under the limit.

**Code**
- `settings.rs`: `AppSettings` (load/save TOML), `Unit` (px/cm/inch conversions), `SizePreset`, the Print and Screen preset lists
- `app/new_artwork.rs`: the dialog
- `app/files.rs`: `PendingAction` now carries data: `New(NewSpec)`, `Open`, `OpenPath(PathBuf)`, `Quit`. It's `Clone` instead of `Copy`, because a path can't be copied bit-for-bit.
- `tiles.rs`: tiled canvas textures
- Engine: `Document` has `dpi` (default 200), saved in files (older files get the default)

**Tests: 65** (53 engine + 12 app). New tests:
- A4 at 200 DPI = 1654×2339
- Units round-trip
- Recent files are unique, newest first, and capped
- Settings round-trip and missing fields get defaults
- Tiles cover the canvas exactly
- Tile intersection
- DPI survives save→load

**Rust concepts used**
- **Enums carrying data**: `PendingAction::OpenPath(PathBuf)`. **`Copy` vs `Clone`**: a type holding a `PathBuf` (heap memory) can't be `Copy`, so it's cloned explicitly.
- **`#[serde(default)]` on a whole struct** + a custom `Default`: any missing setting falls back to its default
- **Tuple destructuring assignment**: `(self.width_px, self.height_px) = if landscape { ... } else { ... };`
- **`usize::div_ceil`**: how many tiles are needed (rounding up). A literal like `2480` needs a type (`usize`) before you can call methods on it, which was a compile error in the test.
- **clippy naming rule**: methods named `from_*` shouldn't take `self` (renamed `from_px` → `px_to`)

**Not yet:** a guard against absurdly large canvases. The max is 16384 px per side, but 16384² would need ~8 GB per layer, so the warning is the only protection for now.

### Fix 2026-10-13: dialog and panel layout bugs (from Kevin's screenshot)
- **New Artwork dialog showed as an empty dark area with vertical lines.** In egui, a **vertical separator inside a row takes all the height it's offered**, and a dialog (Modal) offers unlimited height. So the dialog grew far taller than the screen and only its empty middle was visible. Fix: the dialog body now has a **fixed size** (980×560), and separators *inside* nested rows became plain spacing.
- **Left panel cut off** ("Marke…", the second preset column): the 2-column preset grid was wider than the panel. Fix: presets are now **small tiles (thumbnail + name) in a wrapping grid** that fits any panel width. Full names show on hover.
- **Right panel spilling past the window edge:** `ScrollArea` **auto-shrinks to its content** by default, so the panels laid out wider than themselves. Fix: `.auto_shrink([false, false])` so content is laid out to the panel's width.
- Lesson: Claude can't see the app, so **Kevin's screenshots are the visual test.** Layout bugs don't show up in unit tests.

---

## 2026-10-13: Select Canvas dialog ✅
**Kevin's request:** clicking the canvas should open options in a **Select Canvas** dialog.

**What you get**
- Opens by **clicking the canvas preview** (or **Select…**) in New Artwork, or **Select Canvas…** in the Paper panel (which changes the open painting; undoable)
- **Canvas Texture** grid with lit grayscale thumbnails:
  - Hot Pressed, Cold Pressed, Rough, **Handmade**, **Washi**, Canvas, Fine Canvas, Linen, Gesso Panel, White Simple
  - Each is our own procedural surface. The names are generic.
  - Plus **Texture Scale** (50–300%) and **Depth** sliders
- **Canvas Color:**
  - The current color (click it to pick any color)
  - 22 paper tones: default, black, grays, whites, creams, tinted blue and pink, dark brown, navy
  - **+** adds the current color to your palette, **−** removes it. Saved in settings.
- **Greyed out for later:** Import paper… (scans), Use Deckled Edges (torn paper border)
- Cancel / OK

**Engine:** two new surface kinds.
- **Handmade:** big soft blotches + lumps + grit
- **Washi:** long fibers. Noise is stretched along 4 directions (horizontal, vertical, both diagonals) and the strongest fiber wins. Diagonals use `x+y` / `x−y`, integer combinations, so the tile still repeats seamlessly.

**Code:** `app/select_canvas.rs` (dialog, paper presets, color palette, thumbnails), `NewArtwork::set_canvas`, `AppSettings.custom_paper_colors`

**Note:** Kevin made the first git commit himself ("basic interface").

---

## 2026-10-13: Brush rotation modes ✅ (mouse modes) / ⏸ (pen modes)
**The model (Kevin's notes):**
- **None:** the tip stays fixed
- **Follow Trajectory:** the tip turns with the stroke direction and path
- **Pen Tilt:** the tip turns with the stylus tilt
- **Pen Rotation:** the tip twists with barrel rotation (e.g. Wacom Art Pen); falls back to tilt if the pen can't report rotation
- **Grain rotation:** the brush grain/texture can rotate with the tip
- **Preference:** always use pen tilt/rotation instead of follow trajectory
- **Cursor feedback:** with trajectory, tilt, or rotation, the pointer shows a circle with a direction line

**Built now**
- **`Rotation` setting** per brush shape: **None** / **Follow stroke** work; **Pen tilt** / **Pen rotation** are listed but greyed out ("needs pen support, milestone 2"). It's in Brush Creator → Stroke tab and saved in presets (older files default to None).
- **Follow stroke:**
  - The tip's angle = brush angle + stroke direction + 90°
  - So **Angle 0 = broad side across the stroke** (a wide mark), 90 = edge-on (thin)
  - A flat brush now stays broad through curves and in any direction (tested: same width horizontally and vertically)
- **Built-in flat shapes follow the stroke:** Flat, Filbert, Knife, Bristle Flat, Dry Flat, Worn Filbert, Scruffy, Rough Knife. **Nib and Chisel stay fixed**, as calligraphy pens do.
- **Cursor feedback:**
  - The brush cursor now draws the **tip's real shape** (an ellipse for flat tips) at its current angle
  - It adds a **direction line** when rotation is on
  - Direction comes from pointer movement, smoothed
- **Grain rotation:** the natural-tip texture (ragged edge, bristle streaks) is computed in the tip's own frame, so it **already rotates with the tip**

**Waiting for pen support (milestone 2):** Pen tilt, Pen rotation (with tilt fallback), and the "always use pen tilt/rotation instead of follow stroke" preference.

**Tests: 66** (54 engine + 12 app). New: a flat brush following the stroke stays broad in any direction, while a fixed one is thin one way.

**Rust concepts used:** `#[derive(Default)]` + `#[default]` on an enum variant, which serde uses for missing fields; matching on a tuple `(self.rotation, dir)`; `Vec2::normalized()`.

---

## 2026-10-13: XP-Pen connected, laggy UI fixed
**Kevin's report:** with the XP-Pen set up, the app felt laggy and buttons needed a couple of presses to respond.

**Cause:** the **Wet Media** panel asked "does this layer have wet paint?" by **scanning every pixel of every layer, every frame**. On the new A4 default that's ~4 million pixels per layer per check, several times a frame. Slow frames mean quick clicks and pen taps get missed.

**Fix**
- `Canvas` keeps a **running count of wet pixels** (`wet_count`), updated per pixel while painting, drying, and erasing. Replacing whole buffers (undo, dry, rewet, load) recounts once. `has_wet_paint()` is now instant. A new test checks the count stays exact through painting, drying, erasing, clear, and undo.
- **Frame-time readout** in the status bar ("N ms/frame"; orange over 30 ms, with a hint), to catch future slowdowns
- **Release build** for real use: `cargo run --release -p oxide-app`. It's much faster than the debug build (full optimization); the first compile takes ~40 s.

**Lesson:** anything the UI asks *every frame* must be cheap. Never scan the whole canvas in UI code; keep a running answer instead.

### Follow-up: buttons and sliders still sluggish with the pen
Painting was fine after the first fix, but taps on buttons/sliders felt sluggish. Two causes:
1. **Pen taps read as tiny drags.** egui only counts a press as a *click* if the pointer moves **< 6 points** before release, and a pen tip wobbles more than that. So taps were treated as drags and buttons ignored them. **Fix:** `max_click_dist = 16` (in `OxideApp::new`).
2. **Whole-canvas controls were heavy.** Layer opacity, show/hide, dry, and the paper sliders recomposite the **entire canvas** every frame while dragging. Measured at A4 with a new benchmark (`cargo run --release -p oxide-engine --example bench_composite`):
   - Full composite: **19 ms → 3.7 ms**
   - Paper regeneration: **8 ms → 2.2 ms**
   - **How:** the **rayon** crate splits rows across all CPU cores (`par_chunks_mut`). Small regions (single brush dabs) stay single-threaded, where the overhead isn't worth it.

**Rust concepts used:** **rayon** data parallelism. Swapping `.chunks_mut()` for `.par_chunks_mut()` runs the same closure on many cores. Rust's borrow checker guarantees each thread writes a separate chunk, so there are no data races (Rust's "fearless concurrency"). The `Document` must be `Sync` (safe to share between threads), and it is automatically because it only holds plain data and `Arc`s.

**Next: pen pressure (milestone 2)**, now that the tablet is here.

---

## 2026-10-13: Milestone 2, pen pressure (XP-Pen) ✅ first version
**Kevin's report:** he had to press really hard to get anything, and wanted results from light pressure.

**Why:** Oxide didn't read pressure at all yet. The pen acted as a mouse, and a mouse "click" only happens once the **XP-Pen driver's click threshold** is passed, so light touches never reached Oxide.

**What changed**
- **Reading the pen (`pen.rs`):** winit (under egui) drops pen data, so Oxide installs an **AppKit `NSEvent` local monitor**. It sees every mouse, tablet-point, and proximity event and records **pressure, tilt, barrel rotation, and proximity** in a shared `PenState` (`Arc<Mutex<…>>`), then passes each event on unchanged. It also requests a repaint, since tablet-only events don't wake egui.
- **Light touches paint:** the canvas treats the pen as "down" as soon as it reports **pressure > 0**, even before the driver turns it into a click. Safety: a reading older than 0.2 s doesn't count, so a missed "pen up" can't leave a stroke stuck on.
- **Pressure curve** (Window → **Pen settings**):
  - A Soft ↔ Firm slider, stored as an exponent (`pressure^curve`, default 0.6 = soft, so light touches count for more)
  - **Live meters** for raw pen pressure and pressure after the curve, plus tilt and rotation readouts
  - A hint to also lower the driver's click/activation pressure
  - The status bar shows "Pen N%" while the pen is near
- **Pressure response per brush:** **Size from pressure** and **Opacity from pressure** (Brush Creator → Stroke tab), with per-medium defaults:
  - Ink 0.85 / 0
  - Oils 0.6 / 0.3
  - Pencil 0.3 / 0.8
  - Marker 0.2 / 0.4
  - Airbrush 0 / 1
  - Eraser 0.6 / 0.3
  - Smudge 0.4 / 0.6
  - Built-in presets keep the tool's response; saved presets store their own.
  - The lightest touch still leaves ~10% size, so it never vanishes.
- **Pen tilt and Pen rotation** rotation modes are **unlocked**. Pen rotation **falls back to tilt** when the pen reports no barrel rotation.
- **Engine:** `StrokePoint { x, y, pressure, tilt, rotation }`, `Stroke::begin_at` / `line_to_point`. Pressure is **blended smoothly** between input points. Every dab stores its own pressure and pen angle (so lift-off dabs keep theirs). Mouse input = pressure 1, unchanged.

**Tests: 71** (57 engine + 14 app). New tests:
- Light pressure makes a thinner mark, but still a mark
- Pen tilt turns the tip, and rotation falls back to tilt
- A soft curve boosts light pressure
- Stale or zero pressure isn't "touching"

**Can't be tested here:** Claude has no tablet, so the real XP-Pen behavior is untested:
- does the driver report pressure on mouse events?
- is the tilt direction right?
- does it report barrel rotation?

**Kevin: check Window → Pen settings while touching lightly.**

**Not yet:** a **stroke stabilizer/smoothing** (a disabled slider is there); using **every** pen sample between frames (now one point per frame, with pressure interpolated); mapping pressure to **wet paint reach** (pressing harder pushes paint into the paper's tooth).

**Rust concepts used**
- **Calling macOS (Objective-C) APIs from Rust** with `objc2` / `objc2-app-kit`: `unsafe` blocks with `// SAFETY:` notes, and `block2::RcBlock` to pass a Rust closure as an Objective-C block
- **`#[cfg(target_os = "macos")]`**: code that only exists on macOS, so Oxide still compiles elsewhere
- **`Arc<Mutex<T>>`**: data shared between the AppKit callback and the app; `lock()` to read or write it safely
- **Keeping things alive by owning them**: the `Monitor` struct holds the AppKit token and the closure, so listening stops automatically when it's dropped

### Debugging pen pressure (2026-10-13)
- First test: nothing happened, even pressing hard. Added **safety nets**: if the button is down but the driver reports 0 pressure, use full pressure; non-number values (NaN) from a driver are replaced before reaching the brush.
- Added **diagnostics**: Pen settings shows events seen, events with pen data, last event, raw pressure, and touching. `OXIDE_PEN_DEBUG=1` prints every event.
- **The log showed the real cause:** ~14,000 pen events (tablet points, pen moves/drags/clicks), **all with pressure 0.000**. Oxide was receiving the pen correctly. The **XP-Pen driver wasn't running**, so macOS's generic tablet support supplied no pressure (and needed hard presses to click). See the gotcha in [[Oxide Setup]].
- Lesson: when hardware input misbehaves, **log the raw events first**. It separates "our code is wrong" from "the data isn't there".

---

## 2026-10-13: Export formats ✅
Plan: [[Oxide Export Formats]]. (Tablet unplugged for now, so pen tuning waits.)

**File → Export…** (⇧⌘E) opens a dialog (it replaced "Export PNG…"):
- **Format:** PNG, JPEG, Bitmap (BMP), TIFF, WebP (lossless), **Photoshop PSD (layered)**, each with a one-line description
- **Include paper:** off = **transparent background** wherever there's no paint (PNG, BMP, TIFF, WebP, PSD)
- **JPEG:** quality 1–100, plus a **background** for empty areas (paper, or any color)
- **8-bit / 16-bit** for PNG, TIFF, PSD. Oxide stores float pixels, so 16-bit keeps smooth gradients.
- **DPI is embedded** (PNG pHYs, JPEG density, TIFF resolution, PSD ResolutionInfo), so print size is right
- Shows the size in px, DPI, and inches
- Remembers the last format and options (settings.toml)

**Layered PSD, written by Oxide itself** (`oxide-engine/src/psd.rs`, no library):
- Sections: header → color mode → image resources (DPI) → **layer info** (one record per layer: bounds, 4 channels, blend "norm", **opacity**, **hidden flag**, name + **Unicode name** (`luni`)) → channel data → merged image
- Optional bottom **"Paper"** layer (lit paper texture); layers = wet over dry paint, straight alpha
- Raw (uncompressed) channels, so files are big: A4 with 3 layers ≈ 60 MB at 8-bit. RLE compression is a possible later improvement.
- **Verified with an independent reader** (Python `psd-tools`):
  - 8- and 16-bit both open
  - layer names (including an en dash) come through
  - opacity 75% → 191
  - DPI 300 is stored
  - transparent areas stay transparent
  - the composite matches
- **Kevin: try opening a PSD in Photoshop or Photopea.**

**Engine:** `composite_rgba_f32(region, include_paper)` gives straight-alpha floats, transparent without paper (parallel with rayon); `layer_rgba_f32`; `paper_rgba_f32`; `write_psd(writer, PsdOptions)`.

**Formats:** the `image` crate (JPEG, BMP, WebP) plus the `png` and `tiff` crates directly, for 16-bit, DPI, and TIFF Deflate compression. Code: `oxide-app/src/export.rs` + `app/export_dialog.rs`.

**Tests: 76** (60 engine + 16 app). New tests:
- Transparent export without paper
- PSD structure (every section length adds up, DPI, layer count, merged size; 8- and 16-bit)
- Name padding and Unicode
- **Every raster format round-trips** (written, then read back by the `image` crate at the right size, red dot intact, transparent corner without paper)
- JPEG background color

**Not yet:** lossy WebP (needs a C library), ICC color profiles, PSD import, PSD masks (Oxide has no masks yet), height map EXR (needs impasto).

**Rust concepts used:** writing a binary file format by hand (`to_be_bytes` for big-endian numbers, building sections in a `Vec<u8>` first to know their length); `encode_utf16()` for the Unicode name; `flat_map` to turn pixels into bytes; `#[serde(default)]` on `ExportOptions` so new options don't break old settings files.

---

## 2026-10-13: Feature backlog
Kevin asked for a backlog of interface features worth implementing: oils & acrylics properties, brush creator, visual settings, layers, mixing palette, color, tablet preferences, menus, navigator, tool organization, smudge. The result is a backlog with status ✅/🟡/⬜/❌ and priorities P1–P3.

**Biggest discoveries**
- Oils have **paint modes** (Paint, Paint & Mix, Paint & Blend, Blend, Erase; keys 1–5) driven by pen pressure
- **Length** is a separate volume from Loading
- **Ctrl/Cmd-drag** adjusts size/loading
- **Mix Color (X)**
- **View rotate/flip/greyscale**
- **Lock transparency**
- **Pen smoothing and invert tilt**
- Separate **paper vs. paint texture** visibility

---

## 2026-10-13: Milestone 5, pigment mixing ✅
**Colors now mix like paint, not like light:** blue + yellow = **green**, red + blue = dark violet, white tints, black shades. Everything that mixes uses it: wet oils picking up paint, the dirty brush, smudge (and later the mixing palette).

**How it works** (`oxide-engine/src/spectral.rs`, a port of **spectral.js**, MIT, credited in the file and in `THIRD-PARTY-NOTICES.md`). The **Kubelka-Munk** model:
1. sRGB → linear RGB → a **reflectance spectrum** (38 wavelengths, 380–750 nm) built from 7 base spectra (white, cyan, magenta, yellow, red, green, blue)
2. Reflectance → **K/S** (absorption ÷ scattering): `KS = (1−R)² / 2R`
3. Mix the K/S values weighted by **concentration** (amount × luminance)
4. Back to reflectance: `R = 1 + KS − √(KS² + 2KS)`, then CIE color matching → XYZ → sRGB
- The ~400 table numbers were **extracted by a script** from the spectral.js source, not typed, so there are no transcription errors.

**One deliberate change from spectral.js:** it **squares** the mix factors, which is tuned for one-off 50/50-style mixes. A brush mixes in **many tiny steps** per stroke, and with squared factors a 3% dab of fresh paint counts as only 0.09%, so the brush could never clean itself (a test caught this). Oxide uses **proportional** concentrations instead. At 50/50 the two give identical results.

**Natural Colors switch** (Edit menu): **on** (default) = pigment mixing; **off** = old RGB mixing. Saved in settings. Engine: `Brush.mixing: Mixing::{Pigment, Rgb}`.

**Tests: 82** (66 engine + 16 app). New tests:
- Blue + yellow = green
- Mixing ends are exact (no drift over many dabs)
- The spectral round trip is close
- White tints, black shades
- Natural Colors on vs. off give different results
- **An oily blue brush dragged through wet yellow carries green**
- Two older tests that checked pickup mechanics now run in RGB mode, because with pigment, red + blue is dark violet, not "reddish". That's correct paint behavior.

**Next for color** (from the backlog): **RYB color wheel**, **Mix Color (X)**, primary/secondary colors, then the **Mixing Palette** panel (now worthwhile, since mixing is real).

**Rust concepts used:** `f64` for the math (K/S of near-black is ~10¹⁵, beyond `f32` precision); `[f32; 3].map(...)` to convert all channels at once; a generated `const` table; `#[allow(clippy::excessive_precision)]` for long published constants; `#[cfg(test)] use` for imports only tests need.

---

## 2026-10-13: Mixing Palette panel ✅
A Mixing Palette, built on the real paint engine.

**What you get:** Window → **Mixing palette** or **⌘⇧M** opens a floating panel with a 640×400 palette surface.
- **Tools:**
  - **Paint**: your current color as **wet oil** (mixes with what's there, with pigment mixing)
  - **Blend**: no paint of its own; pushes and mixes palette paint
  - **Eraser**
  - **Pick**: takes the mixed color as your current color and adds it to Recent
- **Brush sizes S / M / L**, **Opacity**, **pen pressure** works
- **☰ menu:** **Undo / Redo** (palette only, its own history), **Clear palette**, **Background color**
- **Saved with the painting:** the palette is a small `Document` stored as `palette.oxide` *inside* the painting's `.oxide` zip. Older files simply have no palette. Palette changes count as unsaved changes (● in the title).
- Paint on the palette **stays wet** (a palette shouldn't dry), so you can keep mixing.

**Design:**
- The palette is just another `Document` (`Document.palette: Option<Box<Document>>`), so **wet paint, pigment mixing, smudging, undo, and tiled display** all come for free. Only the panel UI is new (`app/mixing_palette.rs`).
- The Paint tool uses the Oils & Acrylics brush with palette size, loading 0.9, and oiliness ≥ 0.5, so colors mix readily.

**Tests: 83** (67 engine + 16 app). New: the palette saves and loads inside the painting, with its paint still wet.

**Not yet:** the palette **library** (named palettes, groups, import), shortcuts 1–5 / Alt pick / X mix on the palette, zoom.

**Rust concepts used:** a `Box<Document>` inside `Document` (a recursive type needs the `Box` so its size is known); `**palette = Document::new(...)` to replace what a `&mut Box<Document>` points to; `Option::get_or_insert_with` to create the GPU texture lazily.

### Follow-up: Mixing Palette Library ✅
**Kevin asked:** can we save mixing palettes? Before this, a palette was saved only *inside its painting*. Now palettes can also be saved **on their own** and reused in any painting.
- **☰ → Save to library…**: type a name (Enter or Save). **☰ → Import palette…**: copy a palette `.oxide` file into the library.
- **Library** section under the palette:
  - thumbnails with names; **click to load a copy** (the saved original never changes)
  - **right-click → Rename / Duplicate / Delete**
  - status messages show what happened
- Storage: one small `.oxide` document per palette in `~/Library/Application Support/Oxide/palettes/<name>.oxide`. Names keep spaces (only `/ \ :` are removed); duplicates get "copy", "copy 2", …
- Loading a library palette counts as an unsaved change to the painting
- Code: `palette_library.rs` (storage, thumbnails) + the library section in `app/mixing_palette.rs`
- **Not yet:** groups and drag-to-reorder
- **Tweaks after Kevin tried it:**
  - The save message didn't say *where*, so it now shows the folder (`~/Library/Application Support/Oxide/palettes`)
  - **Import palette…** opened on the Desktop, so it now **starts in the palettes folder**
  - New **Show folder** button opens it in Finder
  - Toolbar button labelled **"☰ Menu"**, plus a **💾 Save this palette to the library…** button right in the Library section
  - Kevin's first saved palette: `test.oxide` ✔
- **Borrow checker again:** asking `mp.save_name_needs_focus()` *while* `mp.save_name` was borrowed mutably for the text field isn't allowed. Fix: ask first, store the answer in a variable, then borrow.
- Tests: 85 (67 engine + 18 app). New: safe-but-readable file names, unused-name numbering.

### Follow-up: add paint swatches by hex value ✅
**Kevin's request:** add a swatch to the mixing palette as a hex value.
- New **Add swatch** row in the Mixing Palette: type **`#3A5F8B`**, `3a5f8b`, or short **`#38B`** → **Enter** or **Add**. A live chip previews the color, and invalid input shows a hint.
- **+ current color** adds the color you're painting with
- The swatch is a round blob of **wet paint** (with a slightly rough edge, like a squeeze from a tube), placed in the **first empty spot** on a grid from the top-left (it never lands on other paint), ready to mix with Paint/Blend or take with Pick
- One undo step; saved with the palette (and in library palettes)
- Code: `parse_hex` and `add_paint_swatch` in `app/mixing_palette.rs`
- Tests: 87 (67 engine + 20 app). New: hex parsing (long, short, spaces, invalid); swatches land in empty spots, side by side, wet, undoable.

---

## 2026-10-13: Fix: ultramarine + burnt umber made dirty purple, not near-black
**Kevin's report:** with his real paint colors, ultramarine blue + burnt umber (a near-black in real paint) only gave a **dirty purple** on the mixing palette.

**Investigation**
- A probe of the pigment math alone: UB + BU mixed directly gives **dark neutrals** (e.g. #37393A, #2B211C), so the model itself was fine.
- A test reproducing Kevin's palette (two wet patches, Blend worked across them) gave (0.25, 0.22, 0.31), purple and barely better than RGB. **Two "leaks"** let screen-style (RGB) mixing back in:
  1. **Deposit:** wet paint landing on *different* wet paint was alpha-blended ("over") in RGB. Pigment mixing only happened *inside the brush*, never *on the surface*.
  2. **Pickup:** the paint under the brush was averaged in RGB. At the blue/brown border the average is already purple before any pigment mixing.

**Fix**
- **Wet-on-wet deposit mixes as pigment** (`deposit_wet` in `canvas.rs`): the new color is a Kubelka-Munk mix of the paint underneath and the brush color, weighted by how much of each is in the pixel.
- **Pickup averages as pigment** (`Canvas::sample_under_pigment`): up to ~25 grid samples under the brush, mixed with `spectral::mix_many`.
- **Speed:**
  - Brush color prepared once per dab (`Pigment`: K/S spectrum + luminance)
  - **Same-color fast path:** inside a stroke most pixels already have the brush color, and mixing a color with itself changes nothing
  - Full-cover and near-empty pixels skip mixing
  - Benchmark (`examples/bench_mix.rs`): pigment strokes ≈ **1.2–1.7 ms per frame** vs 0.8 ms for RGB, fine
- **Result:** the same palette test now gives **(0.23, 0.23, 0.20) = #3B3A32, a dark warm neutral**, where RGB gives purple.

**Tip for real-paint colors:** use **masstone** hex values (the color straight from the tube, which is usually dark). Ultramarine and burnt umber straight from the tube are much darker than their tinted swatches, and darker inputs mix closer to black. Our reconstruction from RGB is smooth, so mixes come out a little lighter than real pigment.

**Tests: 89** (69 engine + 20 app). New: prepared mixing matches the reference; **UB + BU blended on the canvas is dark and neutral, and less purple than RGB**.

**Lesson:** "pigment mixing" has to happen *everywhere colors combine*: in the brush, in the pickup, and on the surface. One RGB step anywhere brings the purple back.

Kevin: "looks great" ✔

---

## 2026-10-13: Palette notes (list the paints used) ✅
**Kevin's request:** notes with the palette, to list the paints used (Ultramarine Blue, Burnt Umber, …).
- **Notes** area in the Mixing Palette (free text, below the palette)
- **Paint name** field next to the hex box: name + hex → **Add** puts the swatch on the palette **and** adds `• Ultramarine Blue (#1C2A6B)` to the notes (no duplicates). Works with **+ current color** too.
- Notes are **saved with the palette**: inside the painting's `.oxide` and in library palettes. **Hovering a library thumbnail shows its notes.**
- **Clear palette** wipes the paint but **keeps the notes**
- Editing notes counts as an unsaved change (●)
- Engine: `Document.notes: String`, stored in `document.toml` (omitted when empty; older files load with none)
- Tests: 90 (69 engine + 21 app). New: notes survive save→load (including quotes and an em dash); named paints are listed once; hex formatting.

---

## 2026-10-13: Paint modes, Length, mouse Pressure, ⌘-drag ✅
From the feature backlog, batch #2.

**Paint modes** for Oils & Acrylics (buttons in Properties; keys **1–5**):
1. **Paint**: pure color; no pickup, no mixing with the canvas (covers)
2. **Paint & Mix** (default): firm pressure paints; **light pressure lays less paint and picks up more** (mixes)
3. **Paint & Blend**: firm paints; **light pressure adds no fresh paint, only blends** (more oily)
4. **Blend**: no paint of its own; **light = soft blending, firm = smudging further**
5. **Erase**
- **V** toggles paint mode ⇄ Blend; **A** toggles ⇄ Erase. **Tap** = switch; **hold** (> 0.35 s) = only while held, then it goes back.
- **Airbrush moved from A to U** to free up A.
- At full pressure (a mouse at Pressure 1), Paint & Mix behaves exactly like before, so existing behavior is kept.

**Length** (new volume): **Loading** = how much paint goes down; **Length** = how long it lasts (1 = never runs out). They were one setting before. Oils default: Loading 0.85, Length 0.75. Paint is used up only as much as actually went down (light strokes last longer).

**Pressure** slider (Properties): the pressure used when painting with a **mouse**, so the pressure-based modes work without the pen. The pen uses its real pressure.

**⌘-drag on the canvas**: left/right = **size** (doubles every 150 px), up/down = **loading**. Shows a label and the brush outline at the drag start; doesn't paint.

**Engine:** `PaintMode` enum + `Brush.paint_mode`, `Brush.length`, `Brush.wet_medium` (oils are always wet, even in Paint mode with oiliness 0). Per dab, pressure decides `fresh` (how much new paint) and the effective `oiliness`. Blend mode starts with an empty brush.

**Bug caught before Kevin saw it:** the first ⌘-drag version returned early from the canvas code, which would have made the painting **disappear** while adjusting. It now sets a flag, skips painting, and draws the label after the canvas.

**Tests: 94** (73 engine + 21 app). New:
- Paint mode lays pure color and stays clean
- Paint & Blend only blends at light pressure, paints when firm
- Blend adds no paint
- Paint & Mix picks up more at light pressure
- Length makes paint run dry; `wet_medium`/`length` count as wet

---

## 2026-10-13: AI agents can paint, phase 1 (headless MCP) ✅
**Kevin's goal:** Claude, or any AI agent, should be able to use Oxide. Approach (Kevin's pick, like PhotoCraft): **every action is a command**, so the same engine can be driven from the UI, a CLI, a JSON control channel, or an MCP server. Plan: [[Oxide AI Agent Control]].

**New crates**
- **`oxide-commands`** (the command layer):
  - `Command`: a serde enum with 27 commands, written in JSON as `{"command": "stroke", "points": [[x,y],[x,y,pressure]]}`. The argument structs derive `JsonSchema`, and **their doc comments become the tool descriptions agents read**.
  - `Session`: a document + tool + color + brush states + dirty brush; `execute(Command) -> Result<Output, String>` where Output = Text / Json / Png
  - **Moved here so app and agents share them:** `tools.rs` (Tool, ToolState, BrushShape, pigments), `export.rs` (all formats), `palette.rs` (new_palette, hex, swatches, notes). The app re-exports them, so its code didn't change.
  - Helpers: `smooth: true` draws a Catmull-Rom curve through sparse points; pigments by name; `describe` explains the paint model to the agent
  - Limits: canvas ≤ 8192 px/side, ≤ 10 000 points/stroke; every change is one undo step
- **`oxide-agent`** (two programs):
  - **`oxide-mcp`**: MCP server on stdio using the official Rust SDK **`rmcp` 3.5** (`#[tool_router]`, `#[tool]`, `Parameters<T>`). Errors come back as tool errors with a readable message (the agent can correct itself); `snapshot` returns an **image** the agent can look at.
  - **`oxide-run`**: the CLI and JSON channel. One JSON command per line (file or stdin) gives one JSON result per line; errors include the line number; exit code 1 if anything failed.
  - `README.md` with setup for Claude Code / Claude Desktop; `examples/agent-study.jsonl`

**Verified end to end**
- `oxide-run` painted a small landscape study (oils with pigment mixing, a flat brush following strokes, an ink layer) and **exported a PNG that Claude looked at**. First time Claude could see an Oxide painting.
- A Python probe spoke real MCP to `oxide-mcp`:
  - initialize → 27 tools with schemas → new_painting, set_color, stroke
  - a bad hex gives `isError` + a helpful message
  - **snapshot returned a PNG** (a burnt sienna stroke on cold press, with natural taper)
- **Tests: 98** (73 engine + 11 commands + 14 app). New: commands parse from plain JSON; a full painting session (new, colors, brush, smooth stroke, layers, ink, pick, undo, snapshot); palette commands; helpful errors.

**Observation from finally seeing a painting:** the **canvas weave texture is very strong**. It shows through the paint like basketwork (at depth 0.4–0.5). Tune it: a lower default depth, and/or separate **Paper texture vs. Paint texture** visibility (backlog §6).

**Next phases:** (2) **live link**: the open app listens on a local socket so Claude paints *in your window*, with an "allow agents" switch and an indicator; (3) route the app's own UI actions through `Command` (macros, replay, time-lapse).

**Rust concepts used:**
- A workspace with 4 crates and moving modules between them (`use oxide_commands::{export, tools};` keeps old `crate::tools` paths working)
- **Internally tagged serde enums** (`#[serde(tag = "command")]`)
- **schemars** JSON Schema from Rust types
- **async** tool methods with **tokio**
- **Procedural macros** that generate the MCP router
- **Raw-string gotcha**: `r#"…"#` ends at the first `"#`, so JSON containing `"#1C2A6B"` needs `r##"…"##`

### Prompting guide (2026-10-13)
Kevin asked how to tell Claude to paint, and for an example of an acrylic painting from a reference photo in the style of Sargent. Documented in [[Oxide Agent Prompts]]: setup (`claude mcp add --scope user …`, new session, permissions), how it works (headless; open the `.oxide` in Oxide to keep working with wet paint), tips, a sunset prompt, and the **Sargent acrylic prompt** (toned ground, limited palette, big shapes → dry → modelling → few accents; low oiliness for acrylic). **Gap found:** agents can't load a reference photo yet. Planned: `import_image` reference layer + `pick_color` from it + `reference_snapshot`.

---

## 2026-10-13: First real agent painting: Sargent-style acrylic of Kevin's dog
Kevin pasted the Sargent prompt with his photo (`~/Downloads/IMG_0482.jpg`). This session couldn't use the MCP server (it started before it existed), so Claude painted through **`oxide-run`** with the same commands: **6 stages**, a snapshot checked against the photo after each. Results on the Desktop: `sargent-study.oxide` + `.png`. Full write-up with images, mistakes, and lessons: [[Oxide Agent Prompts]] ("First real run").

<img src="Attachments/oxide-sargent-dog-final.png" width="400">

- **Worked:** palette with named pigments; **Ultramarine + Burnt Umber → #3C3A34 warm near-black** (after a failed first mix); dry between stages; 3 layers; eyes with catchlights, collar with polka dots
- **Mistakes Claude made and fixed:** stick-thin ears, sliver eyes (flat brush), fence-post floor strokes, floor painted into the dog, picket-fence chest ticks, a gappy "basket" repaint, a cover-up that erased part of the collar
- **Kevin's verdict:** "looks like a 6 year old did it. Don't do it again." → Claude won't paint artwork for Kevin again; the effort goes into the tools
- **Backlog from this run:** reference-photo tools (import/pick/compare), region fill helpers for agents, lock transparency/masks, brush presets by name for agents, a **weaker canvas texture**, and bristles + impasto for a real Sargent look

---

## 2026-10-13: View tools: rotate, flip, greyscale ✅
Backlog batch #3. All are **view-only**: the painting itself never changes.
- **Rotate the view:**
  - **hold R + drag** on the canvas (free rotation)
  - **⌘⌥← / ⌘⌥→** (15° steps); **⌘⌥0** resets
  - Navigator: ⟲ / slider (−180°…180°) / ⟳ / Reset
  - Rotation pivots around the middle of the workspace. A fitted view stays fitted, and **Fit** accounts for the rotated canvas.
- **Flip horizontal** (**Shift+F**, Navigator "Flip"): mirror the view to check the drawing with fresh eyes
- **Greyscale** (**G**, Navigator checkbox): luminance computed in **linear light** (like a B&W photo), so values read correctly. Pure red shows as a mid-dark grey, pure blue as nearly black.
- **Zoom keys:** **0** = 100%, **.** = fit (⌘0 / ⌘1 still work)
- **View menu:** rotate left/right, reset, flip, greyscale (checkmarks); **status bar** shows "View: rotated 30°, flipped, greyscale" while any are on
- **Navigator:** the blue view box is now a **rotated quadrilateral** matching what's on screen; clicking it centers the view there in any rotation
- **Painting, picking, zoom-at-cursor, ⌘-drag and the brush cursor all work rotated or flipped**: a fixed-angle tip's outline turns with the view; follow-stroke tips follow your hand

**How:** a new `ViewXform` (center, scale, angle, flip, canvas size) with `to_screen` / `to_canvas` replaced the old axis-aligned rectangle. `View::keep_point_at` re-pans so a chosen canvas point stays under a chosen screen point (used by zoom, rotate, flip, and the navigator). Tiles are drawn as textured **meshes** (two triangles per tile), so they can rotate. Greyscale re-uploads the tiles through a linear-light conversion (a 256-entry lookup table).

**Tests: 103** (73 engine + 11 commands + 19 app). New: screen↔canvas round trip in rotated and flipped views; flip mirrors left and right; a quarter turn moves the top edge to the right; angle wrapping; greyscale keeps black and white and reads red lighter than blue.

**Rust concepts used:**
- A `Copy` struct with methods taking `self` by value (clippy's naming rule for `to_*`)
- `[T; 4].map(...)` for the four corners
- `rem_euclid` for wrapping angles
- `std::array::from_fn` to build a lookup table

### Fix: save dialogs opened in the palettes folder (2026-10-13)
**Kevin's report:** saving an image opened in the palettes folder (after he'd saved a palette); he wants the last save location remembered but kept separate from palettes.
- **Cause:** macOS reopens a file dialog wherever the *last* dialog was, unless the app says otherwise. "Import palette…" starts in the palettes folder, so every later dialog followed it.
- **Fix:** each kind of dialog has **its own remembered folder**, saved in settings (`last_folders`):
  - **Paintings** (Open, Save, Save As): default ~/Documents
  - **Exports**: default ~/Pictures
  - **Images** (Import Image as Layer): default ~/Pictures
  - **Palettes** (Import palette): always the palettes library folder
  - Every dialog now **sets its starting folder explicitly** (`OxideApp::dialog(kind)`), so none can inherit another's. A remembered folder that's been deleted falls back to the default.
- Test: folders are remembered separately, and a missing folder falls back. Tests: 104.

---

## 2026-10-13: Canvas texture fix: separate Paper and Paint texture ✅
**Problem** (seen in the agent test and every snapshot): the canvas weave's lighting multiplied over *everything*, so it showed through the paint like basketwork.

**Fix**, a **Canvas Visibility** split (Paper panel, 0–10 sliders):
- **Paper texture** (default **8**): how visible the texture is on **bare paper**
- **Paint texture** (default **3**): how much shows **through paint**
- Per pixel, the visibility blends between the two by **how much paint covers it**, so thick opaque paint mostly hides the weave while thin paint and bare canvas show it
- Only the *lighting* changes. The physical surface still decides where paint lands, so **dry brushing still catches the weave**.
- Saved with the painting (part of the paper settings; older files get 8 / 3), undoable (slider drags merge), and used in exports and the PSD paper layer
- Select Canvas keeps your visibility when you pick another surface
- AI agents: `set_paper` takes `paper_texture` / `paint_texture` (0–10), and `info` reports them

Before (old look, 10/10) → after (defaults 8/3), same test strokes:

<img src="Attachments/texture-before.png" width="300"> <img src="Attachments/texture-after.png" width="300">

**Engine:**
- `PaperSettings.paper_visibility` / `paint_visibility` (serde defaults for old files)
- `Paper::visible_shade_at(x, y, paint_alpha)`
- `Document::composite_and_coverage` computes color and paint coverage in **one pass** over the layers. A first version used a separate pass and cost 3.7 → 5.5 ms per full A4 redraw; merged, it's 4.5 ms.

**Tests: 106** (75 engine + 11 commands + 20 app). New: paint shows exactly paint-visibility × the paper's shading; zero visibility = no shading; older paper settings load with the defaults.

## 2026-10-13: Layer basics + tracing ✅
Backlog batch #4. All undoable, saved in `.oxide`, and available to AI agents.

| Action | Where | Key |
|---|---|---|
| **Duplicate layer** ("… copy", above) | Layers panel, Layer menu | ⌘J (⇧⌘D is Dry All) |
| **Merge down** | Layers panel "Merge ⏷", Layer menu | ⌘E |
| **Merge visible** / **to new layer** (keeps originals) | Layer menu | ⌥⌘E |
| **Clear layer** | Layers panel, Layer menu | ⌘⌫ |
| **Lock layer** (🔒 badge, can't paint) | Layers panel checkbox, Layer menu | ⌘/ |
| **Lock transparency** (α badge): paint only where there's already paint; erasing blocked | Layers panel checkbox, Layer menu | / |
| **Tracing layer** (T badge, locked, one at a time) | Layers panel checkbox, Layer menu | ⌥⇧T |
| **Import Reference Photo…**: scaled to fit, made the tracing layer, an empty layer added above to paint on | File + Layer menus | |

- **Tracing:** each stroke takes its color from the photo **where the stroke starts** and keeps it. Painting tools only; works while the tracing layer is **hidden**, so you can judge your painting alone. Turn tracing off to use your own colors.
- **Merging dries** the merged paint: one layer can't keep two layers' wet/dry order. Hidden layers and opacity are baked in (the result is 100% opacity).
- **Lock transparency** scales each dab by the paint already there, so soft edges stay soft when recoloring.
- Painting on a locked / tracing / hidden layer shows the 🚫 cursor and a note under the Layers panel.

**AI agents** (MCP + `oxide-run`): `duplicate_layer`, `merge_down`, `merge_visible` (`to_new_layer`), `clear_layer`, `import_image` (`reference: true` = tracing), `pick_color` `from: "reference"`, `set_layer` `locked` / `lock_transparency` / `tracing`; `info` lists the flags; `describe` explains tracing. Strokes on locked/tracing layers get a clear error.

**Engine:**
- `Layer { locked, tracing }`; lock transparency lives on the canvas (`Canvas::preserve_alpha`, checked per dab)
- New undo steps: `Edit::LayerFlags` and `Edit::Batch` (several edits undone together, in reverse: Merge Down = new pixels below + opacity + remove the top layer)
- Fixed: undoing a batch can briefly leave zero layers (Merge Visible of all layers); the active index no longer underflows
- `oxide_commands::import::image_layer_pixels`: shared photo loading for the app and agents

**Tests: 110** (78 engine + 12 commands + 20 app). New: lock transparency recolors without spilling or erasing; duplicate/merge/clear keep the picture and undo/redo; locks + tracing (one at a time, tracing color, undo); flags saved in files; an agent session importing a reference photo, tracing a stroke's color, and merging.

## 2026-10-13: Transform tool (⌘T) ✅
Kevin asked how to resize an image imported as a layer: there was no way. Now **Layer → Transform…** (⌘T) moves, scales, rotates and flips the current layer's paint (no deform/perspective/warp yet).

**On the canvas** (a blue box around the layer's paint):
- Drag **inside** = move · a **corner** = scale, keeping proportions (**Shift** = free) · an **edge** handle = stretch one way · **outside** the box = rotate (**Shift** snaps to 15°)
- Arrow keys nudge 1 px (Shift = 10) · **Enter** applies · **Esc** cancels · ⌘Z cancels too
- Zoom, pan, and view rotate/flip/greyscale keep working while transforming; any other command (Save, ⌘E, picking a menu item…) applies the transform first. The Layers panel is disabled until you Apply or Cancel.

**Transform panel** (top of the canvas): Move x/y in px, Size W/H % with a 🔗 keep-proportions toggle, Angle, ⟲/⟳ 90°, Flip horizontal / Flip vertical, **Fit canvas**, **Fill canvas**, Reset, Apply, Cancel.

**Import Image as Layer** now goes straight into Transform, so you can size and place the image right away.

**How it works:**
- The layer's paint is copied when the transform starts; each change **resamples from that copy**, so dragging back and forth never blurs it more than once. Apply = one undo step ("Transform"); Cancel puts the exact original back.
- Bilinear sampling; when shrinking it averages up to 4×4 samples per pixel so detail doesn't sparkle. **Wet paint stays wet** (wet and dry buffers are transformed together).
- A **pure move snaps to whole pixels** and just copies rows: crisp and fast. Timing on a full A4 / 300 dpi layer: rotate 28 ms, shrink 58 ms per update (a move was 66 ms before the fast path).
- Locked layers can't be transformed (unlock first); the tracing layer can be, once unlocked.

**AI agents:** `transform_layer` (`move_x/y`, `scale`, `scale_x/y`, `rotation`, `flip_horizontal/vertical`, or `fit: "fit"/"fill"`).

**Engine:** new `transform.rs` (`Transform` with apply/invert/corners/fitted, `content_bounds`, `resample`); `Document::begin_transform / preview_transform / apply_transform / cancel_transform / transform_layer`. **Tests: 114** (82 engine + 12 commands + 20 app). New: apply/invert round trip, paint bounds, move/scale/fit resampling, whole-pixel moves clip at the edges, preview → cancel / apply → undo, undo-while-transforming cancels, an agent fitting an imported image.

**Later:** deform (move single corners), perspective, warp; drag & drop import.

## 2026-10-13: Reference Image window; Import Reference Photo removed ✅
Kevin: *Import Reference Photo* and *Import Image as Layer* did the same thing. Keep Import Image as Layer, and show the reference image in its **own window, just to look at**, in a Reference Image panel:

**Changes:**
- **Removed** File/Layer → *Import Reference Photo…*. Tracing still works: Import Image as Layer → Transform → **Fit canvas** → tick **Tracing layer** in the Layers panel.
- **New: File → Open Reference Image…** and **Window → Reference image**, a floating, resizable window. The photo isn't part of the painting.
  - **Open…** (another photo), **Fit**, **Greyscale** (judge values), zoom %
  - Scroll / pinch = zoom around the pointer, drag = pan, double-click = fit
  - **Pick colors from it**: with the Picker tool (I), or hold **⌥** and click/drag
  - Remembers the photo and whether the window was open, so it comes back next launch (`reference_image`, `reference_open` in settings.toml). *(2026-10-20: the photo is now saved in each painting instead, see below.)* It shares the Images folder with Import Image as Layer.
  - Photos bigger than 2048 px are scaled down for display (egui's texture limit)
- AI agents: unchanged (`import_image` with `reference: true` still makes a tracing layer)

Not verified on screen by Claude (no screen-capture permission); Kevin to check.

## 2026-10-13: Pen polish: stroke + pressure smoothing, tilt options ✅
Backlog batch #5 (pen preferences). All in **Window → Pen settings**, saved in settings.toml.

**Smoothing**
- **Stroke** 0–100: a **pulled-string stabilizer**. The brush hangs behind the pen on a string; it only moves when the pen pulls the string tight, and then along the string. Small wobbles never reach the canvas, so lines are steady and curves smooth. Higher = steadier, with more lag. The string is up to 60 screen points long, so it **feels the same at any zoom**. While painting with smoothing on, the string (a thin white line from the brush dot to the pen) is drawn on the canvas.
- **Pressure** 0–100: pressure eases toward the pen's (100 = moves 10% of the way each update), so size/opacity jumps are smoothed.
- Both default to **0** (raw input, as before).

**Tilt & rotation**
- **Invert tilt**, **Tilt offset** (−180…180°), **Invert pen rotation**: for flat brushes that lean the wrong way (we had guessed the tilt y-axis direction)
- A **tilt compass** in Pen settings: lean the pen, and the line should point the same way.

**Code:** `oxide-app/src/smoothing.rs` (`Stabilizer`: start / follow / brush), `pen::adjust_tilt`, `pen::adjust_rotation`. App-only (agents send exact points already). **Tests: 118** (82 engine + 12 commands + 24 app). New: no string = exact; slack string ignores wobble, then trails by its length; a ±3 px zig-zag comes out within 0.5 px of straight; pressure easing.

## 2026-10-13: Native macOS menu bar ✅
Kevin noticed the menus were inside the window instead of in the Mac menu bar at the top of the screen, like other apps (Photoshop-style apps put File, Edit, … next to the app name).

**Now on macOS:** the menus are in the **system menu bar**: **Oxide** · File · Edit · View · Layer · Window · Help.
- **Oxide** app menu: About Oxide, Services, Hide Oxide, Hide Others, Show All, **Quit Oxide (⌘Q)** (still asks to save unsaved changes)
- Shortcuts show next to items (⌘S, ⇧⌘E…), check marks for toggles (Flip, Greyscale, Natural Colors, Lock, Lock Transparency, Tracing, the Window panels), and live labels/enabled states ("Undo Paint", "Apply Transform", Merge Down greyed on the bottom layer, layer items greyed while transforming)
- **Window** menu is the macOS Windows menu; **Help** gets the macOS search box
- **Help → Keyboard Shortcuts…** opens a window listing every shortcut (menu shortcuts from the same table the menus use, plus single keys and gestures). The old Help menu text moved there.
- Menu picks are ignored while a dialog (New, Export, Save changes?) is open, except Quit
- Items that used to act directly from the old menu (New/Delete/Move layer, Rewet, Natural Colors, the Window toggles) are now `Command`s, so menus and shortcuts share one path

**How:** `oxide-app/src/app/menus.rs`. `menu_spec()` describes every menu once (labels, commands, enabled, checked). On macOS, `native::NativeMenu` builds the real menu with **`muda` 0.21** (Tauri's menu crate) on the first frame, maps menu ids back to `Command`s, and each frame `sync`s only items that changed. macOS sends menu shortcuts straight to the menu bar, so the app skips those keys in its own shortcut handling (no double Undo). On other systems, or if the native menu fails, egui draws the same menus inside the window.

Not checked on screen by Claude (no screen/accessibility permission); Kevin to check.
**Fix (Kevin's check):** the bold app name showed **"oxide-app"** instead of "Oxide". macOS shows the app menu's own title, and without an .app bundle falls back to the program file name; eframe had named its default menu, but ours replaced it. Now `name_app_menu("Oxide")` sets it right after installing the menu (the same AppKit call eframe uses). A proper **.app bundle** (name, icon, Dock title) is still to do; the Dock may still say oxide-app.

## 2026-10-13: Oxide.app bundle (Dock name + icon) ✅
Kevin: the Dock still said "oxide-app". The Dock name comes from an **app bundle**, which a bare binary doesn't have.
- **`scripts/bundle-macos.sh --install`** builds release, assembles **Oxide.app** (Info.plist with name "Oxide", bundle id `com.kevingaddy.oxide`, Retina on, icon), ad-hoc signs it, and copies it to **~/Applications**. Details in [[Oxide Setup]].
- **Placeholder icon** `assets/Oxide.png`: a rust-orange brush stroke on a charcoal rounded square (generated with a throwaway Rust program; replace it with a real icon any time)
- Checked: launches from the bundle (`open ~/Applications/Oxide.app`), Finder/Spotlight name "Oxide"; no working-directory-relative paths in the app
- Later: open `.oxide` files by double-click (file associations need open-file events)

## 2026-10-13: Impasto (milestone 6) ✅
Thick paint with real relief, lit from the paper's light direction. Impasto Depth + Gloss.

![impasto-test](Attachments/impasto-test.png)
*Test strokes (not art): thickness 0.2 / 0.5 / 1.0, a flat brush following the stroke at thickness 1, a Blend pass across the third stroke, and a flat ink line.*

**Using it**
- **Properties → Thickness** (Oils & Acrylics, default **0.5**; 0 = flat). Agents: `set_brush thickness`.
- **Paper panel → Impasto depth** (0–10, default 5; 0 = paint looks flat) and **Gloss** (0–10, default 3). Saved with the painting, undoable. Agents: `set_paper impasto_depth / gloss`.
- The light comes from the paper's **Light** angle (225° = top-left), 40° above the canvas.

**How paint behaves**
- Fresh oil paint **builds up** to the brush's thickness × the tip's coverage, so **bristle streaks leave ridges** and a running-dry brush leaves thinner paint
- The brush **pushes the paint it moves**: it picks up the thickness under it and levels the surface toward it. **Blend and Smudge smooth ridges down**; oily brushes smear more.
- **Erasing** removes thickness. **Ink, pencil, marker, airbrush** add none: they sit on top of thick paint.
- **Thick paint hides the canvas weave** (paper texture fades by up to 85% under thick paint); thin paint still shows it.
- Layers **stack**: the lit relief is all visible layers' thickness added up. **Merge** adds thicknesses; **Transform** moves relief with the paint; **Dry** keeps it (dried impasto stays thick); **undo** restores it.
- Saved in `.oxide` (`layers/N.relief.f32`, only for layers with thick paint; older files load flat). Exports (PNG/JPEG/TIFF/WebP, with or without paper) include the lighting. PSD layers are flat colors.

**Engine**
- `Canvas.relief` (f32 per pixel, max 2.0) plus a cheap `has_relief` flag; `ReliefDab { build, smear_to, smear }` on `DabStyle`; `Brush.impasto`; `Canvas::sample_relief`
- New **`Buffers { dry, wet, relief }`** type used by undo, swaps, regions and transforms, so thickness travels everywhere paint does
- Lighting (`Document::light_pixel`): the normal from the stacked thickness's slope (averaged over 1 and 2 px for rounder paint), diffuse ratio vs. flat (0.35–1.8×), and a gloss highlight `cos³²` minus the flat highlight (only slopes shine). The thickness is summed once per redraw region (`relief_window`), and redraws extend 2 px for the neighbors.
- **Speed** (A4, 200 dpi): full redraw 5.9 ms flat, **16 ms with thick paint everywhere** (first version 24.7 ms; summing once per region and squaring instead of `powf` fixed it); a dab-sized redraw 0.14 ms.
- First look was too "embossed corduroy": fixed with the √coverage body (shallower grooves), the wider slope, and a lower steepness.

**Tests: 121** (85 engine + 12 commands + 24 app). New: a loaded stroke builds relief with ridges across it, a flat brush adds none, blending flattens ridges, erasing removes them; lit vs. shadow side, depth 0 = flat; undo/redo restores relief; Transform moves it; relief + impasto settings survive save/load.

**Not yet:** cast (soft) shadows, a light-height slider, per-layer impasto depth, palette-knife flattening, paint pushed into edge ridges, heightmap export, impasto on the mixing palette's thumbnail.

## 2026-10-13: Impasto: strokes move wet paint; dried paint stays ✅
Kevin: painting a stroke over another should move the first one a bit, unless it has been dried.

**Now**
- Each layer keeps **wet thickness** (still movable) as part of its total thickness. **Dry Layer / Dry All** turn it into dried thickness; **Rewet** makes it wet again; ink/pencil/marker/airbrush over wet paint dry the thickness under them (as they already did the color).
- **Over wet thick paint**, a stroke **plows**: it scrapes paint from under its middle and **shoves it into ridges along its sides**, and the paint it carries is dragged forward (smear). Harder with more pressure; by mode: Paint 0.5 > Paint & Mix 0.45 > Paint & Blend 0.35 > Blend 0.2 (Blend mostly smooths).
- **Over dried thick paint**, nothing moves: new paint **piles on top**, and the dried ridges show through it. (This also fixes the first version's limit that a second stroke couldn't build thicker.)

![impasto-plow-test](Attachments/impasto-plow-test.png)
*Test strokes: top row wet, bottom row dried. Left: a yellow stroke across; right: a Blend stroke across. Wet: the blue ridges are wiped and replaced by the yellow stroke's furrows, with color dragged along; Blend smears. Dried: yellow sits on top showing the ridges beneath; Blend does nothing.*

**Kevin's verdict:** "looks great" (2026-10-13).

**Engine:** `Canvas.wet_relief` (≤ `relief`; `Buffers` carries it too, so undo / transform / merge / files keep it); `ReliefDab.plow` (per dab, `1 − (1 − force)^travel` so spacing doesn't matter) and `push` (2.5 × the wet thickness under the brush, added as `4c(1 − c)` = strongest where the tip's coverage is half, its edge); `sample_relief` now reads wet thickness only. Files: `layers/N.wet-relief.f32` (older files load as dried). **Tests: 122** (85 engine + 12 commands + 24 app). New: a crossing stroke scrapes a furrow and raises a side ridge on wet impasto; on dried impasto nothing is scraped and the new paint piles up; wet thickness survives save/load.

## 2026-10-13: Bristle brushes (hair engine) ✅
Bristle brushes: the tip is made of **separate hairs** instead of one stamped shape. The biggest step toward real oil strokes.

![bristle-test](Attachments/bristle-test.png)
*Test strokes (not art): Bristle Round; a flat bristle brush following a curve; a sparse, thin-haired flat (scratchy); an oily bristle stroke across wet blue (hairs pick up blue → green streaks); a soft, splayed round on a wave; and a pressure ramp 0.2 → 1 (bottom: middle hairs only at first, then the full width).*

**Using it**
- **Presets:** **Bristle Round**, **Bristle Flat**, **Bristle Filbert**, **Sparse Flat** (few thin hairs, dry-brush), **Soft Hair Round** (soft, splaying). The old stamped "Bristle Flat" is renamed **Streaky Flat**.
- **Brush Creator → Shape & Grain → Bristle brush**: **Bristles** (4–300), **Thickness** (0 = scratchy hairlines … 1 = fat hairs), **Spread** (splay under pressure), **Stiffness** (soft hairs lag and fan out on curves). Save as a preset as usual (presets now store bristles).
- **Pressure:** light = only the middle hairs touch (thin, sparse); firm = the full width, splayed.
- Works with **every medium**: oils (each hair carries, picks up and runs out of paint on its own; builds and plows impasto per hair), ink/pencil/marker (dry-brush lines), eraser.
- **AI agents:** `set_brush bristles: 60` (0 = back to a stamped tip), `bristle_thickness`, `bristle_spread`, `bristle_stiffness`; `info` shows them.

**How it works:** see [[Oxide Brush Engine]] §2 (layout, lag, contact, per-hair paint, speed).

**Fixes while building**
- **Hooks at the start** of follow-stroke bristle brushes (hairs swung round once the direction was known): hairs now wait for the direction.
- **Thickness** first meant area coverage, but a moving brush sweeps every hair into a line, so even thin settings were solid (a test caught it). Now measured across the sweep: 0 leaves gaps between hair lines.
- The Brush Creator's stale "Smoothing: coming later" placeholder now points to Window → Pen settings.

**Tests: 126** (89 engine + 13 commands + 24 app). New: firm stroke ≈ brush width and light pressure narrower; few thin hairs leave gaps; hairs pick up wet paint individually (streaky); a follow-stroke bristle brush paints nothing before it knows its direction; agent `set_brush bristles` on/off and the error for bristle settings without bristles.

**Not yet:** MultiColored brush (load hairs with different colors, ⌥M), hair-by-hair cursor preview, per-hair length (splitting at the edges), bristle presets for the knife/fan shapes.

## 2026-10-13: MultiColored brush ✅
The MultiColored brush (⌥M): several colors loaded side by side. A stroke starts **striped** with all of them, and they **blend toward their average** as the paint mixes on the brush.

![multicolor-test](Attachments/multicolor-test.png)
*Test strokes (not art): yellow, red and blue loaded on a flat stamped brush (top) and a flat bristle brush (bottom), both following the stroke.*

**Using it**
- **⌥M**, **Edit → MultiColored Brush**, or the **Color panel** checkbox
- Load colors: **⌥-click** pigment or recent swatches, or **Add current color** (2–6 colors; click a loaded color to remove it; Clear). Turning it on loads the current color first.
- Best with **flat brushes that follow the stroke** (the colors run across the stroke). Oilier paint blends the colors faster.
- Works with every painting medium and with bristle brushes (each hair gets its band's color). Each stroke starts clean (no dirty-brush carry-over).
- **AI agents:** `set_multicolor colors: ["#E9C46A", "Cadmium Red", …]` (hex or pigment names; empty = off); `info` shows them.

**How it works:** [[Oxide Brush Engine]] → MultiColored brush. Two tuning fixes from the test strokes: per-band pickup (the stripes had washed out at once), and a slower color drift (they went muddy by mid-stroke).

**Tests: 129** (91 engine + 14 commands + 24 app). New: bands across the tip; a stroke starts with red on one side and blue on the other, and the split halves by the end (stamped and bristle); agent multicolor on/off and errors.

**Not yet:** Mix Color (X), primary/secondary color + swap, saving MultiColor sets.

## 2026-10-13: Color batch: primary/secondary, Mix Color (X), RYB wheel ✅
Three color features (backlog P1).

- **Primary + secondary color:** two overlapping swatches at the top of the Color panel (big = the color you paint with, small = secondary, starts white), the hex code, and **⇄ Swap**. Swap by clicking the small swatch, **⌘\\**, or **Edit → Swap Primary/Secondary Color**.
- **Mix Color (X):** hold **X** and pick a color from a swatch, a recent color, the canvas (Picker tool, once per click), the mixing palette, or the reference image: it **mixes 50/50 into the current color** like paint (pigment mixing when Natural Colors is on) instead of replacing it. Tap several times to creep toward a color. The Color panel shows a reminder while X is held; listed in Help → Keyboard Shortcuts.
- **RYB wheel:** an **HSV | RYB** switch above the wheel (remembered). The RYB ring is the painter's wheel: red, yellow and blue a third of the way apart, so paint complements sit opposite: red–green, yellow–purple, blue–orange. Colors are still the same screen colors; only where hues sit on the ring changes (piecewise-linear mapping: ring 0/60/120/180/240/300° = hue 0/30/60/120/240/280°).

**Code:** `OxideApp::pick_color` (every pick goes through it; X held = mix), `swap_colors`, `secondary`; `color_wheel(…, ryb)` with `ryb_map`; settings `ryb_wheel`. **Tests: 130** (91 engine + 14 commands + 25 app). New: the RYB mapping puts paint complements opposite and round-trips.

Not checked on screen by Claude (no screen access); Kevin to check the new swatches and the RYB ring.

## 2026-10-13: Texture tips + jitter ✅
Texture brushes: the tip **stamps an image** instead of a smooth ellipse.

![texture-tips-test](Attachments/texture-tips-test.png)
*Test strokes (not art), top to bottom: Sponge, Chalk, Splatter, Dry brush (oils), Rag, Speckle.*

**Using it**
- **New presets:** **Sponge**, **Chalk**, **Splatter**, **Dry Brush**, **Rag**, **Speckle** (each with suitable spacing and jitter)
- **Brush Creator → Shape & Grain → Tip** (Round or a texture; Hardness greys out for textures). **Stroke tab → Jitter angle / Jitter size / Scatter** (also useful with the round tip).
- Works with every medium, the wet engine (pickup, mixing, impasto) and MultiColored brushes. Saved in presets.
- **AI agents:** `set_brush tip` (round, sponge, chalk, splatter, dry_brush, rag, speckle), `jitter_angle`, `jitter_size`, `scatter`, and now **`spacing`** too.

**How it works:** [[Oxide Brush Engine]] §1 (tips generated in code, sampled in the tip's frame; jitter per dab).

**Tuning from the test strokes:** the first render was nearly solid (the test used ink's tight spacing; stamps filled each other's holes), so agents got a `spacing` setting and the presets use 0.25–0.7. The dry-brush tip went from too sparse (also stacked with the Oils tool's own streaks) to too solid to a middle setting with clear streaks.

**Tests: 131** (92 engine + 14 commands + 25 app). New: every texture tip has both paint and gaps, and nothing outside the tip.

**Not yet:** importing your own tip images (PNG), per-dab opacity jitter, a "dual tip" (texture × shape).

## 2026-10-13: Importing brush tips (Photoshop, PNG, GIMP) ✅
Kevin wanted to use the tips people use in Photoshop and other painting apps.

**What other apps use:** Many painting apps use plain grayscale **PNG images** for tips (often white paint on black). Photoshop brush packs are **.abr** files of *sampled* tips (one file can hold dozens). GIMP uses **.gbr** (one tip) and **.gih** (a set of variations).

**Using it**
- **Brush Creator → Shape & Grain → Import tips…** (pick one or several files): `.abr`, `.gbr`, `.gih`, PNG, JPEG, TIFF, WebP, BMP. The first imported tip becomes the current one; all appear in the **Tip** menu after the built-ins. **Remove tip** deletes an imported one. A tip with several variations (from .gih) shows "N variations" and each dab picks one at random.
- Images can be black on white (Photoshop style), white on black or transparent: Oxide looks at the border (or the alpha) to tell.
- Imported tips live in **`~/Library/Application Support/Oxide/tips/`** (as PNGs, `Name.png` or `Name#2.png` for variations) and load at startup. Presets that use them store `tip = "image:<name>"`; if the tip is removed, the preset falls back to round.
- Like the built-in textures, imported tips work best with wider **spacing** and **Jitter angle**; full-opacity ink over-stamps them to solid (GIMP does too).
- **AI agents:** `import_tip { path }`, then `set_brush tip: "image:<name>"`; the CLI and MCP server load the library at startup.

![tip-import-test](Attachments/tip-import-test.png)
*Test (not art): top, a white-on-black PNG tip imported and used with oils following the stroke; bottom, GIMP's "Acrylic 01" (.gih, 4 variations) stamped with ink at full opacity (builds up solid; the frames' texture is intact).*

**What carries over / what doesn't:** Photoshop *sampled* tips (the image) ✅; Photoshop's *computed* round brushes (no image) and its brush dynamics/settings ✗ (Oxide's own settings apply). Other apps' saved brush presets (their own formats) ✗, but their PNG tip images ✅. GIMP .gbr/.gih ✅.

**Code:** engine `Tip::Image` + registry (`register_tip`, `image_tips`, `unregister_tip`; tips are leaked `&'static` so `Tip` stays `Copy`), masks of any aspect, `Brush.tip_frame` (picked per dab); `oxide_commands::tip_import` (readers for images, ABR v1/v2 and v6+ with PackBits and 16-bit, GBR v1–3, GIH; crop to the paint + cap at 512 px; library save/load/remove); `DialogFolder::Tips` (starts in Downloads, remembered).

**Testing:** GIMP's real bundled brushes and a real PNG tip import and paint correctly. **ABR is only tested with files built by the tests** (no .abr on this Mac) — the first real Photoshop pack is the real test. **Tests: 137** (93 engine + 19 commands + 25 app).

## 2026-10-13: Open Recent, drag & drop, double-click .oxide in Finder ✅
Everyday conveniences.

- **File → Open Recent:** the last 10 paintings (missing files greyed out) and **Clear Menu**. In the Mac menu bar this submenu is rebuilt whenever the list changes (`NativeMenu.dynamic`); the in-window menu shows it too (`Entry::Submenu`).
- **Drag & drop onto the window** (a dark overlay says what will happen): a **.oxide** opens (asks to save changes first), **images** become a new layer and go straight into Transform, **.abr / .gbr / .gih** import brush tips. Several files at once work.
- **Finder:** `.oxide` files now belong to Oxide (their own type, *Oxide Painting*, with the Oxide icon). **Double-click** one to open it, even when Oxide isn't running; **Open With → Oxide** and dropping files on the **Dock icon** work the same way (images and brush files too).

**How the Finder part works** (`oxide-app/src/open_files.rs`): macOS sends an "open documents" Apple Event, which winit ignores. Oxide registers its own handler with `NSAppleEventManager`: when AppKit posts *will finish launching* (Apple's recommended moment, so the double-click that starts the app isn't lost; registering at the start of `main` didn't work because AppKit installs its default handlers during launch) and again once the app runs. Paths go in a queue the app takes each frame. Bug found by testing: reading the URL via `stringValue` gave nothing; `fileURLValue` works. The bundle's Info.plist declares the type (`com.kevingaddy.oxide.painting`, extension `.oxide`) and `scripts/bundle-macos.sh` registers the app with LaunchServices.

**Tested:** cold start (Oxide closed: `open painting.oxide` launched it and opened the painting) and warm (running Oxide switched to the painting); checked via the Open Recent list since Claude can't see the screen. Kevin's settings were backed up and restored after the test. Drag & drop onto the window uses the same code but couldn't be tested from the terminal. **Tests: 137.**

## 2026-10-13: Palette knife ✅
A new tool, **Knife (K)** (it replaces the greyed-out "Knife" placeholder in the Tools panel).

![knife-test](Attachments/knife-test.png)
*Test strokes (not art): two blue oil bands, the bottom one dried. Yellow knife spread down the left (smooth slab; over the dried band the old ridges show through), red knife spread across the middle (flat, with wet yellow dragged into it), and a knife scrape down the right (wet blue scraped off to a thin film; the dried band below untouched).*

**Using it**
- **Properties → Spread / Scrape** (instead of paint modes). Size, Opacity, Loading, Length, Oiliness (how much it drags wet paint), Thickness, dirty brush and ⌘-drag work as for oils.
- **Spread**: thick, smooth, flat-topped paint with crisp edges and ridges where paint squeezes out; drags wet paint along in long smears; pushes wet impasto aside hard. Running low, it skips over the canvas tooth.
- **Scrape**: an empty knife that takes wet paint off, leaving a thin smeared film. Dried paint stays.
- Default blade: long and thin (roundness 0.15), hard, follows the stroke. Any brush preset works too.
- **AI agents:** `set_tool knife`, `set_paint_mode spread | scrape`.

**How it works / fixes from the test strokes:** see [[Oxide Brush Engine]] → Palette knife. Three fixes: oils' running-dry streak dropout made the knife stripy (knives have no bristles: tip texture off); the scrape re-deposited most of what it scraped (now 15%) and was scaled by the deposit opacity (now by blade coverage); knife effects were measured against the radius instead of the blade's thickness.

**Tests: 138** (94 engine + 19 commands + 25 app). New: a knife band has a flat top with edge ridges; scraping removes wet paint but not dried paint.

## 2026-10-13: Soft cast shadows + light height ✅
Soft shadows and shadow altitude: thick paint casts a soft shadow on the paint and paper beside it, away from the light.

<img src="Attachments/shadows-light-20.png" width="400"> <img src="Attachments/shadows-light-60.png" width="400">
*Test strokes (not art): an oil stroke and a knife stroke at Light height 20° (left: long shadows down-right, ridges stand out) and 60° (right: short shadows).*

- **Paper panel → Shadows** (0–10, default 5) and **Light height** (10–80°, default 40; was fixed at 40). Low light = long raking shadows that show every brush mark; high = short. The direction is still the Light slider. Saved with the painting (older files: 5 / 40°), in exports too.
- **AI agents:** `set_paper shadows / light_height`.
- **How:** a short ray toward the light per pixel (see [[Oxide Brush Engine]] → Impasto model). Cost: worst case (thick paint over a whole A4) 16 → 19 ms per full redraw; painting unchanged.
- **Tests: 139.** New: the shadow falls on the side away from the light, and Shadows 0 removes it.

## 2026-10-13: Brush preset groups ✅
The Brushes panel had grown to 35+ presets in one grid. Now:
- **Collapsible groups:** **Round** (Round, Hard, Soft, Fine, Broad Soft, Dotted) · **Flat & Filbert** (Flat, Filbert, Chisel, Nib) · **Natural** (worn stamped: Worn Round, Rough Round, Streaky Flat, Dry Flat, Worn Filbert, Scruffy) · **Bristle** (hair brushes) · **Knife** (Knife, Rough Knife) · **Texture** (Sponge, Chalk, Splatter, Dry Brush, Rag, Speckle) · **My Brushes** · **Imported: <file>**. Each header shows a count; the group holding the current brush starts open, the rest remember being opened/closed.
- **Search** box at the top filters by name across all groups (matching groups open).
- **Your presets:** Brush Creator → Save as preset now has a **Group** field (pick an existing group from ▾ or type a new name; empty = My Brushes). **Right-click** one of your presets → **Move to group** or **Delete brush**. Older preset files show under My Brushes.
- **Imported tips become presets** automatically, one per tip, in a group named after the file (e.g. a Photoshop pack "Foliage.abr" → **Imported: Foliage**), set up for texture tips (spacing 0.25, jitter angle 1). Dropped brush files do the same.
- Built-ins are grouped by rule (`builtin_group`: name for flats/knives, then bristles → Bristle, texture tip → Texture, rough/streaky → Natural, else Round); user presets store `group = "..."` in their TOML.

**Tests: 141** (95 engine + 19 commands + 27 app). New: built-ins land in the right groups; old preset files have no group (→ My Brushes) and new ones keep theirs.

Live painting by agents (phase 2) is **on hold** at Kevin's request (2026-10-13).

## 2026-10-13: Per-layer impasto depth ✅
Per-layer Impasto Depth (Layer Settings): e.g. a thick, deeply lit underpainting with a flat glaze or detail layer on top.

<img src="Attachments/layer-impasto-test.png" width="400">
*Test (not art): equally thick strokes; bottom layer's own depth 10 (strong relief), top "Glaze" layer's own depth 0 (flat).*

- **Layers panel → Own impasto depth** (checkbox + 0–10 slider) for the current layer; unchecked = uses the painting's Impasto depth (Paper panel). Slider drags are one undo step ("Layer impasto depth"). Saved per layer in `.oxide` (older files: the painting's). Duplicating copies it.
- Lighting, gloss and cast shadows all use each layer's depth: when the thickness of visible layers is stacked up (`relief_window`), each layer counts by opacity × its depth (lighting steepness is now a constant 8; it used to be 8 × the painting's depth). The canvas weave hides under thick paint by the depth-scaled thickness.
- **Merge down / Merge visible** keep the look: each layer's relief is rescaled by its depth relative to the merged layer's.
- **AI agents:** `set_layer impasto_depth` 0–10 (−1 = use the painting's); `info` lists it per layer.
- **Tests: 142.** New: a layer at depth 0 looks flat, deeper = stronger relief, slider moves are one undo step back to the painting's depth; saved and loaded per layer.

## 2026-10-13: Layer groups ✅
Layer groups (⌥⌘G), one level deep.

**Using it**
- **Layer → Group Layer (⌥⌘G)** or the Layers panel's **Group** button puts the current layer in a new group ("Group 1"…). **Layer → Ungroup (⇧⌥⌘G)** or the group's **Ungroup** button dissolves it; the layers stay.
- **Moving layers in and out** (⏶/⏷, like Photoshop): a layer moved against a group's edge **joins** it first (no swap); a group's top/bottom layer moved outward **leaves** it. New layers, imports and duplicates made inside a group join it.
- **Layers panel:** a header row per group: 👁 (hide the whole group), ▸/▾ (open/close; closed groups hide their layers), 📁 name (count). Members are indented. With a grouped layer selected, **Group** settings show: name, **Group opacity**, Ungroup.
- **Group opacity fades the group as one picture**: its layers are composited together first, so overlapping layers in a 50% group don't show through each other. Hidden groups hide their layers (and block painting on them).
- Saved in `.oxide` (`groups` + each layer's `group` id; older files: no groups). Undo for every change (opacity drags = one step; open/close isn't an undo step). Exports include group opacity/visibility; layered **PSD** writes a flat list with each group's opacity and visibility folded into its layers (looks the same).
- **AI agents:** `group_layer`, `ungroup`, `set_group` (name / opacity / visible) for the current layer's group; `move_layer` moves in/out; `info` shows each layer's group.

**Engine:** `Layer.group: Option<u32>`, `Document.groups: Vec<LayerGroup>` (id, name, visible, opacity, open); layers of a group stay together in the list. Compositing goes through a per-redraw **plan** (`Step::Layer` / `Step::Group` for groups below 100%) used by the screen, exports, the picker and Merge Visible. `layer_shown` / `layer_weight` (opacity × group opacity) for relief lighting, merges and PSD. Undo: `Edit::Groups` swaps a snapshot of all groups + membership.

**Tests: 143.** New: a 50% group fades red-over-black as one picture (no black showing through); slider drags are one undo step; hidden group hides and blocks painting; joining/leaving by moving; new layer joins; ungroup + undo; saved/loaded with the same look. Agent smoke test: group, add a layer inside, rename + fade, move out, ungroup.

**Not yet:** groups inside groups, moving a whole group at once, group blend modes, drag-to-reorder in the panel.

## 2026-10-13: Layer blend modes ✅
How a layer's colors combine with what's below it.

- **Layers panel → Blend** (per layer): **Normal** · **Multiply**, Darken, Color Burn · **Screen**, Lighten, Color Dodge · **Overlay**, Soft Light, Hard Light · Difference, Exclusion · Hue, Saturation, **Color**, **Luminosity** (each with a hint: Multiply = a transparent glaze, Screen = projected light, Color = colorize, Luminosity = values...). The layer list shows non-normal modes (e.g. "Shadows · Multiply").
- Painting ideas: a **Multiply** layer for shadow glazes, **Screen / Color Dodge** for light and glows, **Overlay / Soft Light** for contrast, **Color** to tint an underpainting, **Luminosity** for value studies.
- Undoable, saved per layer (`blend = "multiply"`; older files: normal), in exports, and **PSD** writes Photoshop's own codes (`mul `, `scrn`, `over`, ...), so the layers open in Photoshop with the same modes.
- **Groups:** a group at 100% passes through (its layers blend with everything below, like Photoshop); a faded group is its own picture (modes inside blend with the group's layers), then fades in normally. **Merge Down** bakes the upper layer's mode in.
- **AI agents:** `set_layer blend: "multiply"` (names: normal, multiply, darken, color_burn, screen, lighten, color_dodge, overlay, soft_light, hard_light, difference, exclusion, hue, saturation, color, luminosity); `info` lists each layer's mode.

**Engine:** `blend.rs` (`BlendMode`, `blend(src, dst, mode)`: `(1−αb)·Cs·αs + (1−αs)·Cb·αb + αs·αb·B(Cb, Cs)`, non-separable modes via W3C SetLum/SetSat); the compositing plan carries each layer's mode. Blending is between layers only: painting and pigment mixing within a layer are unchanged.

**Tests: 144.** New: Multiply/Screen/Darken/Difference/Overlay values (white multiplies and black screens to no change, 50% gray overlays to no change); Color and Luminosity swap the right parts; no paint below = shows as is; keys round-trip; a Multiply layer darkens red, undo, save/load, PSD "mul " code, Merge Down bakes it.

## 2026-10-13: Selections and layer masks ✅
The biggest missing feature. Fixes "a cover-up pass wiped out finished detail" for good.

![selection-mask-test](Attachments/selection-mask-test.png)
*Test (not art), made through the agent commands: left, three oil strokes across an **ellipse selection** (kept to a clean circle); right, green strokes on a layer with a **mask**; one black stroke on the mask hides a diagonal band without erasing the paint.*

**Selections**
- **Select tool (L)** (replaces the "Select" placeholder): **Rectangle / Ellipse / Lasso** in Properties. Drag to select; **Shift** adds, **⌥** subtracts, **Shift+⌥** keeps the overlap; a click deselects. The edge shows as black-and-white dashes with every tool.
- **All painting stays inside the selection**: every brush, the eraser, smudge, knife, bristles, mask painting.
- **Select menu:** All **⌘A**, Deselect **⇧⌘A** (⌘D stays Dry Layer), Invert **⌘I**, Feather 2/5/10/25 px, Fill with Current Color **⌥⌫**, Clear **⌫**. The Select tool's Properties have the same buttons plus a Feather slider. Selection changes are undoable (not saved in the file).
- Soft selections: anti-aliased edges and feathering give partial values, so painting fades out at a soft edge.

**Layer masks**
- **Layers panel → ◐ Add mask** (or **Add mask from selection**; also in the Layer menu): hides parts of a layer without erasing them. Adding one turns on **Paint on mask**: strokes go to the mask, **dark colors hide, light colors reveal, the eraser reveals**, with any brush, pressure, and inside the selection; a note on the canvas says you're painting on the mask. Untick Paint on mask to paint the layer again.
- **On** (toggle the effect), **Apply** (erase the hidden paint for good), **Delete** (remove the mask, nothing erased). The layer list shows ◐ (on) / ◌ (off).
- Masks hide relief and shadows too, are saved in `.oxide` (`layers/N.mask.f32`), Merge Down bakes them in, and exports/PSD show the masked result (PSD: baked into the layer's pixels, so it looks the same in Photoshop).

**AI agents:** `select` (rect / ellipse box, lasso points; replace / add / subtract / intersect), `selection` (all, none, invert, feather, fill, clear), `mask` (add, on, off, apply, delete), `stroke` with `target: "mask"`; `info` shows the selection bounds and each layer's mask.

**Engine:** `selection.rs` (rasterize with exact horizontal edge coverage × 4 sample rows, rows in parallel; combine modes; feather = 3 box blurs; outline = merged pixel-edge runs); `Document.selection: Option<Arc<Vec<f32>>>` shared with the canvas as a **clip** during strokes (every dab's coverage × the selection); `Edit::Selection`. `Layer.mask: Option<LayerMask>`, `Layer::shown_pixel` used by compositing, exports and merges; mask strokes (`begin_mask_stroke / mask_dab / mask_line / end_mask_stroke`) with `Edit::MaskPixels` per region.

**Speed (A4, 300 dpi):** a selection first took ~250 ms (a visible hitch); exact edge coverage + parallel rows made it **5–11 ms**. Outline 44 ms (only when the selection changes). Feather 180 ms (a menu action).

**Tests: 155** (108 engine + 20 commands + 27 app). New: shapes' areas and soft edges, modes, feather, outline; painting stays inside a selection, fill/clear only the selection, selection undo; masks hide without erasing, on/off, paint-to-reveal as one undo step, save/load, export, apply + undo, merge bakes; agent selection + lasso mask + mask stroke.

**Known:** ⌘A goes to Select All even while typing in a text field (the Mac menu takes it first). **Transform** still moves the whole layer, not just the selection. **Not yet:** paint a selection with a brush (Paint Selection), magic wand / select by color, cut/copy/paste of a selection, expand/contract, save/load selections, viewing the mask as gray, clipping masks.

## 2026-10-13: Copy / Cut / Paste, transform the selection ✅
Selection follow-ups.

- **Edit → Cut ⌘X / Copy ⌘C / Paste ⌘V.** Copy takes the selected part of the current layer (or the whole layer without a selection), as you see it (mask applied). **Paste** puts it on a new layer ("Pasted") at the same spot and goes straight into **Transform** to place it (the old selection is dropped so the handles frame the pasted paint).
- **Inside Oxide** a copy keeps its **wet paint and thickness**. **With other apps:** copies also go to the Mac clipboard as an image (paste into Photoshop, Preview, Messages…), and **⌘V pastes an image copied anywhere** (a screenshot, a browser image) centered on a new layer. Oxide recognizes its own copy on the clipboard (a fingerprint of the image) and uses the richer version.
- **Transform with a selection** (⌘T or after paste) **lifts just the selected paint**: the handles frame the selection, the rest of the layer stays put, and the selection moves with the paint (one undo step, "Transform selection").
- **Text fields:** ⌘A / ⌘C / ⌘X / ⌘V now go to a text field while you're typing in one (layer names, hex codes, search) instead of the canvas. This also fixes the ⌘A problem noted with selections.
- **AI agents:** `copy`, `cut`, `paste` (a session clipboard; agents never touch the Mac clipboard); `transform_layer` moves only the selection when there is one.

**Code:** `Document::copy_selected / cut_selected / paste / paste_image`, `Clip` (region + all buffers, `rgba8()` for the clipboard); `TransformSource.lifted` (selected paint, the rest, the selection; preview = moved part over the rest; apply also resamples the selection). App: `arboard` crate (Mac clipboard, images), `OxideApp::copy / paste`, text-field passthrough as egui `Copy / Cut / Paste(text) / ⌘A` events.

**Tests: 157.** New: copy only the selected dot, paste on a new layer in place (undo "Paste"), transform moves only the selection and the selection moves along (undo both), cut erases and the clipboard image has the paint, a clipboard image pastes centered. Agent smoke test: select, copy, paste, move the pasted layer.

**Not tested on screen:** the real Mac clipboard round trip (needs key presses in the running app) — Kevin to try: copy part of a painting into Preview (File → New from Clipboard), and paste a screenshot (⇧⌃⌘4) into Oxide.

## 2026-10-13: Code review fixes + document.rs split ✅
From the code review ([[Oxide Code Review Tasks]]): 7 bugs and 5 smaller issues fixed, then a restructure. No new features.

- **Fixes you'll notice:** groups blend the same at every opacity (Pass Through); Merge Down warns when a blend mode can't survive it; Fill/Clear respect Lock Transparency; a much smaller undo cost for selections; clipboard errors show; the canvas banner says when the mask you're painting on is off.
- **Agents:** tool calls now run strictly in the order sent (they could race before), and a crashing command returns an error instead of breaking the server.
- **Code layout:** `oxide-engine/src/document.rs` (2,800 lines) is split up:
```
oxide-engine/src/document.rs            core types, strokes, paper, wet paint
oxide-engine/src/document/layers.rs     layer operations, merge, locks, tracing
oxide-engine/src/document/select.rs     selections
oxide-engine/src/document/clipboard.rs  copy / cut / paste
oxide-engine/src/document/masks.rs      layer masks
oxide-engine/src/document/groups.rs     layer groups
oxide-engine/src/document/transforming.rs  transform (and moving a selection)
oxide-engine/src/document/undo.rs       recording edits, undo / redo (flip)
oxide-engine/src/document/composite.rs  compositing, impasto lighting, pixel export
oxide-engine/src/document/tests.rs      the document tests
```
- The agent README moved into [[Oxide AI Agent Control]] (all docs live in the vault; see `CLAUDE.md` in the repo).

**Rust concepts used**
- **Splitting a type across files:** a struct can have many `impl Document { ... }` blocks, one per file. `mod layers;` in `document.rs` loads `document/layers.rs` as a child module.
- **Privacy follows modules:** a child module can see its parent's private fields and functions (so `layers.rs` can use `self.history`), but a private method defined *in* one child isn't visible to its siblings. Those became `pub(super)`: visible to the parent and all its children, still hidden from the rest of the crate.
- **Re-exports:** `pub use masks::LayerMask;` keeps the public path `oxide_engine::LayerMask` the same after the move.
- **Ordering async work:** a `#[tokio::main(flavor = "current_thread")]` runtime runs tasks on one thread, in order, which is what a painting server wants: each step depends on the one before.

**Tests: 160**, clippy clean. Same 172 functions and 35 document tests before and after the split.

**Still to check by hand:** Merge Down on a Multiply layer (⌘E) shows the warning; Fill/Clear with Lock Transparency on; text-field ⌘A / ⌘C / ⌘X / ⌘V (e.g. renaming a layer) paste once and leave the canvas alone.

## 2026-10-13: Themes ✅
**View → Theme**: Graphite (the new default, a clean modern dark look), Porcelain (light) and Classic, plus your own theme files. Details: [[Oxide Themes]].

## 2026-10-14: Small fixes: Dock icon, brush name, benchmark ✅
- Oxide keeps its own icon in the Dock while it runs.
- Above Properties, the brush in use shows its name and size (e.g. "Brush  Bristle Flat · size 14"), with "(edited)" once you change it beyond the size.
- An in-app painting benchmark: `OXIDE_BENCH=1` runs scripted strokes at several zoom levels, prints the timings, then quits (see [[Oxide Setup]]).

## 2026-10-14: Paint reaches the cursor at any zoom; Fit to Window ✅
- **Live preview of the stroke's end:** the end of the stroke is drawn under the cursor every frame, so paint never lags behind the pen when zoomed in.
- **Fit to Window** is now a real button (highlighted while the view is fitted): it shows the whole canvas as big as the window allows, up to 100%, and stays fitted when the window resizes (`.` or ⌘0).
- **Pen:** every pressure reading between frames is painted, so a line's width follows the pen smoothly, and the last moves as the pen lifts are painted too, so lines thin out at the end. Ink's light touch now thins down to 10%, for tapers.

## 2026-10-14 – 15: Engraving: Taper and the Hatch tool ✅
For drawings that look like wood or steel engravings. Full details: [Oxide Brush Engine → Engraving: taper and hatching](Oxide-Brush-Engine#engraving-taper-and-hatching-2026-10-14). User guide: [[Oxide Hatch Tool]], [[Oxide Shared Brush Settings]].
- **Taper** (every brush, 0–1): stroke ends come to a clean point, even with a mouse. **Both ends** / **⇄ Reverse** choose which ends. Always shown, greyed out while Taper is 0.
- **Engraver presets:** Engraver, Engraver Fine, Engraver Bold (Engraving group).
- **Hatch tool (H):** draw two rails, and evenly spaced lines fill between them, **Across** or **Along**. Settings: Spacing, Fade, Slant, Bend, Wobble, **Vary thickness**, **Break up** (dashes and dots toward the thin end, at both ends with a two-ended taper).
- **Edge rail** (Along): a third curve the lines start (or end) on.
- **Live hatch:** until you do something else, changing any setting redraws the last hatch. **✥ Move** drags it, and the arrow keys nudge it (Shift = 10 px). **✖ Clear rails** / **✖ Remove hatch**.
- Lines, Edge rail and Both ends / Reverse sit at the top of Properties for Hatch.
- Agents: `hatch` (rail_a, rail_b, direction, spacing, fade, slant, bend, wobble, vary, break_up, edge, seed) and `set_brush taper` / `taper_ends`. See [[Oxide AI Agent Control]].

**Rust concepts used**
- **`Option<&[T]>`:** `hatch_lines_with_edge(a, b, edge: Option<&[(f32, f32)]>, …)` takes an edge curve or nothing; the old `hatch_lines` just passes `None`, so existing callers didn't change.
- **Closures as small helpers:** the break-up and vary code pass `|t| …` functions around for "how far along the line", instead of writing a struct for each.
- **Seeded randomness:** each feature (wobble, break up, vary) has its own seeded random number generator, so turning one up doesn't reshuffle the others, and a redraw looks exactly the same.

## 2026-10-14 – 15: Layers and color picking ✅
- **Rename a layer in the list:** double-click its row, or right-click → Rename…. Enter or clicking away keeps it, Esc cancels. The Name field below still works.
- **Hidden layers** show a dimmed 👁 with a slash, so the button keeps its size.
- **Pick a color** from the canvas with any tool: hold **⌥** and click (except with Select, where ⌥ subtracts), or click **Pick** next to ⇄ Swap for a single pick that returns to your tool. Listed in the shortcuts window.
- New docs: [[Oxide Architecture]] (how the code fits together), and the user guide split into a page per tool (see [[Oxide Tools & Brush Properties]]).

**Tests: 178** (33 + 29 + 116), clippy clean.

**Still to check by hand:** Hatch: Edge rail, ✥ Move and arrow nudges, Clear rails / Remove hatch, Vary thickness, Both ends greyed out at Taper 0. Layer rename and the eye icon. ⌥-pick and the Pick button. Ink taper with the pen, the zoomed live preview, Fit to Window. From 2026-10-13: Merge Down warning, Lock Transparency fill, text-field shortcuts, themes.

## 2026-10-16: Abstract generator: palettes, random brushes, `list_brushes` ✅
Details are in [[Oxide Abstract Generator]]. In short:
- **One palette file:** `scripts/abstract/palettes.json` holds all 77 palettes (hex only; the pigment-name table was removed). The background now comes from the chosen palette.
- **New agent commands:** `list_brushes` returns every brush (built-in and saved) as an array, and `set_brush preset: "<name>"` selects one. Both are in `oxide-run` and the MCP server (46 tools). See [[Oxide AI Agent Control]].
- **Code move (Rust):** `BrushPreset`, the built-in brush list and the saved-brush file loading moved from `oxide-app/src/presets.rs` into `oxide-commands/src/presets.rs`, so the app and the commands share one copy. The app keeps only the thumbnails and the panel list. The preset tests moved with the code. `oxide-commands` gained a `toml` dependency. See [[Oxide Architecture]].
- **Python:** `brushes.py` (`list_brushes()`, `random_brush()`); `abstract.py` gives each layer a random brush. Seeds that made a painting before now make a different one.
- Comments added throughout `abstract.py`.
- **Shapes:** `scripts/abstract/shapes.py` paints a circle, square or triangle from a brush, color, center point and size (optional fill, rotation, tool and brush size).
- **Random shape:** `random_shape()` in `abstract.py` randomly decides whether to add a shape, which kind, and all its inputs. `generate()` calls it once, right after the background, on its own layer (about half of paintings get a shape; the Ground layer often covers most of it).
- **Background brush:** the background coat is now painted with a random brush (`background.py` takes a `brush`); see [[Oxide Abstract Generator]].
- **Testing mode (temporary):** `STROKE_LAYERS = False` and `SHAPE_CHANCE = 1.0` in `abstract.py` make every painting just the background plus one shape. Set `STROKE_LAYERS = True` and `SHAPE_CHANCE = 0.5` to restore full paintings. (The chance check in `random_shape()` is also commented out, so a shape is always painted until it's un-commented.)

## 2026-10-17: Composition points (thirds and golden ratio) ✅
Details are in [[Oxide Abstract Generator]]. In short:
- **New `scripts/abstract/points.py`:** `thirds_points`, `golden_points`, and helpers `pick_points` (different points, with a diagonal-opposite second pick for balance), `nudge`, `fit` (keep an object on the canvas) and `golden_sizes`.
- **`abstract.py`:** each painting picks one rule at random (`comp.rule`). The focal point and the shape's center now come from its four strong points (nudged a little), and `comp.anchor()` keeps the whole shape on the canvas. Shapes used to be able to hang off the edge.
- **Checked:** 300 seeds, the shape's outline always stayed on the canvas; the rules split about evenly. Painted a few pictures to look at them.
- **Golden spiral and diagonal added:** `spiral_points` (golden-ratio cuts of the canvas; centers ordered biggest first, the eye last), `diagonal_points`, `mirror()` to turn them, and `pick_points(..., ordered=True)`. A painting now picks one of four rules (thirds, golden, diagonal, spiral) and a random mirror; the spiral's eye is the focal point. Checked on 400 seeds (shape always on the canvas) and looked at a circle on every point of both new layouts.
- **Common brush variation:** `brushes.random_settings(rng, brush, amount)` varies a brush's settings (around its own values for shape settings, around a middle value for paint settings); 680 random `set_brush` commands were all accepted by the app. Shapes take it through a new `settings` argument, and `random_shape()` uses it.
- **Clusters:** `scripts/abstract/cluster.py` has the `Cluster` class: a random number (6 to 24) of random marks, each with its own position, length, direction, curve, pressure, width, color shade and brush settings. Same inputs as a shape plus a random generator. Not wired into `generate()` yet.
- **`random_cluster()`** (in `cluster.py`) decides whether to add a cluster (chance 0.5) and picks all its inputs at random, then places it on a strong point, nudged and kept on the canvas (`Cluster.reach()` gives its size before it's made). Checked on 400 seeds (marks always on the canvas) and painted two.
- **Shape and cluster in `generate()`:** one of each, always (testing mode), on different strong points from `pick_points`. `random_shape()` moved into `shapes.py` and `random_cluster()` lives in `cluster.py`, so each object's randomizer is isolated for tweaking. New switch `CLUSTER_CHANCE` (testing). Checked on 300 seeds: everything stayed on the canvas; painted three.
- **Shape tools by weight:** `TOOL_WEIGHTS` in `shapes.py` (oils 50, ink 15, marker 15, pencil 10, knife 10) replaces the old oils/ink/pencil/marker choice and adds the knife. Checked over 4000 shapes and painted one square per tool. The cluster still has its own older tool choice.
- **Paint styles:** `scripts/abstract/paint_styles.py` has six paint-only (oils, `paint` mode) styles that make bold marks like Kevin's reference sheet: `slash`, `fan`, `block`, `wedge`, `swoosh`, `flame`. Each has ragged dry-brush edges, fine tapered hairlines and splatter, and works with any brush (checked with eight). Tuned by painting and comparing against the reference (flatter paint, hairlines, per-stroke run-out). Sheet: ![paint-styles-sheet](Attachments/paint-styles-sheet.png). Not used by `generate()` yet; the swoosh is the weakest. **Randomized (later the same day):** the settings are no longer hardcoded: the look-defining ones come from a `RANGES` table at the top of `paint_styles.py`, and `loading` and `thickness` are drawn from the whole 0 to 1 range once per mark, with each stroke varying a little around them. See [[Oxide Abstract Generator]].
- **Random paint marks in `generate()`:** `paint_styles.random_paint_style()` picks a style and every input at random; `generate()` paints 3 to 8 of them (`MARK_COUNT`) right after the background, on one "Paint marks" layer, with the six styles shuffled and dealt out in turn (a random subset, no repeats, with 6 or fewer marks). Checked on 300 seeds (nothing but splatter left the canvas) and painted four. Seen: marks pile up on the few strong points, and a mark can match the background color and vanish.
- **Still open:** a shape can match the background color and vanish (Kevin said "not yet"), the order and number of shapes and clusters (Kevin: later).

**Tests:** the whole workspace builds with no warnings and all tests pass, including a new one for listing and selecting brushes. The Brushes panel itself was not opened after the code move.

**Still to check by hand:** open the app and look at the Brushes panel (built-ins, your saved brushes, thumbnails, saving and deleting a brush) after the move. Delete the unused `scripts/abstract/palettes/` folder.

## 2026-10-17: Conductors and objects (`randomizers.py`) ✅
Kevin's design: many **conductor** files like `abstract.py`; each decides what goes on the canvas and sends values to **object** files (`shapes.py`, `cluster.py`, `paint_styles.py`, `background.py`), which never randomize a value a conductor might want to control. Details in [[Oxide Abstract Generator]]. In short:
- **New `randomizers.py`:** the shared random inputs (`shape_args`, `cluster_args`, `cluster_marks`, `style_args`, `paint_settings`, `style_options`, `background_args`, and the small `pick_*` helpers). The tables of random ranges and weights moved here.
- **`Cluster`** now takes the whole list of marks (position, length, heading, bend, pressure, radius, color, settings) and an `aspect`; it does no randomizing. **Each paint style** takes all its structure (`hairs`, `splatter`, `heading`, ...) and a `paint` dict (every setting, including `loading` and `thickness`) plus a `seed` for the fine texture only. **`background.background`** takes its color, paper kind and depth. **`shapes.py`** lost its `random_shape` and tool table and gained a pure `reach()`.
- **`abstract.py`** became a conductor: `make_background`, `make_paint_mark`, `make_shape` and `make_cluster` get random values from `randomizers`, work out the position, and send everything to the object files.
- **Checked:** the object files have no randomness except the seeded texture; same inputs give the same output; sent values arrive (33 hairlines and 7 flecks painted exactly 33 and 7); 300 paintings stayed on the canvas; 40 paintings through the app, 44519 commands, none failed. A picture made only from exact values (a ring of twelve identical marks, a loaded narrow fan, a thin pale slash) came out as sent: ![constructor-exact-values](Attachments/constructor-exact-values.png)
- **Changed:** seeds that made a painting before now make a different one. The shape's chance check (commented out by Kevin) moved with `make_shape` into `abstract.py` and is still commented out.
- **Module split (Kevin's refactor, for building several conductors):** `abstract.py` (564 lines) was split into `palettes.py` (Kevin started it; I added `luminance`), `composition.py` (the `Composition` class: `anchor`, `clamp`, `start_point`, `flow_path`), `commands.py` (`brush_command`, `color_command`, `write_script`, `run_script`) and `makers.py` (`make_background`, `make_paint_mark`, `make_shape`, `make_cluster`). `abstract.py` keeps only `generate`, `main` and the testing switches (about 235 lines, then 188 once `main` moved into `cli.py`). Checked: the output is identical to before for 100 seeds (and 20 with the stroke layers on). New tests for the palettes, composition, commands and the file layout: 97 tests in all (88 fast, 9 with `--app`). See [[Oxide Abstract Generator]], "Module layout".
- **Second conductor, `abstract2.py`:** a background, then a random 2 to 20 shapes and a random 2 to 20 clusters (`SHAPE_COUNT`, `CLUSTER_COUNT`), each on a strong point (chance `STRONG_POINT_SHARE` = 0.5) or a random place. The command line moved out of `abstract.py` into the shared `cli.py` (`cli.run`), which also names the files after their conductor; `commands.finish` was added. `abstract.py` still writes exactly the same scripts (byte-identical check). New tests for it and the shared command line. See [[Oxide Abstract2]]; a sample render is there too.
- **Tests:** `scripts/abstract/test_items.py` has 108 tests (97 fast, no app, about a second; 11 more with `--app`, about 45 seconds) for the shapes, cluster, paint styles, background, points, randomizers and the conductor, including a test that the object files don't use the global random generator. Run with `python3 scripts/abstract/test_items.py` (`-v` to list them, `--app` for the app ones, a class name for one group). All the commands are listed in [[Oxide Abstract Commands]].

## ▶ Next session

Kevin: try watercolor **backruns** (a wash, wait about 15 s, Water mode, drop water in), **Lift** and **Dries by itself** (see the last 2026-11-30 entry). Remaining watercolor ideas: watercolor brush presets, staining vs. lifting pigments.

Earlier: Kevin: try the **Watercolor tool** (W): a wash on Rough or Cold press paper (no jump when you lift the pen), a second color dropped in while wet, then ⌘D and glaze blue over yellow (should go green). See the 2026-11-30 entries at the bottom. Next watercolor candidates: a clear-water brush and lifting (with its own water map), backruns, watercolor brush presets, drying over time. Then the **Fill tool** (F): ink lines on one layer, fill on a layer below; Tolerance, Grow, and a Wet paint fill blended with oils (see the 2026-11-30 entry at the bottom). Next candidates: the Blend tool (decide what it does differently from Smudge and oils Blend mode), gap closing for Fill, Pastel.

Earlier: Kevin: try the Hatch tool (H) end to end: Across and Along, Edge rail, Move, Vary thickness, Break up; layer rename by double-click; ⌥-click to pick a color. Next candidates: a second (far-end) edge rail, hatch rotate/scale, one-step crosshatch, Repeat Last Stroke, a Threshold command, a scratchboard engraver, a "Broken line" option for ordinary brushes, LICENSE/README before going public.

Earlier: Kevin: try ⌘C → Preview (New from Clipboard), a screenshot → ⌘V in Oxide, and ⌘T with a selection. Next candidates: magic wand / select by color, paint-a-selection (Q), drag-to-reorder layers, pastel tool, region fill helpers for agents.

Earlier: Kevin's verdict on selections + masks (Select tool L; Layers panel → Add mask, Paint on mask). Follow-ups: transform only the selection, cut/copy/paste, magic wand, paint-a-selection (Q), view mask. Other candidates: drag-to-reorder layers, pastel tool, region fill helpers for agents.

Earlier: Kevin's verdict on blend modes (Layers panel → Blend; try a Multiply glaze over a painting). Next candidates: **selections + layer masks** (big), drag-to-reorder layers, pastel tool, region fill helpers for agents, export/share a brush set.

Earlier: Kevin's verdict on layer groups (⌥⌘G; ⏶/⏷ to move layers in/out; group opacity). Next candidates: **layer blend modes**, drag-to-reorder layers, moving a whole group, region fill helpers for agents, export/share a brush set, HSL/HSLuv.

Earlier: Kevin's verdict on per-layer impasto (Layers panel → Own impasto depth). Next candidates: **layer groups**, region fill helpers for agents, export/share a brush set, HSL/HSLuv color models, layer blend modes.

Earlier: Kevin's verdict on brush groups (Brushes panel; save a preset into a new group; right-click → Move to group). Live agent painting is on hold. Next candidates: region fill helpers for agents, export/share a brush set, environment lighting, HSL/HSLuv color models, per-layer impasto depth, Layer groups.

Earlier: Kevin's verdict on shadows (Paper panel → Shadows, Light height; try a low light ~20° on thick paint) and the knife. Next candidates: **brush preset groups**, agent live link (phase 2), region fill helpers for agents, environment lighting.

Earlier: Kevin's verdict on the palette knife (K; Spread over wet and dried paint, Scrape). Next candidates: **soft cast shadows** (impasto), agent live link (phase 2), region fill helpers for agents, brush preset groups (Round / Flat / Knife / Texture / Bristle / Imported).

Earlier: Kevin: try double-clicking a .oxide in Finder, File → Open Recent, and dropping an image / .abr onto the window. Next candidates: **soft cast shadows** (impasto), **palette knife**, agent live link (phase 2), region fill helpers for agents.

Earlier: Kevin: try **Import tips…** with a real Photoshop **.abr** pack (the first real-world ABR test) and some PNG tips. Next candidates: soft cast shadows (impasto), palette knife, agent live link (phase 2), region fill helpers for agents, Open Recent, drag & drop import, .oxide double-click.

Earlier: Kevin's verdict on texture tips (presets Sponge, Chalk, Splatter, Dry Brush, Rag, Speckle; Brush Creator Tip + Jitter) and the color batch. The P1 backlog is essentially done. Next candidates: **import your own tip images**, soft cast shadows (impasto), palette knife, agent live link (phase 2), region fill helpers for agents, Open Recent menu, drag & drop import, .oxide file double-click.

Earlier: Kevin's check of the color batch (primary/secondary + ⌘\\, hold X and click swatches, RYB wheel) and the MultiColored brush. Remaining P1: **Volumes panel extras** (show/hide sliders), **texture-image tips** (Paint tab). Bigger options: soft cast shadows, palette knife, agent live link (phase 2), region fill helpers for agents.

Earlier: Kevin's verdict on the MultiColored brush (⌥M; ⌥-click swatches to load; a flat brush following the stroke; try with Bristle Flat) and on bristle brushes. Next candidates: the small color batch (**primary/secondary color + swap, Mix Color X, RYB wheel**), soft cast shadows, palette knife, agent live link.

Earlier: Kevin's verdict on bristle brushes (presets Bristle Round/Flat/Filbert, Sparse Flat, Soft Hair Round; light vs. firm pressure; oily bristle stroke across wet paint; Brush Creator → Bristle brush). Next candidates: **MultiColored brush** (P1; natural now), the small color batch (primary/secondary color + swap, Mix Color X, RYB wheel), soft cast shadows, palette knife, agent live link.

Earlier: Impasto done and approved (thickness, lighting, gloss, wet paint pushed by new strokes, dried paint stays). Next candidates: **bristle engine** (real bristles; per-bristle ridges in the impasto), **soft cast shadows** + light-height slider, palette knife, agent live link (phase 2), region fill helpers for agents.

Earlier: Kevin's verdict on impasto (Oils, Thickness 0.5–1, Paper panel Impasto depth / Gloss; try Blend over thick paint, ink over it).

Earlier: Kevin: launch Oxide from ~/Applications (Dock should say Oxide); rerun `scripts/bundle-macos.sh --install` after code changes.

Earlier: Kevin's check of the native menu bar (shortcuts like ⌘Z, ⌘S, ⌘T still work once, check marks, Quit asks to save). Then pen smoothing feedback; next candidates: impasto (#6), agent live link, bristles.

Earlier: Kevin's verdict on pen smoothing (try Stroke ~30–50 for ink lines; check the tilt compass) and the Reference Image window. Next candidates: **impasto (#6, milestone 6)**, agent phase 2 (live link), `reference_snapshot`, region fill helpers for agents, bristle engine.

Earlier: Kevin's verdict on the Reference Image window (File → Open Reference Image…; zoom, pan, ⌥-click to pick a color) and the Transform tool.

Earlier: Kevin's verdict on the Transform tool (import an image, drag the handles, Fit canvas, Enter) and on layer basics + tracing. Next candidates: pen smoothing (#5), impasto (#6), agent phase 2 (live link), `reference_snapshot`, region fill helpers for agents.

Earlier: Kevin's verdict on layer basics + tracing (try Import Reference Photo, lock transparency on a finished stroke, ⌘E). Next candidates: pen smoothing (#5), impasto (#6), agent phase 2 (live link), `reference_snapshot`, region fill helpers for agents.

Earlier: Kevin's verdict on the texture fix and the view tools. Next candidates: layer basics + tracing (#4), pen smoothing (#5), impasto (#6), agent phase 2 (live link).

Earlier: Kevin's verdict on the view tools. Next candidates: **canvas texture fix** (paper vs. paint texture, P1↑), layer basics + tracing (#4), pen smoothing (#5), impasto (#6). Agent phase 2 (live link) when wanted.

Earlier: Kevin: try it from Claude Code (`claude mcp add oxide -- …/oxide-mcp`) and ask Claude to paint something. Then: live link (phase 2), or tune the canvas texture, or the next backlog batch (view rotate/flip/greyscale).

Earlier: Kevin's verdict on paint modes (try 1–5, V/A tap vs hold, ⌘-drag; with the pen, Paint & Mix / Paint & Blend at light vs firm pressure). Next batches: view rotate/flip/greyscale (#3), layer basics + tracing (#4), pen smoothing (#5), impasto (#6).

Earlier: Kevin's verdict on palette notes. Then from the backlog: paint modes, view rotate/flip/greyscale, layer basics (+ tracing), pen smoothing, impasto, bristles (try blue + yellow with an oily brush; toggle Edit → Natural Colors). Then: Mixing Palette panel, or paint modes, or view rotate/flip/greyscale.

Earlier pending: Kevin's verdict on exports (try a PSD in Photoshop/Photopea) and on pen pressure (light touches, Pen settings meters, tilt direction), then on the New Artwork + Select Canvas dialogs and the paper surfaces. Then: **export formats** ([[Oxide Export Formats]]) or **pigment mixing** (milestone 5). Later: bristle engine, impasto, XP-Pen pressure.

## 2026-10-18: Random paint settings for brushes ✅

- **`brushes.PAINT_SETTINGS`** (opacity, loading, length, oiliness, thickness, grain) used to be a fixed middle value nudged a little by `amount`, so every shape and cluster carried about the same paint. Each is now drawn at random from its whole range (opacity, loading, length 0.2 to 1; the others 0 to 1) in `brushes.random_settings`. `amount` still scales the shape settings; it no longer narrows the paint ones. Seeds make different paintings than before (same number of random draws, new values).
- **Test fix:** `TestAbstract2` assumed counts of 2 to 20; Kevin widened `SHAPE_COUNT` / `CLUSTER_COUNT` to (2, 100), so the test now checks the counts stay in range and reach both ends of it.
- **Weights:** `brushes.SETTING_WEIGHTS` (0 to 1 per setting; default 1 = unchanged) limits the randomness of chosen settings; `random_settings` also takes a `weights` argument. One new test. How a weight of 0.9 vs 0.1 works, with tables, is in [[Oxide Abstract Generator]] ("Setting weights").
- **Bias:** weights only narrow the band, so `brushes.SETTING_BIAS` (a power per setting; above 1 leans low) was added, with loading at 2.0 for shapes, clusters and paint-style marks. One new test.
- **Conductor tuning:** a conductor passes `tuning={"weights": ..., "bias": ...}` to `make_shape` / `make_cluster` / `make_paint_mark`, which hands it down to `brushes.random_settings`; `abstract2.py` has `BRUSH_TUNING`. Two new tests.
- 112 tests pass. Details in [[Oxide Abstract Generator]] ("Random brush settings").

## 2026-10-18: Trees (`tree.py`) ✅ first version

- **`tree.Tree`** (object file): a leaning trunk (light side, flared foot, dark shadow side), dark branches, and a crown of hundreds of flat chunky dabs plus a few dry wind smears, in the style of Kevin's plein-air reference. Takes every value explicitly; only the stroke texture is seeded.
- **`randomizers.tree_args`** builds one from a palette (darkest color = shadow and branches; crown from three palette colors, darker toward the bottom; sky holes; size capped to fit the canvas). **`makers.make_tree`** places it on a strong point.
- Demo: `python3 scripts/abstract/tree.py --palette moss --seed 7 --run`. Sample render in [[Oxide Abstract Generator]] ("Trees").
- Not painted by any conductor yet. Gaps: smooth oval crown, faint trunk, no ground or shadow.
- `TestAbstract2` now pins the conductor's switches (`SHAPE_COUNT`, `CLUSTER_COUNT`, `BRUSH_TUNING`), because editing them while experimenting (Kevin set shapes to (0, 0)) broke the tests. 122 tests pass.
- **More random trees (later the same day):** `TREE_RANGES` in `randomizers.py` controls how much trees vary: crown size and height, trunk length, lean, density, number of branches, holes and smears, 1 to 4 crown lobes (ball, lopsided mass or separate clouds) and a random wind side. The Tree object takes `trunk_share` and `crown_height` as inputs. 123 tests pass.
- **Fix:** `tree.py` defaulted to seed 1 and the `moss` palette, so every run painted the same trees. It now picks a random palette and seed each run (printed, and in the file name) unless you pass them.
- **Demo:** `tree.py` painted two trees because its demo looped over two x positions (copied from the cluster demo). It now paints one by default; `--count N` paints N side by side.

## 2026-10-18: Third conductor, a forest (`abstract3.py`) ✅ first version

- **`abstract3.py`**: sky (background), ground, then 8 to 30 trees painted far to near; each tree gets a depth that sets its size, where its base stands below the horizon, and how much its palette colors are hazed toward the sky color. Sample render and switches in [[Oxide Abstract3]].
- New shared parts: `ground.py` (object), `randomizers.ground_args`, `makers.make_ground`, `palettes.blend`, and `make_tree(base=, short=)`.
- 134 tests pass (123 fast + 11 `--app`). The fast suite takes about 12 seconds now (the forest tests paint many trees).
- Known gaps: few trees read as separate trees, random scatter, flat ground, the sky is just a palette color.

## 2026-10-18: Record Actions (paint by hand, get a `.jsonl` script) ✅ first version

- **⏺ Record** (left end of the status bar, or **File → Record Actions**) writes down what you paint and do as an oxide-run script; **⏹ Stop** (or **File → Stop Recording and Save…**) asks where to save the `.jsonl`. Cancel the dialog and it keeps recording. How to use it and what it catches: [[Oxide Abstract Commands]] ("Recording a script in the app").
- **How it works:** `oxide_commands::recorder::Recorder` (new, `crates/oxide-commands/src/recorder.rs`) keeps a copy of what the replaying `Session` will hold (tool, brush, color, layers, paper) and writes only the commands that change it, just before the stroke or action that needs them. The app side is `crates/oxide-app/src/app/recording.rs` plus small hooks (canvas strokes and mask strokes, hatch, select, transform, copy/cut/paste, import, New/Open).
- The Layers panel's buttons (new, delete, move, duplicate, merge, clear, group, ungroup, mask add/apply/delete), the Wet media buttons (dry, dry all, rewet) and the Select tool's buttons (all, deselect, invert, fill, clear) now go through the same command path as the menus and shortcuts, so one place records them.
- New dialog folder `recordings` (starts in Documents).
- 5 new tests in `recorder.rs`; the main one records strokes on two layers, a renamed and faded layer and a paper change, replays the script in a fresh `Session` (as oxide-run does) and checks the result. All `oxide-commands` and `oxide-app` tests pass; clippy is clean. Not yet clicked through in the running app.
- **Import Script as Layer** (same day): **File → Import Script as Layer…** (or drop a `.jsonl` on the window) paints an oxide-run script in its own session and adds what it painted as a new layer named after the file. Details in [[Oxide Abstract Commands]] ("Running a script inside the app"). New `crates/oxide-commands/src/script_layer.rs` with 3 tests (several layers merge into one, export lines are skipped and write nothing, a failing line is reported with its number; a single layer stays wet; another canvas size is centered).

## 2026-10-18: Recordings as Python functions (`recordings.py`) ✅ first version

- **`python3 scripts/abstract/recordings.py swirl.jsonl`** writes `scripts/abstract/recorded/swirl.py` with a function `swirl(x, y, scale, rotation, colors)` that returns the recorded commands moved, scaled, turned and recolored, plus `reach(scale)`, `ORIGIN`, `SIZE` and `COLORS`. Canvas and file commands are left out. How to use it: [[Oxide Abstract Commands]] ("Turning a .jsonl into a Python function").
- New `commands.read_script` (the opposite of `write_script`).
- Checked end to end: a converted recording painted twice through oxide-run (as recorded, and half size, turned 90° and recolored); the render is in [[Oxide Abstract Commands]].
- 143 tests pass (132 fast + 11 `--app`; the `--app` ones weren't run this time). New `TestRecordings` (8) and a `read_script` test.
- Next: `randomizers.recording_args` / `makers.make_recording` and a conductor that uses recordings.
- **First use (same day):** Kevin converted `~/Desktop/kg.jsonl` (the letters "KG", painted on a 3600 × 3600 canvas) to `recorded/kg.py`, and `abstract2.py` now paints it last, on its own layer, scaled to fit (`RECORDING_SIZE`), placed by `pick_place`, in a random palette color. See [[Oxide Abstract2]].
- **Fixes this needed in `recordings.py`:** a converted function now starts from oxide-run's starting brush for every tool it uses (before, inside a conductor it painted with the last cluster's brush and color), and drops the layer commands before the first stroke (the recording named its first layer "Layer 1", which would have renamed the conductor's background layer). `reach` now uses the brush size each stroke is painted with. `kg.py` was regenerated.
- 147 tests pass (135 fast + 12 `--app`, all run). New: `START_BRUSHES` checked against oxide-run's real defaults (`--app`), two more `TestRecordings`, and a `TestAbstract2` test for the recording.
- **Picked colors are the defaults (same day):** a converted recording now lists `PICKED` (colors chosen while recording) and `UNPICKED` (strokes painted in the starting black without picking a color), worked out by `recordings.color_use`. New `randomizers.recording_colors(rng, module, palette_colors)` keeps picked colors and gives unpicked ones a random palette color. `abstract2.py` uses it for `kg` (unpicked: a palette color, the same per seed as before) and for Kevin's new `plant1` (13 picked colors: painted as recorded). `kg.py` and `plant1.py` regenerated. 149 tests (137 fast + 12 `--app`).
- **Fixed:** `plant1` (added to `abstract2.py` by Kevin) reused `kg`'s `x, y, scale`, so it was sized for `kg` and for seed 0 ran 1.5 px off the canvas. At Kevin's choice it now gets its own scale, place and layer ("Plant"), like `kg`. 150 tests pass (138 fast + 12 `--app`).
- **A palette for recordings (same day):** every converted function takes `palette=[hex, ...]`; each color it paints with becomes the palette color of the same lightness (`recordings.palette_swap`: both sorted dark to light, matched along that line). `plant1.py` and `kg.py` regenerated; `abstract2.py` now paints `plant1` in the painting's palette (`palette=colors`). 152 tests (140 fast + 12 `--app`). Renders in [[Oxide Abstract2]].
- **A brush for recordings (same day):** every converted function lists `BRUSHES` (the brushes picked while recording, from the app's `# brush:` lines) and takes `brush=` (a brush dict from `brushes.list_brushes()` or a name). Without it, it paints with the picked brushes exactly as set; with it, every set_brush becomes that preset at the recorded size and paint settings (`recordings.with_brush`), after the tool's starting brush. `plant1.py` (`['Bristle Flat']`) and `kg.py` (`[]`) regenerated. Kevin took `palette=colors` back out of `abstract2.py`'s `plant1` call; its comment text now matches. 156 tests (143 fast + 13 `--app`).

## 2026-10-18: `abstract2.py` paints plant1 at random places ✅

- At Kevin's request ("just print plant1 a set number of times randomly on the canvas"; he chose background + plants only, position only): `abstract2.py` now paints a background, then `plant1` `PLANT_COUNT = 12` times on one "Plants" layer, each at a random place kept fully on the canvas, all at `PLANT_SIZE = 0.3`, in its recorded colors and brush, dried after each. The shapes, clusters, `kg`, `pick_place`, `STRONG_POINT_SHARE`, `BRUSH_TUNING` and `RECORDING_SIZE` are gone from it (described under "History" in [[Oxide Abstract2]]).
- `TestAbstract2` rewritten for it (6 tests). 152 tests pass (139 fast + 13 `--app`, all run).
- **Fix: shrunk recordings looked more loaded (same day).** Kevin saw `abstract2`'s plants looked like they had more paint than `plant1.jsonl`. Checked: the converted function at full size paints byte-for-byte the same PNG as the original recording, so the settings were right (loading 0.22, length 0.45). The cause is impasto: relief height is in fixed units and lit by its pixel-to-pixel slope, so at abstract2's scale (0.11) the same height made ridges about 9× steeper (dark, shiny, heavy). `recordings.transform` now scales `thickness` with `scale` (capped at 1). Before/after renders in [[Oxide Recording Workflow]]. Still slightly different at tiny sizes: bristle hairs and dab steps can't go below half a pixel. 153 tests (140 fast + 13 `--app`).
- **Fix: `falltree1` looked thick (same day).** Kevin recorded it with a lean brush (loading 0.22) but it rendered thick in `abstract2`. Two causes: (1) his `falltree1` loop reused `plant1`'s `scale` and `reach`, and `falltree1` is much smaller (reach 349 vs 1204), so each tree was about 40 px across, where brush hairs and steps hit their half-pixel minimum and the paint piled up; it now gets its own scale and reach. (2) Scaling thickness by the scale wasn't enough: renders at 0.39× still had a glossy crown (stacked paint reaches the engine's height limit). Matched by eye, thickness now scales by the scale to the 4th power when smaller. Renders in [[Oxide Recording Workflow]]. 154 tests (141 fast + 13 `--app`).

## 2026-10-19: Fourth conductor, `abstract4.py` paints mark1 n times ✅

- At Kevin's request ("in abstract4 can you make a call for n number of times for mark1"): `abstract4.py` (it was empty) now paints a background, then `recorded/mark1.py` `MARK_COUNT = 8` times on one "Marks" layer, at random places, all at `MARK_SIZE = 0.5`, in its recorded colors and brushes, dried after each. Built like `abstract2.py`. See [[Oxide Abstract4]].
- `mark1` is long and flat, so it is kept on the canvas by its own box (from `recordings.bounds`, plus its widest brush) instead of its reach. The reach (a circle) held every mark to a band across the middle in the first render.
- `TestAbstract4` (4 tests), and `abstract4` added to `TestFileLayout`. 158 tests (145 fast pass; the 13 `--app` tests were not rerun, as nothing they cover changed). Painted `swan`, seed 7.
- **The marks use the palette (same day).** Kevin ran `--palette moss` and expected the marks in the palette, not their recorded colors. `abstract4` now calls `mark1(..., palette=colors)`: each recorded color becomes the palette color of the same lightness. Test updated; 145 fast tests pass. Moss render in [[Oxide Abstract4]] (the green parts nearly vanish into the green background).

## 2026-10-19: `shade`, a recording in one color ✅

- Kevin: "take one color from the palette, and change the lightness and darkness of that color for each color in that file." Every converted recording now takes `shade=` (one hex color): each recorded color is repainted in that color's hue and saturation, keeping its own lightness (`recordings.shade_swap`, using HLS). `recordings.color_swap` puts the three together: `palette`, then `shade` over it, then `colors` over both.
- The converter's template writes it, and the seven recordings already in `recorded/` (plant1, falltree1, kg, mark1 to mark4) were patched in place (signature, docstring, the swap line, an example), not reconverted.
- Picking the one color is the conductor's job: `shade=rng.choice(colors)`. `abstract4` uses it (below).
- 2 new tests in `TestRecordings`; 147 fast tests pass. Render in [[Oxide Recording Workflow]].
- **`abstract4` uses `shade` (same day, Kevin: "switch abstract4").** Each mark picks one random palette color (`shade=rng.choice(colors)`), named in its comment. The places for a seed changed, because the pick is a draw from `rng`. `TestAbstract4` has 5 tests; 148 fast tests pass. Render in [[Oxide Abstract4]].
- **`abstract4.py`'s header lists every command (same day).** Kevin asked for all the sample commands in the header comment: record (⏺ Record, `cargo run -p oxide-app`), check (`oxide-run`), convert (`recordings.py`, then the converted file's `--run` demo), paint (`abstract4.py` with its options), test (`test_items.py TestAbstract4`, all, `--app`), and what to change (`MARK_COUNT`, `MARK_SIZE`, `shade`/`palette`/`brush`). Every option shown was checked against the scripts' `--help`.

## 2026-10-20: The reference photo belongs to the painting ✅

- Kevin: "the reference photo should be associated with the file being worked on. I noticed when I opened a new file, the old reference photo was still there." It was one app-wide photo kept in settings.toml (see 2026-10-13).
- **Now each painting has its own photo, saved inside the `.oxide` file** as a `reference` entry: the photo's original image file, stored as-is (no re-encoding). The painting keeps it even if the photo is moved or deleted. Engine: `Document.reference: Option<Arc<Vec<u8>>>`.
- New, Open and the recent files list switch the window to that painting's photo, or to the empty "Open… a photo" state if it has none. Opening or removing a photo marks the painting unsaved (●), so "Save changes?" asks first.
- New **Remove** button in the window takes the photo off the painting.
- Whether the window is open is still remembered across launches (`reference_open`). The `reference_image` path setting is gone; old settings files still load.
- New test `reference_photo_is_saved_inside_the_painting`. Engine file tests and 28 app tests pass; the workspace builds with no warnings. Not yet checked by hand in Oxide.app.

## 2026-10-22: Oils & Acrylics properties grouped by type ✅

- Kevin: "group the controls by type. So under Oils and acrylics, group all the sliders together. Put the checkbox and the pickers at the top."
- The Properties panel for **Oils & Acrylics** and the **Knife** (they share one panel) now reads:
  1. **Choices:** paint modes (1 Paint … 5 Erase), or Spread / Scrape for the Knife; taper **Both ends / ⇄ Reverse**; **Dirty brush** (with its Clean button); Multicolor brush (still greyed out).
  2. **Sliders:** Size, Opacity, Taper, Loading, Length, Oiliness, Thickness, Impasto depth and Gloss (still greyed out), Pressure.
- Both ends / Reverse now sit above the Taper slider and stay greyed out until Taper is above 0.
- Other tools keep their old order. Code: `wet_media_properties` in `panels.rs`.
- Builds with no warnings. Not yet checked by eye in Oxide.app.

## 2026-10-23: README.md for new developers ✅

- Kevin asked for the repo's `README.md` (it was empty) to cover setup for new devs and everything a new user needs to get the app running.
- Written from [[Oxide Setup]], [[Oxide Tech Stack]], [[Oxide Architecture]], [[Oxide AI Agent Control]], [[Oxide Agent Prompts]], [[Oxide Abstract Commands]], [[Oxide Recording Workflow]] and the code (Cargo.toml files, `scripts/bundle-macos.sh`, menus).
- Covers requirements, installing Rust, running the app, building Oxide.app, a first painting, pen tablet setup, connecting Claude (MCP), `oxide-run` scripts, the Python generators, the settings folder, project layout, tests, the benchmark and editor setup. No personal paths: `<path-to-repo>` placeholders.
- Checked: `oxide-run examples/agent-study.jsonl` and `describe` work; the menu names match the app.
- Left as TODOs: **License** (no LICENSE file yet) and **Contributing**.
- `CLAUDE.md` doesn't list README.md as an exception to the docs-in-the-vault rule yet.

## 2026-10-23: Windows and Linux builds ✅ (compile only)

- Kevin: "I thought this could be built for Linux and Windows as well." Checked with `cargo check --workspace --all-targets` for `x86_64-pc-windows-msvc` and `x86_64-unknown-linux-gnu` (added both targets with rustup).
- **Windows** compiled, with 5 warnings about Mac-only helpers going unused.
- **Linux** didn't compile: eframe is used with `default-features = false`, which also turned off its X11 and Wayland support, so winit had no window system. Fixed in `crates/oxide-app/Cargo.toml` with a Linux-only `eframe` entry that turns on `x11` and `wayland` (the macOS build is unchanged).
- The warnings are fixed by putting `#[cfg(target_os = "macos")]` on the Mac-only code: `menu_installed`, `PenState::push_sample` (also on in tests), `finite_or`, `open_files::arrived`, and the unused `ctx` in `PenInput::new`.
- Now macOS, Windows and Linux all compile with no warnings; 28 app tests pass. **Not run on a real Windows or Linux machine yet**, and nothing is packaged for them.
- What's different off the Mac: no pen pressure, tilt or rotation (the pen acts as a mouse; would need a new backend in `pen.rs`), menus inside the window instead of the Mac menu bar, no opening `.oxide` files from the file manager (File → Open or drag onto the window still work). Linux file dialogs use xdg-desktop-portal (rfd), with no GTK needed.
- Settings folder (`dirs::data_dir()`): `%APPDATA%\Oxide\` on Windows, `~/.local/share/Oxide/` on Linux.
- README.md updated: per-OS install steps, a Platform support table, per-OS settings folders.

## 2026-10-25: Icon-only tool buttons ✅

- Kevin: "do we have icons we can use for these to save space?" The Tools panel showed text buttons (Oils & Acrylics, Ink, …) that took three rows. There were no icons in the app.
- Added **egui-phosphor 0.14** (Phosphor icon font, built for egui 0.36) to `oxide-app`. `theme.rs` `set_fonts` adds it with `egui_phosphor::add_to_fonts`, behind the UI font.
- The buttons now show only an icon (18 pt). Hovering shows the name and shortcut, as before. The greyed-out future tools say "Pastel (coming later)" and so on.
- Icons (`tool_icon` / `future_tool_icon` in `panels.rs`): Oils & Acrylics `PAINT_BRUSH_BROAD`, Ink `PEN_NIB`, Pencil `PENCIL_SIMPLE`, Marker `HIGHLIGHTER`, Airbrush `SPRAY_BOTTLE`, Eraser `ERASER`, Smudge `HAND_POINTING`, Knife `KNIFE`, Hatch `HASH`, Select `SELECTION`, Picker `EYEDROPPER`; future: Pastel `SCRIBBLE` (Phosphor has no crayon), Blend `DROP_HALF`, Fill `PAINT_BUCKET`.
- The license (egui-phosphor MIT, Phosphor Icons MIT) is in `THIRD-PARTY-NOTICES.md`. See [[Oxide Tech Stack]], [[Oxide UI Layout]].
- Builds with no warnings. Not yet checked by eye in Oxide.app.


## 2026-10-29: Movable panel sections ✅

- Kevin: make Tools and the tool Properties separate panels "so the user can grab and move one above the other".
- Every section in both side panels (Tools, Properties, Brush presets, Navigator, Color, Wet Media, Layers, Paper) can now be dragged by its title: up or down, or to the other side. A blue line shows the drop spot. Clicking the title still folds the section, and folding is remembered per section wherever it goes.
- The layout is saved in `settings.toml` (`panels.left` / `panels.right`); **Window → Reset Panel Layout** restores the default. The Window toggles are renamed **Left Panel** / **Right Panel**.
- The current-brush line ("Brush Bristle Flat · size 14") moved into the top of Properties.
- New `crates/oxide-app/src/panel_layout.rs` with 4 tests (reorder, move across sides, emptying a side, repairing a bad saved layout). Builds with no warnings. Not yet checked by eye in Oxide.app (this terminal can't take screenshots). See [[Oxide UI Layout]].

## 2026-10-29: Tool starting values (Settings window) ✅

- Kevin: "a settings view that will allow the user to set the starting values of a tool", so every property starts there when the app opens.
- New **Settings** window: **Oxide → Settings…** (⌘,) in the macOS menu bar; **Edit → Settings…** on Windows/Linux. It shows one tool at a time (icon row; Select and Picker have no brush so they're left out): starting Brush preset, Size, Opacity/Strength, Taper + ends, paint mode / Spread-Scrape, Loading, Length, Oiliness, Thickness, pressure → size, pressure → opacity, paper grain.
- Buttons: **Use Current** (copy the tool as it is now), **Use Now** (apply to the live tool too), **Reset** (back to built-in values).
- Saved in `settings.toml` as `[tool_starts."Ink"]` and so on (keyed by the tool's name; the shape is stored like a brush preset). Tools without an entry use `Tool::default_state()`. Written once the mouse is up, not on every slider frame.
- Startup builds `tool_states` and `brush_names` from these.
- Not included yet: Hatch's own settings (`HatchTool`), the mouse Pressure slider, Dirty brush.
- Code: `crates/oxide-app/src/app/settings_window.rs`, `ToolStart` in `settings.rs` (2 new tests: round trip/reset, and every tool's built-in state survives the save format). 34 app tests pass, no warnings. Not yet checked by eye in Oxide.app. See [[Oxide Shared Brush Settings]].

## 2026-10-29: Quick section (per-tool custom panel) ✅

- Kevin: "I really dislike scrolling up and down for items in the panel… let the user build a custom panel", and when painting: "the few tool properties that I use, but I also want the color palette, and the dry button".
- New **Quick** section (below Tools): the controls picked for the current tool, from tool properties, Color and Wet Media. **✎ Edit** (in the section's title bar) opens an editor (drag to reorder, ✕ to remove, + to add, Reset). Saved per tool in `settings.toml` (`quick_items`). Details and defaults in [[Oxide UI Layout]].
- To share code, Properties, Color and Wet Media were split into small pieces that both the full sections and Quick use (and the Settings window now uses the same sliders and Brush drop-down).
- Section folding is now remembered between runs. Properties and Brush presets start folded for new layouts and for settings saved before this change. An existing saved layout gets Quick inserted just below Tools.
- 38 app tests pass (new: Quick defaults fit their tools, quick items round trip, repair placement, fold memory). No warnings. Not yet checked by eye in Oxide.app.
- Note: the test copy and the installed copy share `settings.toml`; an older installed Oxide that saves settings would drop the new fields (panels, tool_starts, quick_items).
- Follow-up: Kevin: "I thought this was user customizable." The way in was a small, frameless "✎ Customize" link below the items, easy to miss. Moved to a real **✎ Edit** button in the Quick title bar (toggles to **Done**); the empty list says to click Edit.

## Flat paint (2026-11-06)
Kevin wanted to block in areas without the paint building up. A test showed Thickness 0 already adds no height or color over 12 passes, but it doesn't flatten thick paint that's already there (dried impasto shows through). Added a **Flat paint** toggle for the wet media:
- Engine: `Brush::flat`. Fresh paint gets no height (`build` 0, stamped and bristle brushes), and the new `ReliefDab::level` sinks wet *and dried* relief under the dab by the dab's strength. Only flat paint touches dried relief.
- `ToolState::flat`, saved in the tool's starting values (`ToolStart`, `#[serde(default)]`); `set_brush flat: true` for scripts/MCP, shown in `info`, recorded by the recorder.
- UI: a **Flat paint** checkbox (`flat_checkbox`) at the top of the wet-media Properties, first in the tool's Settings, and above the slider in the Quick "Thickness / Flat paint" item. The Thickness slider greys out while it's on.
- Test: `flat_paint_never_builds_up_and_levels_thick_paint` (bare canvas, wet thick paint, dried thick paint, bristle brush).
User guide: [[Oxide Oils & Acrylics Tool]] → Laying flat color.

## Taper ends placement (2026-11-06)
Kevin found **Both ends** confusing on Oils & Acrylics: it sat in the choices at the top, far from Taper, and was always visible (greyed at Taper 0). Now `taper_controls` shows Both ends / Reverse right under the Taper slider, and only once Taper is above 0, for Oils & Acrylics, the Knife, the other painting tools, Settings, Quick and Brush Creator. Hatch keeps them at the top next to its kind, greyed at 0 (the ends also move Break up there). They're drawn in a bordered box (`ui.group`) so Taper and its ends read as one setting. **⇄ Reverse** is Hatch only now (`taper_ends_controls(.., reverse)`): Kevin found it made no sense for Oils & Acrylics. Elsewhere Both ends off = the stroke tapers where it ends.

## Mixing palette always flat (2026-11-06)
The Mixing Palette borrowed the Oils & Acrylics brush, Thickness included, so puddles piled up as Kevin worked them. Its brush now always has `flat = true` (`mixing_palette.rs`), whatever the Oils settings: no thickness, and paint already thick on a saved palette levels out where you work it.


## Length removed: the brush never runs out, strokes taper instead (2026-11-14)
Kevin found an Oils stroke ran out partway (it broke up into thin hair lines and faded), when it should stay even to the end. "Although this is probably true to life it's inconvenient." First the default Length went to 1 for every tool; then Kevin asked to get rid of Length altogether and have strokes taper at the start and end instead.
- **Engine:** `Brush::length` and the per-dab drain are gone. `WetPaint.amount` stays at the brush's Loading for the whole stroke (`initial` was dropped); a brush with no paint (smudge, Blend mode, a scraping knife) still only moves paint. Bristle hairs no longer dry out one by one (`Bristle::drain` removed).
- **Taper fits the stroke:** `Brush::taper_fit` + `end_taper` in `stroke.rs`. A stroke shorter than the taper still has all its dabs held back at pen-up, so they get a taper fitted to its real length: a tap paints a full dab (it used to be a 0.5 px speck with any taper) and a short stroke swells to a body. A start-only taper now holds dabs back too. Long strokes are unchanged.
- **Oils default:** Taper 0.2 on both ends, Lift-off 0 (lift-off fades and breaks up the end, which looked like running out). `recordings.START_BRUSHES["oils"]` matches.
- **Removed everywhere:** the Length slider (Properties, Settings → Tools), the Quick item, `ToolState`/`ToolStart.length`, `set_brush length`, `info`, the recorder, the MCP tool text, and the Python scripts (`PAINT_SETTINGS`, `PAINT_RANGES`, `PAINT_DEFAULTS`, START_BRUSHES and the `'length'` entries in `recorded/*.py`). Old scripts that still send `length` are accepted and ignored. **Seeds give different abstract paintings** than before (one fewer random draw per paint setting set).
- **Old settings still load:** saved Quick lists skip items this version doesn't have (`known_quick_items`), and a saved `length` in a tool start is ignored. Without this an old `"Length"` Quick item would have reset all settings.
- Kevin's saved Oils start (Settings → Tools, `settings.toml`) had Taper 0.02 and Lift-off 0.6, which override the defaults; updated by hand at his request to Taper 0.2, Lift-off 0, and its `length` line removed (Loading 0.11 and the rest left as they were).
- Tests: 120 engine (new `taper_fits_short_strokes_and_taps`, `paint_never_runs_out` replaces `low_loading_runs_dry`; `oily_brush_picks_up_color_and_stays_dirty` now uses Loading 0.6, since a full brush cleans itself faster), 43 commands, 39 app (new `old_settings_with_removed_items_still_load`). Clippy clean. Python: 3 `TestAbstract4` failures, the same as on the last commit (not from this change).

## Rough ends (2026-11-14)
Kevin liked the tapered, even strokes but wanted "some breaking up of the stroke at the beginning and end", like splayed bristle ends. New setting **Rough ends** (`Brush::rough_ends`, `BrushShape`/`BrushPreset.rough_ends`, `set_brush rough_ends`, in `info`, recorded): in the taper zones the brush paints drier toward each point (`rough_end_dryness` in `stroke.rs`, the same dryness lift-off uses); bristle brushes get fewer hairs touching. Oils & Acrylics starts at 0.6; every other tool 0.
- UI: a **Rough ends** slider in the Taper box, under Both ends, once Taper is above 0 (Properties, Settings → Tools, Quick, Brush Creator). Not on Hatch (its lines have Break up).
- Fix that made it show: `DabTexture::pattern_radius`. The streak pattern was scaled to each dab's radius, so as the taper shrank the dabs the gaps moved and the overlapping dabs filled them in. It's now laid out for the stroke's full-size radius (this also makes lift-off streakier).
- Tuned from test renders at 0, 0.5, 0.75 and 1 (sqrt curve was too short; `^0.3` carries it further in).
- `recordings.START_BRUSHES` has `rough_ends` (oils 0.6). Python: the same 3 old `TestAbstract4` failures.
- Tests: new `rough_ends_break_up_the_tapered_ends_only` (gaps at the ends, none in the middle); `multicolor_brush` now samples the stroke's middle (x 40 was in the rough start). 121 engine, 43 commands, 39 app. Clippy clean. Built and installed to `~/Applications`.
- Kevin's saved Oils start (`settings.toml`) set to `rough_ends = 0.6` by hand after he quit Oxide.

## Loading sets how solid a stroke is (2026-11-14)
Kevin sent reference screenshots at Loading 15 / 65 / 84: Loading sets how much paint is on the brush (faint, streaky glaze at 15; solid at 84). A test render of ours at 0.15 / 0.65 / 0.84 / 1 showed all four nearly opaque: wet dabs stacked *over* each other, so overlap piled any loading up to solid. Changed wet paint to build up to the loading instead (details in [[Oxide Brush Engine]] → "Loading = how solid the stroke is"): `DabStyle::flow`, `Brush::spacing_share`, `loaded_cover`, `loading_dryness`, full-strength taps (`Stroke::placed`). Tuned from renders: a first try with a per-dab share left strokes narrow (the soft rim never filled in), fixed by letting any well-covered pixel build up fully.
- Tests: new `loading_sets_how_solid_the_stroke_is_whatever_the_spacing` (0.15 glaze < 0.4, 1 solid, 0.5 in between, spacing 0.02 vs 0.1 within 0.08, a tap matches the stroke). The first version broke `thick_paint_casts_a_shadow_away_from_the_light` (a tap painted almost nothing) and `every_raster_format_round_trips` (holding a dab back for dry brushes broke callers that skip `finish`; now only wet brushes hold one back). 122 engine, 43 commands, 39 app. Clippy clean. Python: the same 3 old `TestAbstract4` failures.
- Kevin's saved Oils start had Loading 0.11 (nearly solid before, a faint glaze now); set to 0.85 in `settings.toml` at his request.
- Built and installed to `~/Applications/Oxide.app`.

## Full loading covers wet paint solidly (2026-11-14)
Kevin: with Loading and Opacity at 1 (Paint & Mix, Flat paint, oiliness 0.03), yellow over wet blue came out green across the overlap, and light strokes were see-through. Cause: the build-up from "Loading sets how solid a stroke is" lays every dab down as a thin layer, and pigment (Kubelka-Munk) mixing ran on each layer, so the strong blue tinted the yellow; under a light touch his Opacity pressure (0.43) and Paint & Mix's lighter fresh paint left ~10% blue in, which reads as green.
- `DabStyle::flow` is now `Option<Flow { share, firm }>`. `firm` = the brush's set opacity × `loaded_cover` (before pen pressure). From firm 0.85 to 1 the dab strength blends (eased, k²) from the build-up to the old `coverage × opacity`, so a fully loaded brush covers dab by dab and wet paint underneath doesn't mix into it. Lower loading still glazes as before.
- Paint & Mix fresh paint is `0.8 + 0.2 × pressure` (was `0.4 + 0.6 ×`), so a light touch still lays most of the paint; it still mixes more (oiliness rises as pressure drops).
- Renders: yellow over blue at pressure 1 / 0.75 / 0.6 all stay yellow with only a thin mixed seam at the soft edge; the loading 0.15 → 1 glaze test is unchanged.
- Test: `a_fully_loaded_brush_covers_wet_paint_at_any_pressure` (fails with the old blend: r 0.59, b 0.13; passes now). 123 engine, 43 commands, 39 app. Clippy clean.
- Built and installed to `~/Applications/Oxide.app`.

## Rough ends without a taper (2026-11-14)
Kevin: "you can have rough ends without a taper. not sure why that restriction is there." There was no good reason: the roughness came from how far the taper had shrunk each dab, so with Taper 0 it was always 0.
- Rough ends now has its own end zone: `Brush::ends_length()` = the taper's length when Taper is on (same look as before), otherwise `min(6 × radius, 120)` px. `Brush::end_closeness(from_start, from_end, total)` is 1 at the end point and fades out over the zone (`(1 − t)^0.6`, the same shape the taper gave), fitted to strokes shorter than the zone. `PendingDab.rough` carries it; the end is applied at pen-up (`end_rough`), like the taper. `rough_end_dryness(brush, closeness)` = `rough_ends × closeness`.
- The held-back end (`end_dabs`, was `taper_dabs`) uses `ends_length`, so rough ends without a taper hold back the end too; the preview's extra cursor dab only shows when there's no end zone.
- Taper ends (Both ends / one end) also picks which ends are rough.
- UI: the **Rough ends** slider is always in the Taper box; Both ends shows once Taper or Rough ends is above 0.
- Docs in code: `Brush::rough_ends`, `set_brush` arg, `BrushShape`, and DESCRIBE (also fixed "oils start at 0.5" → 0.6).
- Render: ![oxide-rough-ends-no-taper](Attachments/oxide-rough-ends-no-taper.png) (rows: plain; Taper 0 Rough 0.6; Taper 0 Rough 1; Taper 0.2 Rough 0.6.)
- Test: new `rough_ends_work_without_a_taper` (gaps at the ends, none in the middle, full width near the end). 124 engine, 43 commands, 39 app. Clippy clean.
- Built and installed to `~/Applications/Oxide.app`.

## Oils Thickness rescaled (2026-11-15)
Kevin: at Thickness 0.13 the oil brush marks were already plenty ("the thickness is way too much ... 0.13 ... is probably the max"). The slider fed `Brush::impasto` directly (relief target = `impasto × √coverage`), so most of its range was far too thick for oils.
- `tools::OIL_THICKNESS_MAX = 0.13`: for Oils & Acrylics, `brush.impasto = thickness × 0.13`, so Thickness 1 = the old 0.13. The Palette Knife keeps the full scale (it's meant to lay paint on thick). Applies everywhere the tool state builds the brush: the app, `set_brush thickness`, recordings and the abstract scripts (their oils come out about 7× flatter than before).
- Kevin's saved Oils start (`settings.toml`) still says thickness 0.2, now a light 0.026 build; not changed.
- Render: ![oxide-oil-thickness-rescaled](Attachments/oxide-oil-thickness-rescaled.png) (Thickness 0.25 / 0.5 / 1 over flat paint).
- 43 commands, 39 app tests pass; clippy clean.


## Placeholder Impasto depth / Gloss sliders removed (2026-11-15)
Kevin asked why Impasto depth and Gloss were greyed out in the Oils & Acrylics Properties. They were disabled placeholders from before impasto existed ("coming with impasto (milestone 6)"), never wired up. Removed from `panels.rs`. The working controls are in the Paper panel (Impasto depth, Gloss, Shadows, light) and per-layer impasto depth; the brush's own is Thickness. Clippy clean. Not built yet (Oxide running from `target/release`).

## Layer masks taken out of the app (2026-11-15)
Kevin didn't like layer masks: "Please remove that feature and maybe I'll bring it back later." Removed everywhere he or an agent would use them; kept the engine and command layer so it's easy to bring back and old files still work.
- **Removed:** Layers panel mask block (Add mask / Add mask from selection, On, Paint on mask, Apply, Delete); Layer menu items (Add Mask, Paint on Mask, Mask On, Apply Mask, Delete Mask); the app's `Command::AddMask/ToggleMaskPainting/ToggleMask/ApplyMask/DeleteMask`, `editing_mask`, `mask_last`, `mask_painting()`, painting on the mask in `canvas_view.rs` and its "Painting on the layer mask" banner, recording of those commands (`recording.rs`), the hatch check for mask editing; the `mask` MCP tool; the DESCRIBE line about masks; "mask" from the stroke `target` doc.
- **Kept (to bring it back, re-add the UI):** `document/masks.rs` (`add_mask`, `mask_dab`/`mask_line`, `apply_mask`, …), `LayerMask` in the document, file format and PSD export, compositing, undo; `Command::Mask` and stroke `target: "mask"` in `oxide-commands` (oxide-run and old recordings still replay them) and its test `selections_and_masks`. A painting saved with a mask still opens and shows it masked, but the mask can't be edited in the app now.
- 124 engine, 43 commands, 39 app tests pass; clippy clean. Not built yet (Oxide running from `target/release`).


## MIT license (2026-11-15)
Kevin is open-sourcing Oxide (with a Ko-fi page for donations). Added `LICENSE` (MIT, Copyright (c) 2026 Kevin Gaddy) at the repo root, `license = "MIT"` in all four crates' `Cargo.toml`, and filled in the README's License section (was a TODO suggesting "MIT OR Apache-2.0"; Kevin chose MIT). `THIRD-PARTY-NOTICES.md` unchanged (spectral.js MIT, Phosphor icons).
- Dependency licenses checked with `cargo metadata`: all permissive (MIT / Apache-2.0 / Zlib / BSD / ISC / BSL / Unicode / OFL for the egui font), or dual-licensed with a permissive option; one MPL-2.0 crate (file-level copyleft, fine to use unmodified). Nothing GPL-only.
- Not committed (Kevin does git).

## Ko-fi donations link (2026-11-15)
Kevin's Ko-fi page: https://ko-fi.com/kevingaddy. Added to the repo: the official Ko-fi badge under the README title, a **Support** section before License, and `.github/FUNDING.yml` (`ko_fi: kevingaddy`) so GitHub shows a Sponsor button. Also dropped "masks" from the README's Layers feature line (masks were taken out of the app today). Not committed.

## README screenshots (2026-11-15)
Kevin's four screenshots (paprika painting with layers, the canvas rotated −40°, wet oil strokes with flat/filbert/knife, the Mixing Palette) added to the repo as `assets/screenshots/{paprika,paprika-rotated,brush-strokes,mixing-palette}.jpg`: JPEG 85, the three full-window ones resized to 1600 px wide (3–5 MB PNGs → 230–390 KB each). README: `paprika.jpg` as the hero under the intro, and a **Screenshots** table (with captions) after Features. Not committed.

## Repo scrubbed of laptop-specific paths (2026-11-15)
Before open-sourcing, Kevin asked to make sure nothing is tied to his laptop. The Rust code had no hardcoded paths (settings, palettes, etc. use the OS's standard folders). Fixed:
- `scripts/abstract/recorded/*.py` (7 files) had an absolute `…/Oxide/scripts/abstract` path in `sys.path`; removed (the relative parent folder already finds `recordings.py`). The generator (`recordings.to_python`) now only adds the absolute path when a recording is converted *outside* `scripts/abstract/recorded`.
- `abstract4.py` docstring: dropped the absolute repo path.
- Root `abstract4-basket-794611.jsonl` / `abstract4-slates-923775.jsonl`: export/save paths made relative (stray generator output; candidates to delete).
- `CLAUDE.md` (had the vault path) renamed to `CLAUDE.local.md` and gitignored; Claude Code still loads it.
- `.gitignore`: `__pycache__/`, `*.pyc` (28 tracked `.pyc` files contain absolute paths; Kevin to run `git rm -r --cached` on the two `__pycache__` folders), `CLAUDE.local.md`.
- Left as is (intentional, not laptop-tied): Ko-fi `kevingaddy` links, `FUNDING.yml`, the bundle id `com.kevingaddy.oxide`.
- Note: GitHub username is **kgaddy** (remote `github.com/kgaddy/Oxide`), not kevingaddy.
- Older commits still contain the paths (git history); only matters if he wants a clean history.

## Quick editor Remove button; missing-glyph icons fixed (2026-11-16)
In the Quick section's editor (✎ Edit), each item's take-out button was `✕`, which the UI font doesn't have, so it drew as an empty box. It's now a **Remove** text button (`app/quick.rs`). Same problem on the Color section's `⇄ Swap` and the palette's `⇄ Reverse`: both now use the Phosphor `ARROWS_LEFT_RIGHT` icon (`app/panels.rs`). Built; needs `scripts/bundle-macos.sh --install` after quitting Oxide.

## Docs moved to the GitHub wiki; wiki organized (2026-11-16)
All Oxide documentation now lives in this GitHub wiki (`github.com/kgaddy/Oxide.wiki`) instead of an Obsidian vault, written in GitHub wiki style: hyphenated page files, no frontmatter or H1, `[[text|Page]]` links, images in `Attachments/`. The rule is in the repo's (gitignored) `CLAUDE.local.md`.
- **Organized:** `Home.md` is now a real landing page grouped into *Using Oxide* (tools, workspace), *AI agents and scripting*, *Developing Oxide* and *Project notes*; every page is linked from it. Added `_Sidebar.md` (the same groups, short names) and `_Footer.md` (repo, MIT, Ko-fi).
- **Personal paths removed:** machine-specific paths replaced with generic ones (`path/to/Oxide`, `/path/to/Oxide/target/release/oxide-mcp`, `~/Desktop/...`) in Setup, AI Agent Control, Agent Prompts, Recording Workflow, Abstract Commands, Development Plan and Progress.
- **Fixed:** two links to a section of Brush Engine (wiki links can't hold `#anchors`; now plain Markdown links), and links to a non-existent "Paint Project Studio" page (now plain text). One page lost its leftover `# Title` line.
- **Removed (2026-11-16, Kevin's call, since the wiki is public):** the internal planning pages *Oxide Release & Pricing*, *Oxide Name Ideas* and a feature-comparison page. Links to them were taken out of Home, the sidebar, Feature List, Development Plan, Agent Prompts and Progress.
- **Competitor name removed everywhere (2026-11-16, Kevin: "i dont want their name in at all"):** every mention of the painting app Oxide was first modeled on, its maker and its product-specific feature names, about 110 in the wiki, was reworded neutrally (e.g. "as in X" dropped, "X's Mixing Palette" → "A Mixing Palette", the UI Layout's workspace tables now say "Panel", Vision describes "natural-media painting apps"). The clean-room rule stays, now worded as "never copies another app's…". Also removed from 5 code comments in the repo (`oxide-commands/src/tools.rs`, `oxide-engine/src/stroke.rs`). Keep it out of new docs and code too.
- **History rewritten (2026-11-16):** at Kevin's request, both the code repo and this wiki had their git history rewritten with `git filter-repo --replace-text` so no old commit names the other app either (and the removed comparison page is gone from history). The current files were unchanged by the rewrite. Backups of the old history: `history-backup-2026-11-16/` next to the repo folder. Needs a force push of `main`, the `0.0.1` tag and the wiki's `master`.

## Import `.reb` paintings (2026-11-18)
Oxide can now open `.reb` files (a layered zip format from another natural-media app) as a new, unsaved painting. See [[Oxide Importing REB Paintings]] for the format and what carries over.
- **Code:** `crates/oxide-commands/src/reb.rs` (`is_reb`, `load_reb`, `read_reb`). It reads `artwork.xml` with a small attribute scanner, decodes the layer PNGs with the `png` crate (including the `offset` text chunk for cropped layers), and decodes the `ZERO` / `BBOX` / `UCHA` / `UI_2` grids in the `.dat` files. `oxide-commands` now depends on `zip`, at the same version as the engine.
- **Wired in:** File → Open offers `.oxide` and `.reb`. Dropping a `.reb` or opening it from Finder also works (`app/files.rs`: `import_reb`, with no file path so Save asks for a new `.oxide`). The session `open` command and the MCP `open` tool accept `.reb` too, and the MCP description and `DESCRIBE` text say so.
- **Best guesses:** `_flow.dat` is wetness (0–255). Each pixel is split into wet paint over dry paint so it looks the same. `_structure.dat` is thickness, multiplied by `RELIEF_SCALE` = 1/1000 to get relief. At 1/200 a real painting looked like heavy impasto; 1/1000 looks close to the original's thumbnail.
- **Checked:** two unit tests (offsets, layer settings, wetness split, thickness, paper). A real 1654×2339, 5-layer painting imports in about 2 s (release build), and its export matches the original's thumbnail in color and placement.
- **Not imported:** the deckled border, stencils, guides, the paper texture tile, and the `masked` layer flag (probably clipping).
- **Thickness retuned (2026-11-18):** Kevin compared Oxide with a screenshot from the source app, and the thickness still looked wrong. The original has soft paper grain and no ridges; Oxide showed a hard embossed outline on every stroke. The thickness map stores each stroke as a flat-topped step, and Oxide's lighting turns those steps into edges. The importer now smooths the map first (`RELIEF_BLUR` = 3, three box-blur passes) and uses `RELIEF_SCALE` = 1/5000. Test renders of a sky crop: 1/1000 embossed every edge; 1/1000 with radius 6 left soft bumps; 1/2500 with radius 4 partly filled the paper grain; 1/5000 with radius 3 matched the reference. Added a smoothing test. Import now takes about 2.6 s.

## In-app help from the wiki (2026-11-18)
Kevin asked for a better Help, built from the wiki's *Using Oxide* pages, without risking the wiki on GitHub. **Help → Oxide Help** now shows those pages inside the app: a contents list taken from Home's *Using Oxide* section, links between pages, Back, search, and an Online button. Each panel section has a **?** that opens the matching page. The Help menu also has *Tool* Help and Oxide Wiki Online. Details: [[Oxide UI Layout]] (Help).
- **Read only:** `scripts/bundle-macos.sh` copies the wiki's pages into `Oxide.app/Contents/Resources/help/`. That folder is build output (about 560 KB), and the wiki clone's `git status` stayed clean. Wiki links are rewritten in memory.
- **Code:** `crates/oxide-app/src/app/help.rs`. New dependencies: `egui_commonmark` 0.25 (0.26 needs egui 0.37) and `egui_extras` 0.36 (image loading for pictures in pages). Five unit tests: the contents parse, link rewriting, images, search order, and tool page names.
- **Not checked by eye yet:** the window's look in the running app.
- **Next:** the short tool pages (Ink, Pencil, Marker, Airbrush, Eraser, Picker, Select) need more detail to make good help.
- **Wide tables fixed (2026-11-18):** Kevin saw table rows run off the right edge of the help window (the Hatch page's settings table). The viewer's table cells never wrap, so `tables_to_lists` in `help.rs` turns each table into a wrapping list as the page loads. One new test.
- **HTML picture tables (2026-11-18):** the Hatch page's two screenshots (an HTML table with GitHub-hosted images) showed as raw tags. `html_pictures` in `help.rs` now turns each into a caption with an online link. Showing them in the page would need the viewer's `fetch` feature (internet access), or the images saved in `Attachments/`. One new test.

## Easier-to-find Dry / Rewet buttons (2026-11-19)
Kevin had to hunt for the **Dry layer**, **Dry all** and **Rewet** buttons. They are now larger (30 px tall, bold 14 pt text) and filled: Dry layer is a yellow orange and Dry all a darker yellow orange, and Rewet the complementary blue, all with white text and extra side padding (14 px). Dry layer and Dry all show a Phosphor hair-dryer icon, Rewet a shower icon. The colors are fixed, not taken from the theme. They change in both places they appear: the Wet media section and the Quick panel's Dry item. Code: `dry_buttons` in `crates/oxide-app/src/app/panels.rs`.
- **Not checked by eye yet:** the look in the running app, especially on the Porcelain (light) theme.

### Dry all button removed from the panel (2026-11-19)
Kevin expects people to work one layer at a time, so the panel and Quick panel now show only **Dry layer** (hair-dryer icon, yellow orange) and **Rewet** (shower icon, blue). **Dry all** is no longer a button there. It still exists as **Layer → Dry All Layers** (⇧⌘D) and as the `dry` command's all-layers behavior in scripts and the MCP tool; only the panel button was removed. Code: `dry_buttons` in `crates/oxide-app/src/app/panels.rs`.
- **Spacing (2026-11-19):** Kevin found the buttons tight against the sliders above and below them in the Quick panel, so `dry_buttons` adds 6 px of space before and after the row.

## 2026-11-19: Classic color picker ✅

- **Settings → Color picker** switches between **Wheel** (hue ring with a square inside) and **Classic** (a wide saturation/brightness square with gradient **Hue**, **Saturation** and **Brightness** sliders underneath). The choice is remembered and applies to the Color panel and the Quick panel's color wheel item. The Classic hue slider follows the RYB/HSV switch.
- **Code:** `classic_picker` and a small `gradient_slider` in `color_wheel.rs`; setting `color_style` (`ColorStyle::Wheel | Classic`) in `settings.rs`; `OxideApp::wheel` picks the layout.

## 2026-11-19: Pen backends for Windows and Linux ✅ (compile only)

- Kevin asked why the pen was only a mouse off the Mac: no code, not a platform limit. `pen.rs` had the macOS listener only.
- **Windows:** the window is subclassed (`SetWindowSubclass`) to see `WM_POINTERUPDATE/DOWN/UP/LEAVE` first. For pen pointers it reads `GetPointerPenInfo`: pressure (0-1024 → 0..1), tilt (±90° → ±1), rotation (degrees). Every message is passed on unchanged, so the pen still moves the cursor as before.
- **Linux (Wayland):** `octotablet` reads the compositor's tablet protocol. It is polled once a frame (`PenInput::pump`); pressure only counts between its Down and Up events; tilt radians → ±1, roll → degrees. **X11 is not covered** (octotablet has no X11 backend), so a pen there is still a mouse.
- Both feed the same `PenState` as macOS, so the pen meter, Soft curve and tilt options in Pen settings work unchanged. `PenInput::new` now takes eframe's creation context (it needs the window handle).
- All three targets compile with no warnings. **Not run on a Windows or Linux machine**: the tilt direction may need **Invert tilt** in Pen settings, and an XP-Pen-style driver must expose Windows Ink for pressure to arrive.

## 2026-11-20: Procreate brush import (.brush, .brushset) ✅

- Kevin wanted to bring in Photoshop and Procreate brushes. Photoshop **.abr** already worked; **Procreate** was new.
- **What comes across:** the brush's **tip shape** (its `Shape.png`) and its **name**. A **.brushset** gives one tip per brush, in the pack's own order. Each becomes a preset in a group named after the file ("Imported: <file>"), same as .abr. Procreate's dynamics (pressure curves, spacing, jitter, taper) and its **grain texture** are **not** imported: the tip is a stamp, so you tune size, spacing and jitter in the Brush Creator.
- **Where:** Brush Creator → Shape & Grain → **Import tips…**, drag a file onto the window, or the `import_tip` command / MCP tool.
- **How it reads:** both are zip files. Each folder with a `Shape.png` is a brush; the name comes from the brush's settings archive (a binary plist); the pack order from `brushset.plist`. If a name can't be read it falls back to the file name plus a number. Unpacked files are capped at 128 MB.
- **Real Photoshop file, finally:** a real **.abr** pack (15 sampled tips, file version 10) loaded and read correctly, so the ABR reader is no longer only tested with files built by the tests. The reader now follows each sample's own id length instead of assuming a 36-character id.
- **Code:** `tip_import::parse_procreate` and `procreate_name`; new `plist` dependency in `oxide-commands`. Two new tests (a lone brush, and a set in its own order). **Tests: 48 in commands.**

## 2026-11-20: Brush names, spacing and jitter from Photoshop and Procreate files ✅

Follow-up to the Procreate import above: imported brushes now carry the settings their file gave them, not just the tip.

- **Photoshop (.abr):** a pack's `desc` section lists each brush (name, spacing, roundness, angle, and its dynamics) and links to the tip by id. Tips now get their **real names**; bare names like "1", "2" (common in packs) still fall back to "<file> 1", "<file> 2". **Spacing, roundness and angle** are applied. **Angle jitter, size jitter and scatter** are applied when the brush has Tip Dynamics / Scatter switched on (scatter is a share of the diameter in Photoshop, of the radius here, so it is doubled). A brush with no dynamics gets **no** jitter, instead of the texture-tip default (full random rotation), so a plain Photoshop brush behaves like it did there. Checked against the real Free Wet Ink pack: 25% spacing, round, no dynamics, read correctly.
- **Procreate:** spacing, position jitter (as scatter) and rotation randomness are read from the brush's settings archive. **The key names are best guesses** (`plotSpacing`, `plotJitter`, `shapeRandomise`): no Procreate file was on this Mac and no public source lists them. A missing or wrong key is skipped, so the worst case is the old defaults (spacing 0.25, random rotation). The first real `.brush` will show whether they match. Not read at all: size/opacity jitter, pressure curves and the grain texture.
- **Where the settings land:** each imported brush's preset, and the current brush (the first imported tip), including via the `import_tip` command. Settings a file doesn't give stay as they were.
- **Photoshop key names** for tip dynamics (`szVr`, `angleDynamics`, `scatterDynamics`, each with `jitter`) are also from memory; the real pack had dynamics switched off, so only the spacing/roundness/angle path is proven on a real file. A synthetic test covers the dynamics path.
- **Code:** `TipSettings` (with `apply`) and a small Photoshop descriptor reader (`ps_descriptor`, `abr_presets`) in `tip_import.rs`; `import_tips` now returns each tip with its settings. **Tests: 49 in commands.**

## 2026-11-20: File → Import Brushes menu item ✅

- Kevin searched the macOS Help menu for "import" and found nothing about brushes: that search only lists **menu items** (plus Apple's own help), and importing tips lived only inside the Brush Creator. Added **File → Import Brushes (Photoshop, Procreate)…**, which opens the same file picker as Brush Creator → Import tips…, so it now turns up in that search for "import", "brush", "Photoshop" and "Procreate".
- The written help is separate: **Help → Oxide Help** has its own search box and the page [[Oxide Importing Brushes]].
- The bundle script now also lists `.brush` and `.brushset` as file types Oxide can open (Finder → Open With).

## 2026-11-20: Import dialog shows brush files only ✅

- Kevin found the import window confusing: it listed everything in Downloads that Oxide could read, including every PNG/JPEG, which buried the one brush file. Now **Import brushes…** (and File → Import Brushes) shows only `.abr`, `.brush`, `.brushset`, `.gbr` and `.gih`, with a title saying so. Using a picture as a tip has its own button, **Picture as tip…**, with a pictures-only window. Both still start in Downloads, then remember the last folder.
- Dropping files on the window is unchanged.

- **Menu label** is now plain **File → Import Brushes…** (under Import Script as Layer). After an import the message says the brushes were added as presets and can be edited in the Brush Creator. Brushes import as they are; nothing is asked first.

## 2026-11-20: New group from the Move to group menu ✅

- Right-click one of your brushes (imported ones count) → **Move to group** now ends with a **New group…** button. It opens a small dialog: type a name, press Enter or **Create**, and the brush moves into a new group of that name. (A first version had the name box inside the menu, but clicking in it closed the menu, so it became a dialog.) Before, the menu only listed existing groups and said to name a new one when saving in the Brush Creator.
- Only your own brushes have the menu; the built-in ones can't be moved.

## 2026-11-21: Ready for contributors ✅

Kevin wants to promote Oxide and get help with pull requests, so the repo now has the usual front door:

- **README → Contributing** (was a TODO) and a new **CONTRIBUTING.md**: build and run, the checks to pass (`cargo fmt`, `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`), where things live, open an issue before a big change, and the licensing note (no code or assets copied from other apps).
- **Continuous integration** (`.github/workflows/ci.yml`): build and test on **macOS, Windows and Linux** for every push to main and every pull request, plus a clippy job. `fail-fast` is off so one platform's failure doesn't hide the others. Windows and Linux have never run on a real machine, so the **first run may be red there**: that is real news, not a CI mistake.
- **Issue forms:** bug report, feature request, and **Tested on Windows or Linux** (a checklist of what worked). Plus a pull request template.
- **rustfmt:** first left unenforced (the code didn't match its defaults); a few hours later Kevin chose to format everything once, so CI now checks it. See the next entry.
- **Clippy** was clean except one warning in the Procreate import code, fixed so the clippy job passes.
- **Minimum Rust is 1.88**, not 1.85 as the README said: the code uses `if let ... && ...` chains.
- **Known, not fixed:** 3 Python tests in `scripts/abstract/test_items.py` (the Abstract4 mark tests) already failed before this work, so the Python tests are left out of CI for now.
- **Not done:** GitHub-side settings (labels such as `good first issue`, `help wanted` and `platform-testing`, a description and topics, a first release) are set on github.com, not in the repo.

## 2026-11-21: rustfmt on everything ✅

- Kevin chose to format the whole project once. New **`rustfmt.toml`** (`max_width = 160`, `use_small_heuristics = "Max"`): of the settings tried, the one that changed the fewest lines (about 1,500 of them; it touched 54 files), because the code was already written with long lines and short calls kept on one line.
- `cargo fmt` now reports nothing. Clippy and all tests still pass; only layout changed.
- **CI** now runs `cargo fmt --all --check` (with clippy, in one "Format and clippy" job), so unformatted code fails the pull request. **CONTRIBUTING.md**, the README's Contributing section and the pull request template now say to run `cargo fmt` first. This replaces the earlier "rustfmt isn't enforced" note.
- **For `git blame`:** `.git-blame-ignore-revs` is set up. After the formatting commit, add its full hash to that file so blame skips the commit (GitHub reads the file automatically; locally run `git config blame.ignoreRevsFile .git-blame-ignore-revs`).

## 2026-11-21: Downloads and release workflow ✅

- **README → Download** section: links to the Releases page, a table of the macOS, Windows and Linux files (Windows and Linux marked *untested*), and the macOS first-launch steps (right-click → Open, or `xattr -dr com.apple.quarantine`) because the app isn't signed with a Developer ID.
- **`.github/workflows/release.yml`:** pushing a tag like `v0.1.0` creates a GitHub Release (pre-release while the version starts with 0.) and builds the three downloads in parallel, each with a `.sha256`. A step first checks that the tag matches the version in `crates/oxide-app/Cargo.toml`. The macOS build runs `bundle-macos.sh` and bundles the wiki as the in-app help (falls back to the online wiki if the wiki can't be fetched). `fail-fast` doesn't apply: one platform failing doesn't stop the others uploading.
- **`.github/release-notes.md`** is the template for the top of every release (platform status, the Gatekeeper steps, a call for Windows/Linux reports).
- **Not tested:** the workflow itself has only been checked as valid YAML; it first runs when a tag is pushed, so the first release may need a fix or two. Steps for making a release are in [[Oxide Releasing]] (moved out of Setup, which is for people building the app).
- **Limits:** the macOS build is Apple Silicon only; no Developer ID signing or notarization; no `.dmg`, Windows installer or Linux package.

## 2026-11-24: Big brushes no longer lag ✅

- Painting with a big brush was slow: ~38 ms of engine work per frame at radius 200. Now ~7 ms; radius 100 went from 17 ms to 4 ms. The paintings come out exactly the same, pixel for pixel.
- Big dabs paint on all CPU cores, the tip angle is worked out once per dab instead of once per pixel, and the stroke preview saves and puts back a smaller area. Details and timings in [[Oxide Brush Engine]] ("Big brushes without lag").

## 2026-11-30: Fill tool (paint bucket) ✅

The greyed-out Fill button in the tool rail is now a real tool (**F**). Click an area to fill it with the current color. User guide: [[Oxide Fill Tool]].

![fill-test](Attachments/fill-test.png)
*Test render (not art), made with oxide-run: ink lines on the top layer, fills on a layer below; the blue half is a wet fill.*

- **Kevin's choices:** the area is bounded by **all visible layers** (lines on one layer, fills on another), and the paint is **dry by default, with a Wet paint checkbox**.
- **Settings** (Properties, a **Fill settings** Quick item, and Settings → Tool starting values): Tolerance 0–100% (default 20%), Grow 0–10 px (default 1, tucks the fill under anti-aliased line edges), Opacity, Wet paint.
- Works inside the selection only; respects Lock transparency; blocked on hidden, locked and tracing layers; one undo step ("Fill"); recorded by Record Actions.
- **AI agents and scripts:** a new `fill` command / MCP tool (x, y, tolerance 0–1, grow, wet, opacity), and a line in `describe`.
- **Engine:** `document/fill.rs`: `Document::fill_area` (which pixels match the clicked color, worked out for the whole painting in parallel from the layers over the flat paper color, so no texture or lighting; then a 4-connected scanline flood; then an octagon-shaped grow) and `Document::fill_at`. `Canvas::apply_amount_wet` lays wet paint for the Wet option. App: `Tool::Fill`, `ToolState.tolerance / grow / wet_fill` (saved in tool starting values), `app/fill_tool.rs`.
- **Speed:** a fill of a whole empty A4 page at 300 dpi takes about 130 ms (release build). Finding the area took 290 ms at first; checking every pixel once in parallel brought it to about 60 ms.
- **Tests:** 5 new (4 engine: stays inside lines on another layer, grow tucks under the line, hidden layers ignored, selection limits it, tolerance, wet paint, locked layer; 1 commands: the `fill` command). 128 engine, 50 commands and 43 app tests pass; clippy clean.
- **Not checked by hand in Oxide.app yet.** Kevin to try: ink lines on a layer, a new layer below, F, click inside the shapes; then Wet paint + blend into the fill with oils.
- **Later ideas:** close small gaps in outlines automatically, fill from the current layer only, a soft (feathered) fill edge.

## 2026-11-30: Watercolor tool (first version) ✅

Kevin wanted to try watercolor, which the Feature List had as Out (needs a fluid simulation). He picked the middle option of three (look only / **settle when the stroke ends** / live simulation). User guide: [[Oxide Watercolor Tool]].

![watercolor-test](Attachments/watercolor-test.png)
*Test render (not art) made with oxide-run: flat wash, wet-in-wet, glaze over a dried wash; more water and granulation; everything off.*

- **What it does:** **W** paints wet, transparent paint into the layer's wet buffer. When the pen lifts, `Document::settle_watercolor` runs once on the stroke's area (grown by how far water can reach): the stroke's water gets a crisp edge, pigment diffuses through damp paper (the new water plus wet paint already there, so it **bleeds wet-in-wet**), then gathers at the wash's edges and sinks into the paper's valleys (with a little deterministic clumping). It stays wet until Dry layer.
- **No new buffers:** it compares the layer's wet paint from before the stroke (the stroke's undo snapshot) with after, and writes the settled result back into the wet buffer. So undo (one step with the stroke), saving, transforms and merges needed no changes.
- **Settings:** Size, Pigment (opacity, default 0.5), Water (0.5), Edge darkening (0.5), Granulation (0.3); in Properties, a Quick item and tool starting values. Soft round brush, hardness 0.75.
- **Simulation** (`crates/oxide-engine/src/watercolor.rs`): crisp water edge = smoothstep of how much the stroke changed each pixel (0.28–0.4 of the most), with the brush's soft rim evened out toward the middle; diffusion = Jacobi steps between two buffers, mixing short and long jumps (1–12 px, more with Water) so pigment travels far in 10–40 iterations; a long jump checks the pixel between, so it can't leap a dry gap; edge darkening = wash minus a radius-7 box blur; granulation = 1 + g × (1.4 × valley + 0.35 × clump).
- **Tuning by eye** (test sheets with oxide-run): the first version was soft and airbrushed with hardly any bleeding; crisp water edges, longer diffusion jumps and a wider, gentler edge band fixed it.
- **Speed:** a stroke across most of an A4 page at 300 dpi takes about 60–75 ms to settle (release build), after reusing buffers between iterations (was about 105–160 ms).
- **AI agents and scripts:** `set_tool watercolor`; `set_brush water / edge_darkening / granulation`; a `describe` paragraph; recordings replay it exactly.
- **Tests:** 5 new (4 engine: crisp darker edge and one undo step, granulation into valleys, bleeding into wet but not dried paint, stays inside the selection and is deterministic; 1 commands). 132 engine, 51 commands and 43 app tests pass; clippy clean.
- **Known limits:** glazing over dried paint on the same layer is laid on like a tint (blue over yellow goes greyish, not green; use a Multiply layer per glaze); watercolor also bleeds into wet oil paint; no live flow, drying over time, backruns, lifting or clear-water re-wetting.
- **Not checked by hand in Oxide.app yet.** Kevin to try: W on Rough or Cold press paper, a flat wash, then drop another color into it while wet, then ⌘D and glaze.
- **Later ideas:** subtractive (pigment-mixing) glazing over dried paint, clear water and lifting, backruns, drying over time.

## 2026-11-30: Watercolor: glazing and a live settled look ✅

Kevin's next two watercolor improvements (from a list of six: glazing, the jump at pen-up, clear water and lifting, backruns, presets, drying over time).

![watercolor-test](Attachments/watercolor-test.png)
*The same test sheet as before; top right, blue glazed over dried yellow now turns green.*

**1. Glazing over dried paint.** Before, a wash over dried watercolor was laid on top like a tint (blue over yellow went grey-violet). Now it filters the color underneath like a transparent film.
- `spectral::glaze_srgb(under, glaze, strength)`: the reflectance spectra multiply, with the glaze's raised to the power `strength` (Beer–Lambert: a thinner film filters less). First tries: a linear mix of the film went olive at half strength; plain RGB multiply went olive too.
- In `settle`, where the new wash lies over dried paint (not over wet paint, which mixes wet-in-wet instead), the wet paint's color and opacity are chosen so that wet-over-dry shows exactly that glaze. "Under" is the dried paint over the paper color (`ground`), so thin dried washes glaze correctly; the opacity is raised just enough for darker glazes to be representable. Dry layer keeps the look exactly.
- Same layer only: a glaze layer above composites normally (Multiply blend mode for that).
- `settle` now takes a `Window` (the window's buffers) instead of nine arguments.

**2. No jump at pen-up.** The stroke used to look soft and unsettled while painting, then snap to its crisp, darkened, granulated look when the pen lifted.
- `Document::preview_watercolor(settle, focus)` shows the stroke so far settled; `restore_watercolor_preview` puts the raw stroke back before the next dabs (pickup and mixing must see the raw paint). The preview writes only mark the screen dirty (`Canvas::write_wet_region_preview`), not the undo area, which would otherwise grow by the reach every frame.
- App (`app/watercolor_preview.rs`): each frame, preview off → paint → stroke-end preview → settled preview on. It aims for about 8 ms per frame: if settling the whole stroke would take longer, only the part around the pen is previewed (an adaptive pixel budget, measured each frame).
- **Timing** (release, A4 at 300 dpi): a typical stroke settles in about 6 ms; a stroke across most of the page in about 57 ms, 65 ms when glazing.

**Tests:** 2 new engine tests: blue over dried yellow leans green and keeps its look after Dry; previews restore exactly, don't grow the undo area, and don't change the final result. 134 engine, 51 commands and 43 app tests pass; clippy clean.

**Not checked by hand in Oxide.app yet.** Kevin to try: paint a watercolor stroke slowly and lift the pen (it shouldn't change), then ⌘D and glaze blue over yellow.

## 2026-11-30: Watercolor: water map, clear water, lifting, drying over time, backruns ✅

Kevin chose the full version (drying over time, so half-dry washes exist and backruns can happen; lifting works on wet and dried paint). User guide: [[Oxide Watercolor Tool]].

![watercolor-water](Attachments/watercolor-water.png)
*Test render (not art) made with oxide-run: backruns in a half-dry wash; clear water diluting a wet wash; a highlight lifted from a dried wash; drops on a wet, a half-dry and a dry wash.*

- **Water map:** each layer has `water` (0 dry … 1 soaked) next to its dry and wet paint, in `Buffers`, so undo, transforms, copy/paste, merges and `.oxide` files (`layers/N.water.f32`, only when any) carry it. Dry layer / Dry all clear it; Rewet leaves it dry. A brush with `water > 0` soaks the paper under its whole tip (its shape, not its bristle texture, so a clear-water brush with no paint still wets).
- **Settle now uses the water:** the stroke's crisp footprint comes from the water it added; the paper it lands on is wet (bleeds), half-dry (blooms) or dry (glazes) according to the old water. Wet oil paint has no water, so watercolor no longer bleeds into it.
- **Modes** (Paint / Water / Lift; agents: `set_paint_mode`):
  - **Water:** no pigment. Over dried paint it re-wets part of it without changing the look (wet `k·D` over dry `D(1−k)/(1−k·Da)`). Over a wet wash it dilutes it. Over a half-dry wash it makes a backrun. No edge darkening or granulation for clear water.
  - **Lift:** an erase variant (`Brush.lift`): wet paint lifts fully per dab strength, dried paint at 30%, thickness untouched; gentle per dab (10% of Pigment), so going over again lifts more.
- **Drying over time:** `Canvas::evaporate` / `Document::evaporate(amount)` lower the water; where it reaches 0 the wet paint dries into the dry buffer. Only redrawn, not an undo step. App: **Dries by itself** (default 30 s, 5–120 s, or off), ticking every 100 ms, paused while painting, transforming or a button is down. Agents/scripts: new `let_dry` command and MCP tool. The recorder adds up drying and writes `let_dry` before the next command, so recordings replay the same.
- **Backruns:** a two-pass ragged distance field (value-noise crossing costs) from the new water through half-dry paper, out to 14–48 px (more with Water). Inside it the half-settled pigment thins (paler), and a darker band builds toward the edge. A first try pushing pigment with the water (advection) bloomed only a few pixels and went unstable when strengthened.
- **Bugs found along the way:** clear water on dried paint first got darker (the glaze step glazed the re-wetted paint; now only pigment the stroke brought glazes), and a clear-water brush left no water (its bone-dry bristle texture covered nothing; water now follows the tip's shape).
- **Speed** (release, A4 at 300 dpi): typical stroke settles in about 8 ms; a backrun stroke 18 ms; a drying tick over the whole page 0.5 ms.
- **Tests:** 7 new (6 engine: backrun has a pale middle and darker rim and leaves the far wash alone; clear water re-wets dried paint without changing it; lifting takes more off wet than dried; drying lowers water, dries the paint without changing its look and isn't an undo step; no bleeding into wet oil paint; water is undone, redone, saved and loaded. 1 commands: modes, `let_dry` half-dry → backrun → all dry, lifting) and 1 recorder test. 140 engine, 53 commands and 43 app tests pass; clippy clean.
- **Not checked by hand in Oxide.app yet.** Kevin to try: lay a wash, wait about 15 seconds, switch to **Water** and drop a few dabs in; lift a highlight with **Lift**; turn **Dries by itself** off and on.

### Fix (2026-11-30): strokes over wet paper vanished
From Kevin's screenshot session: a watercolor stroke painted across a wash that was still wet added no *new* water there (the paper was already soaked), so the settle step treated its paint as the soft fringe and took it off; only a smear was left. The stroke's own area now counts where it laid down paint as well as where it added water, so a stroke across a wet wash shows as a soft wet-in-wet streak. All tests pass.

### Fix (2026-11-30): watercolor effects now scale with the brush
Kevin's test with the trackpad looked like plain soft strokes. A diagnostic (`OXIDE_DEBUG_WATER=1`, printing one `[water]` line per stroke to the terminal) showed every watercolor stroke did settle, but with a size-90 brush on a large canvas the effects, sized for the 18 px default brush (a 7 px dark edge band, about 36 px of spreading, 14–48 px blooms), were too small to see. (The first strokes of that session were also Oils & Acrylics, which keeps its own size.) `WaterSettle.scale` = brush radius / 18 now scales the spreading jumps, the reach, the edge band, the bloom size and the ragged-edge noise, so a big brush looks like a small one, only bigger. Known: faint seams can remain where big wet strokes overlap (the earlier stroke's darkened edge).

### Fix (2026-11-30): wet strokes merge into one wash; mottling
From Kevin's second screenshot: each stroke laid into a wet wash kept its own dark rim, so the painting read as separate tubes. Cause: edge darkening was placed where the *new* stroke's water faded out, which inside a wet wash is a line through the middle of it. Now the wash is all the wet paper with paint on it, so dark edges only form where a wash meets dry paper, and strokes laid into a wet wash merge with it.

Also new: **mottling**. Paper doesn't take water evenly, so a wash dries slightly blotchy (two sizes of smooth noise, ±10–22% pigment, more with more Water, sized with the brush). The paper's irregularities (mottling, granulation clumps, ragged bloom edges) are now fixed to the painting's coordinates instead of each stroke's area, so the live preview and the final result match.

![watercolor-merge](Attachments/watercolor-merge.png)
*Test render (not art): size-50 strokes painted into each other while wet merge into one wash with a darker outer edge; yellow bleeds orange into the red, black into the red.*

## 2026-11-30: Watercolor brush presets ✅
Kevin's third screenshot: washes merged and mottled as they should, but every stroke was a constant-width tube with round ends (a trackpad has no pressure).
- New built-in group **Watercolor** (`presets.rs`): Wash Round (22, taper 0.3, roughness 0.15), Pointed Round (9, taper 0.6), Rigger (3, taper 0.75), Flat Wash (30, roundness 0.3, follows the stroke), Mop (45, roughness 0.3, taper 0.25), Dry Wash (22, roundness 0.6, roughness 0.55, streaks 0.85, rough ends 0.6, follows the stroke).
- The Watercolor tool now starts with the Wash Round shape (was a plain round).
- A loaded watercolor brush now wets the paper where its textured tip leaves paint (ragged edge, streaks), so the settled wash keeps the brush's character; a clear-water brush (no paint) still wets its whole tip.

![watercolor-presets](Attachments/watercolor-presets.png)

Next candidates from the list: speed instead of pressure for mouse and trackpad (a faster stroke thinner and lighter), stronger default granulation on textured paper.

## 2026-12-01: Color noise ✅
Idea from a review of another painting app's update (described neutrally in [[Oxide Brush Engine]]). A brush shifts its own color a little per stroke, per bristle or per stamp, by a hue, saturation and lightness strength (0–1, both ways around the picked color).
- **Engine:** new `color_noise.rs` (`ColorNoise`, `NoiseMode`; the shift is done in OKLCH, with a chroma bisection for colors the screen can't show). `Brush.color_noise`. Per stroke shifts the stroke's loaded color in `Stroke::begin_at`. Per stamp shifts each dab's laid-down paint (`stamp_color`) but not the brush's own paint. Per bristle shifts each hair's paint after the hairs are laid out. All of it is seeded like the jitter, so replays match. Off with a MultiColored brush.
- **App:** Brush Creator has a new **Color** tab, and **Color noise** is a new Quick section item (`color_noise_controls` in `panels.rs`). Modes that don't fit the brush are greyed out with a tooltip.
- **Commands:** `set_brush color_noise / color_noise_mode / color_noise_hue / _saturation / _lightness`. `info` and `list_brushes` show it. The recorder writes it, and it's saved in presets (left out of preset files while off) and in DESCRIBE. `Command::SetBrush` now holds a `Box<SetBrushArgs>` (clippy: the enum got too big). `recordings.py`'s starting brush turns color noise off, and older converted files still match (`is_start_brush`).
- **Decision:** it works **with** a dirty brush, against the plan (the dirty brush is on by default). The dirty tip cleans up toward the shifted color.
- **Tests:** 10 engine (OKLCH round trip; no strength = no change; same seed = same color; lightness both ways and a grey stays grey; hue only keeps lightness; modes fit their brushes; per stroke is one flat color per stroke and strokes differ; per stamp varies wet and dry; per bristle varies across the stroke; off for modes that don't fit and with MultiColored). 1 commands test, plus preset TOML round-trip and recorder checks. Engine, commands and app tests pass; clippy clean. Python: 3 Abstract4 tests fail, and they failed the same way before this change (not looked into).
- **Checked:** a test sheet painted with oxide-run (see the render in [[Oxide Brush Engine]]). **Not checked by hand in Oxide.app yet.** Kevin to try: Brush Creator → Color with a bristle brush on Per bristle, a low hue and lightness 0.3; a Sponge tip on Per stamp; add Color noise to the Quick section.


### Fix (2026-12-01): arrow labels showed as empty boxes
Kevin's screenshot showed "Size ☐ pressure": the UI font has no arrow characters. Labels now use plain words ("Size from pressure", "Opacity from pressure", "Window > Pen settings", "Flip horizontal" / "Flip vertical", "⌘⌥ left arrow", the ⌘-drag shortcut text), and the group drop-down and the layer group's open/closed triangles use the bundled icon font. The in-app Help changes the wiki's arrows to plain text when it loads a page (`plain_arrows` in `help.rs`, with a test).

### 2026-12-01: editing your own brushes
Kevin couldn't find a way to edit a brush he'd saved: the only route was typing the same name into "Save as preset". Now, when the current brush is one of yours, the Brush Creator shows **Your brush "name"** (and "(changed)" once you edit it), with **Save changes to "name"** (overwrites its file, keeping the name and group, and redraws its thumbnail: `PresetLibrary::update`) and **Revert**. The name box's button reads **Save as new**. Right-click one of your brushes in the Brushes panel → **Edit…** picks it and opens the Brush Creator. Built-in brushes still can't be changed. Not checked by hand in Oxide.app yet.

### 2026-12-01: Turn on bristles button
Per bristle color noise was hard to find: it's greyed out on stamped brushes, and the Bristle brush switch is on another tab. The Color tab (and the Quick panel's Color noise item) now shows "Per bristle needs a bristle brush: **Turn on bristles**" on stamped brushes. The button turns the brush into a bristle brush with default hairs and picks Per bristle.

### 2026-12-02: color noise directions
Hue, Saturation and Lightness each have a direction picker next to their slider: Both ways, or one way only (Forward / Back, Richer / Duller, Lighter / Darker). A one-way shift goes from your color up to the slider's full amount. It's saved with the brush (written to the file only when not both ways), recorded by Record Actions, and available to agents and scripts as `color_noise_hue_dir` / `_saturation_dir` / `_lightness_dir`. The Saturation and Lightness tooltips now explain that the slider sets a range of randomness, not a boost.

![Color noise directions](Attachments/color-noise-directions.png)

### 2026-12-03: bristle brushes no longer swivel at a change of direction
Kevin: when you change direction, a bristle brush swings round too fast and leaves a circle. The cause was in `Stroke::turn_toward` (`stroke.rs`): the tip turned 30% of the way to the new direction **per pen sample**. A hand slows into a corner or a reversal, so the pen sends many tiny samples there, and the tip spun round on the spot while the hairs printed a fan or disc. Now:
- The tip turns by **distance travelled**, dab by dab: about 63% of the way over `0.75 × radius` px (`turn_length`). It drags through a corner and swings round along the new path, like a real brush. This is the same for any sample rate, and stamped follow-stroke brushes get it too.
- For the first stretch of that length, the tip faces along the line from where the stroke began, so a wobble in the first samples doesn't set it askew.
- **Bristle brushes** treat directions half a turn apart as the same: scrubbing back and forth drags back without swivelling (the same hairs stay on the same side).
- **Test:** `flat_bristle_brush_scrubbing_back_does_not_swivel`. A flat bristle brush goes right, slows into a 2 px hook (0.1 px samples) and heads back. Before the fix, paint reached about a brush radius past the turn; now it stops at the tip's thin edge. The test fails on the old code. All engine, commands and app tests pass; clippy clean.
- **Not checked by hand in Oxide.app yet.** Kevin to try: a flat bristle brush on Follow stroke, scrubbing back and forth and making sharp corners with the pen.

### 2026-12-04: MultiColored brush controls out of the Color panel
Kevin didn't want the MultiColored brush section in the Color panel. It's gone from there, along with ⌥-click on pigment and recent swatches (a plain click still picks the color). The brush itself is unchanged: turn it on with **⌥M** or **Edit → MultiColored Brush**, and load colors with the **MultiColored brush** item in the Quick section (Edit → Color → MultiColored brush, then **Add current color**). Brush Creator color noise is untouched.

### 2026-12-04: straight lines (Shift-drag)
Kevin asked for a way to draw straight lines, maybe as a new tool. It's a modifier instead, so it works with **every** brush and tool that paints (Oils, Ink, Pencil, Marker, Airbrush, Watercolor, Eraser, Smudge, Knife) with its own settings, rather than a separate tool with its own brush.
- **Shift + drag** places a line; a guide (brush width, in the paint color) shows it, and it's painted on release as one stroke and one undo step. **Shift + click** paints from where the last stroke ended. **⌥** while dragging snaps to 15°.
- **Code:** new `straight_line.rs` in the app (`LineDrag`, `snap_angle`, `paint_line`, `draw_line_guide`). The end of a stroke (held-back dabs, watercolor settling, dirty tip, undo step, recorder) moved into `finish_stroke` in `canvas_view.rs`, shared by freehand strokes and lines. Engine: `Stroke::end()`. The recorder writes a line as a two-point stroke. Listed in Help → Keyboard shortcuts.
- **Tests:** `snap_angle` (keeps the length, lands on a step, zero length). **Not checked by hand in Oxide.app yet.** Kevin to try: Shift-drag with Ink and with a bristle brush, Shift-click to join, ⌥ to snap, and undo.

## 2026-12-05: Named color groups ✅
Kevin wanted to make his own named groups of color swatches.
- **Color panel:** between Pigments and Recent, each group shows under its name. Click the name to fold it; click a swatch to paint with it (Mix Color (X) works too).
- **New color group…** asks for a name (no duplicates) and starts the group with the current color (a checkbox turns that off).
- **+** at the end of a group adds the current color (skipped if it's already there; up to 48 per group). Right-click a swatch → **Remove from group**.
- Right-click a group's name: **Add current color**, **Rename…**, **Move up / Move down**, **Delete group** (a submenu, so it takes a second click).
- **Saved** in `settings.toml` (`color_groups`: name plus RGB colors), so the groups are there in every painting and survive restarts.
- **Quick section:** a new **Color groups** item (Color group of items) shows the same groups; not in any tool's defaults.
- Code: `app/color_groups.rs` (panel and dialog), `settings::ColorGroup`, `QuickItem::ColorGroups`.

## 2026-12-06: Saved palettes for AI agents ✅
Kevin wanted AI agents to be able to use the palettes he saves in Oxide.
- **`list_palettes`** (MCP tool and `oxide-run` command) lists both kinds: saved mixing palettes from the Mixing Palette Library (name and notes) and color groups from the Color panel (name and hex colors).
- **`load_palette name`** puts a copy of a saved mixing palette in the session, so `snapshot target "palette"` and `palette_pick` use it. An unknown name gets an error listing the saved names.
- Read-only: agents can see and use the palettes but not change the saved ones.
- `describe` mentions them, and tells agents to prefer the user's own palettes when asked for "my colors".
- **Code:** new `oxide-commands/src/user_palettes.rs` holds the library folder and settings paths, palette loading, and a reader that pulls only `color_groups` out of `settings.toml`. The app's `palette_library.rs` and `settings.rs` now use the same paths, so both sides always agree.
- **Tests:** `color_groups_come_out_of_the_settings_file`, `library_lists_oxide_files_by_name`. Also checked with `oxide-run` against real saved data (one mixing palette, one color group). All tests pass; clippy clean.

### 2026-12-07: DPI in the status bar
Kevin asked how to tell a painting's DPI; before this it only showed in the Export dialog. The status bar now reads `3000 × 2000 px · 200 DPI · 50% · Layer 1`. Hovering the DPI shows the print size at that DPI in inches and cm. Code: `status_bar` in `app.rs`.

## 2026-12-08: Crop ✅
Kevin asked for a crop feature.
- **Image → Crop…** (⌥⌘C, a new **Image** menu): a box on the canvas with the outside dimmed and thirds lines. Drag the handles to resize (Shift keeps proportions), drag inside to move, drag outside for a new box; arrows nudge. Enter, ⌥⌘C again, double-click inside or the **Crop** button crops; Esc cancels. The box starts around the selection if there is one. The **Crop** panel has exact x / y / W / H, a **Ratio** menu (Free, Original, 1 : 1, 4 : 5, 3 : 4, 2 : 3, 5 : 7, 9 : 16) with a portrait / landscape swap, and **Whole canvas** / **Selection** buttons.
- **Image → Crop to Selection** crops straight to the box around the selection.
- Every layer keeps its wet paint, thickness, water and mask; the selection is cut to match. **One undo step** (undo puts the full canvas back). Undo or redo while the crop box is up cancels the box. The view refits after the size changes.
- **AI agents / scripts:** new `crop` command and MCP tool (`x0, y0, x1, y1` or `selection: true`); the recorder writes crops too. `describe` mentions it.
- **Code:** engine `document/crop.rs` (`Document::crop`, `crop_to_selection`), `Canvas::cropped`, and a new undo edit `Edit::Resize` that swaps the size, layers and selection. App `app/crop.rs` (`CropTool`); `upload_changes` drops strokes in progress when the size changes. User page: [[Oxide Cropping]].
- **Limit:** the paper texture is tied to canvas pixels, so after a crop the grain is offset under paint that was already there. Fixing that would need a paper offset saved in the file.
- **Tests:** engine `crop_keeps_the_part_inside_and_undoes`, `crop_refuses_empty_or_whole_and_clamps`, `crop_to_selection_crops_masks_and_selection`; commands `crop_command`; app `corner_drag_keeps_the_ratio_and_stays_inside`, `set_ratio_fits_inside`. All tests pass; clippy clean. **Not checked by hand in Oxide.app yet.**

### 2026-12-08: Crop panel out of the way
Kevin found the Crop panel sat right on top of the painting he was cropping. It now opens at the top left of the canvas area instead of centered at the top, and it can be dragged anywhere by its title bar (egui remembers where). Code: `crop_window` uses `default_pos` instead of a fixed anchor.

### 2026-12-10: Crop to common art ratios
Kevin wanted the crop box sized to the common art proportions, not only freeform. The **Ratio** menu now lists Free, Original, 1 : 1, 4 : 5, 3 : 4, 2 : 3, 5 : 7, 11 : 14, 1 : √2 (A paper), 1 : 1.618 (golden) and 1 : 2, plus 9 : 16 for screens. Each entry shows the canvas, print or paper sizes with that shape (8×10, 16×20 and so on). A picked ratio takes the box's current orientation, and Original takes the painting's. **Portrait** / **Landscape** buttons replace the old ⟲ swap. The size label under the box now shows the ratio too.
- **Code:** `app/crop.rs`: a `PRESETS` table (label, short ÷ long side, sizes), `Choice` (Free / Original / Preset) and a `landscape` flag on `CropTool` in place of the label string; `choose`, `orient`, `wanted_ratio`, `can_turn`.
- **Tests:** new `presets_follow_the_box_orientation_and_turn`; crop tests pass, clippy clean. **Not checked by hand in Oxide.app yet.**
- **Fix:** the Crop and Transform panels were drawn below the Properties / Layers popovers (which sit on the top layer), so a popover could hide them while the mode was still on, and painting stopped with no sign why. Both panels are now on the top layer too (`egui::Order::Foreground`).

### 2026-12-10: Painting stopped mid-session (invisible selection)
Kevin's brushes stopped painting partway through a session: every paint tool did nothing, the brush circle still showed, and no selection outline was visible. **Select → Deselect** fixed it, so a selection was clipping every stroke.
- **Cause:** the outline is drawn only where a pixel is at least 50% selected, but a selection counted as "something selected" if any pixel was above 0%. A ⌥-subtract with a shape slightly different from the one selected leaves a faint ring along the subtracted shape's soft edge (`a × (1 − b)`). Nothing in that ring reaches 50%, so it showed no outline, yet painting was limited to it. A heavy feather on a small selection could do the same.
- **Fix:** a selection with no pixel at least half selected now counts as no selection (`Document::replace_selection`, using the new `selection::OUTLINE_LEVEL` = 0.5 that the outline also uses). What you see and what limits the brush can no longer disagree. Undo still brings back the selection that was there before.
- **Test:** `a_faint_leftover_selection_is_no_selection` (fails without the fix). All tests pass; clippy clean.

## 2026-12-10: Import layers from another painting ✅
Kevin wanted to bring layers over from other Oxide projects.
- **File → Import Layers from Painting…**: pick a `.oxide` (or an importable `.reb`). A dialog lists its layers top first, with their group and whether they're hidden or a tracing layer. Tick the ones you want (**All** / **None**), then **Import**. A painting with only one layer is imported straight away.
- The layers go **above the current layer**, in their original order, as **one undo step**. Each keeps its dry and wet paint, thickness, watercolor water, mask, blend mode, opacity, visibility, impasto depth and locks.
- **Groups:** layers that shared a group come in sharing a new group with the same name. Groups are one level deep, so if the current layer is in a group the imported groups go above that whole group. Ungrouped layers imported into a group join it, the same as a new layer does.
- **Tracing:** a painting has at most one tracing layer, so an imported one stays a tracing layer only if this painting has none (it stays locked either way).
- **Different sizes:** the layers are centered on this canvas and cropped where the other painting is larger, the same as Import Image as Layer. The dialog says so before you import.
- **AI agents / scripts:** new `import_layers` command and MCP tool (`path`, plus `indices` and/or `names`; neither = all layers). The recorder writes it, and `describe` mentions it.
- **Code:** engine `document/import_layers.rs` (`Document::import_layers`, a batch of `AddLayer` edits plus a `Groups` edit for new groups). Commands `import::load_painting` and `import::pick_layers` are shared by the app and the session. App `app/import_layers.rs` (`ImportLayersDialog`); a new `modal_open()` replaces three copies of the "is a dialog up?" check.
- **Tests:** engine `import_layers_copies_paint_and_settings_as_one_undo_step`, `imported_groups_stay_together`, `import_layers_from_a_different_size_centers_them`, `only_one_tracing_layer_after_import`; commands `import_layers_from_another_painting`. All tests pass; clippy clean. **Not checked by hand in Oxide.app yet.**

## 2026-12-11: No flat tops on scrubbed thick paint ✅
Kevin noticed that working one area over and over with a loaded Bristle Filbert ended in a smooth, flat-topped patch that didn't look like paint.
- **Cause:** the bristle plow's push raises the paint with each pass, so heavy scrubbing pumped it up to the thickness cap (2.0), which cut it off flat. 85% of a scrubbed patch sat at exactly the cap.
- **Fix:** the hard cap is now a soft ceiling that eases toward 2 (`soft_ceiling` in `canvas.rs`). Scrubbed paint keeps its bristle ridges. Details in [[Oxide Brush Engine]].
- **First attempt, undone the same day:** also scaling the push by each dab's strength. That flattened ordinary strokes, especially in Paint & Blend with a light pen touch (Kevin: "hardly any texture or impasto").
- **Test:** `scrubbing_thick_paint_keeps_its_texture_instead_of_a_flat_top` (fails without the fix). All tests pass. **Not checked by hand in Oxide.app yet.**

## 2026-12-12: Twist in scripted strokes ✅
Factory wants marks made the way a hand makes them: pressing, sweeping, and turning the brush as it moves. A pen's barrel rotation already turned the tip, but the `stroke` command had no way to ask for it.
- **`stroke` points can now be `[x, y, pressure, twist]`.** Twist is degrees added to the tip's angle at that point, on top of the brush angle and its rotation mode (none, follow stroke, pen). It blends between points like pressure does, so a flat brush can roll from its broad side to its thin edge in the middle of a stroke. Bristle brushes turn too, because they lay their hairs out from the turned tip.
- **Code:** engine `StrokePoint::twist` (0 for the mouse and pen), carried on each `PendingDab` and added to the dab's angle in `Stroke::paint`. Commands: `StrokeArgs` docs, `smooth_path` blends twist, and the `describe` text and MCP `stroke` description mention it.
- **Test:** `twist_turns_the_tip` (a flat ink tip dragged sideways paints a thin line; twisted 90° it paints a tall one). All tests pass.

## 2026-12-15: Thin oil paint no longer grows bumps ✅
Kevin saw raised blobs in a painting made with almost no Thickness (0.001), painted by script with many overlapping, scrubbing strokes.
- **Cause:** the plow's push added more paint along the brush's edges than it scraped from the middle, so worked-over wet paint grew every dab, up to the ceiling, from any thickness at all. It also made Thickness 0.3 paint far thicker than the setting (average 1.16) and left beads in small strokes.
- **Fix:** the push can raise paint only up to 15 × the thickness the brush lays down there (`PILE_UP` in `canvas.rs`, shaped by coverage like fresh paint so the bristle grooves stay). Details in [[Oxide Brush Engine]].
- A single stroke paints the same as before (within 1.5%); only paint worked over many times is limited. Paintings with moderate Thickness that relied on the pumping now look less heavy.
- **Test:** `plowing_thin_paint_over_and_over_doesnt_grow_bumps` (fails without the fix). All tests pass; clippy clean. **Not checked by hand in Oxide.app yet.**

## 2026-12-19: Drag layers in the Layers panel ✅
Layers can now be dragged up and down the list, and into or out of groups, instead of stepping one place at a time with ⏶/⏷.
- **How it works:** press on a layer's row and drag. A line shows where it will land; it's indented when the layer will go into a group. Let go to drop it; Esc, or letting go away from the list, cancels. A click still selects and a double-click still renames.
- **Where it lands:** the top half of a layer's row drops above that layer, the bottom half below it, both in that layer's group. On a group's header, the top half drops above the group and the bottom half puts it in the group, at the top (this also works for a closed group). Dropping on the Paper row puts the layer at the bottom, outside any group. So every spot can be reached, and a group's layers always stay together.
- **Undo:** one step ("Move layer", or "Move layer into/out of group" when it only changes group).
- **Engine:** `Document::move_layer_to(from, to, group)` moves a layer any distance and sets its group as one batch. The `MoveLayer` undo edit now takes the layer out and puts it back (it used to swap neighbors), so it works for any distance. UI: `drop_target` in `app/layers.rs`.
- **Test:** `drag_layer_far_and_into_a_group_is_one_undo_step`. All engine tests pass; clippy clean. **Not checked by hand in Oxide.app yet.**
- **Moving a whole group:** drag a group's header. Its layers move together and keep their order. A group can't go inside another group (groups are one level deep): over another group, the top half of it (header plus shown layers) drops above that group, the bottom half below it. Over plain layers and the Paper row it drops like a layer. Dropping on itself does nothing. One undo step ("Move group"); the current layer stays current. Engine: `Document::move_group_to(id, slot)` and `group_span(id)`; UI: `group_drop_target` in `app/layers.rs`. Test: `drag_a_whole_group_keeps_its_order_and_is_one_undo_step`.
- **Naming a group on its header:** making a group (Group button, ⌥⌘G or the menu) opens its name for typing right on the header, all selected, so typing replaces "Group 1". Double-click a header, or right-click → **Rename group…**, to rename it later. Enter or clicking away keeps the name; Esc keeps the old one. One undo step ("Rename group"). The Group name field under the layer settings still works too.
