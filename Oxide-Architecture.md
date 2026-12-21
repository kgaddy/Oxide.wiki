Back to [[Oxide|Home]] · See also [[Oxide Tech Stack]] (the libraries) · [[Oxide Brush Engine]] (how paint behaves) · [[Oxide AI Agent Control]] · [[Oxide Progress]]

How Oxide's code is organized and how the pieces talk to each other, written for someone new to Rust. Read it top to bottom once, then use the file tables as a map. (Written 2026-10-14; about 21,500 lines of Rust.)

## The big picture

Oxide is a **Cargo workspace**: one repository holding four **crates** (Rust's word for a library or program). Each crate lives in `crates/<name>/` with its own `Cargo.toml` (its dependencies) and `src/` folder.

```mermaid
graph TD
    app["oxide-app<br/>the desktop app (egui window)"]
    agent["oxide-agent<br/>oxide-mcp + oxide-run (AI agents, scripts)"]
    commands["oxide-commands<br/>every action as data, tools, export, hatching"]
    engine["oxide-engine<br/>the paint engine: pixels, brushes, layers, undo, files"]
    app --> commands
    app --> engine
    agent --> commands
    commands --> engine
```

An arrow means "uses". **Dependencies only point down.** The engine knows nothing about windows, buttons or AI agents. It takes pen positions in and gives pixels out. That's why the same painting code runs in the app, from the command line, and for Claude: each one is just a different front end on the same engine.

| Crate | Kind | In one sentence |
|---|---|---|
| `oxide-engine` | library | The painting itself: canvas pixels (wet, dry, thickness), brushes and strokes, pigment mixing, paper, layers, undo, `.oxide` and PSD files. No UI. |
| `oxide-commands` | library | Every action as plain data (`Command`) plus a `Session` that carries them out; the tool definitions, exporting, importing, brush-tip import and hatching, shared by the app and the agents. |
| `oxide-app` | program (binary) | The Mac app: window, panels, menus, canvas view, pen input, dialogs, settings, themes. Built with egui. |
| `oxide-agent` | library + two programs | `oxide-mcp`, the MCP server Claude talks to, and `oxide-run`, which runs a file of JSON commands. |

The top-level `Cargo.toml` just lists the four crates and sets build optimization (painting loops over millions of pixels, so even debug builds are optimized a little).

### Other folders at the top
| Folder / file | What's in it |
|---|---|
| `crates/` | The four crates |
| `scripts/bundle-macos.sh` | Builds `Oxide.app` (icon, name, file types). `--install` copies it to /Applications |
| `assets/Oxide.png` | The app icon |
| `examples/` | A sample agent script (`agent-study.jsonl`, JSON commands for `oxide-run`) |
| `target/` | Build output (made by Cargo; never edit, safe to delete) |
| `Cargo.lock` | The exact versions of every dependency (Cargo writes it; commit it) |
| `CLAUDE.local.md` | Private instructions for Claude (docs go in this wiki); gitignored, not in the public repo |
| `THIRD-PARTY-NOTICES.md` | License credit for code ported from others (spectral.js) |

## Rust ideas you'll see everywhere

**Crate vs. module.** A crate is a unit Cargo builds. Inside it, code is split into **modules**, one per file. A crate starts at `src/lib.rs` (a library) or `src/main.rs` (a program), which lists its modules with `mod name;`. Rust then looks for `name.rs` next to it.

**A module with sub-modules** uses a file *and* a folder of the same name: `document.rs` holds the core, and `document/layers.rs`, `document/undo.rs`, ... are its children (declared inside `document.rs` with `mod layers;`). You'll see this for `document`, `stroke` and `app`. (The older style is `document/mod.rs`; Oxide doesn't use it.)

**Visibility.** Everything is private unless marked:
- `pub`: anyone can use it (other crates too)
- `pub(crate)`: anywhere in this crate, not outside
- `pub(super)`: the parent module only (used a lot in `app/`)

`lib.rs` decides what a library shows the world. For example the engine's `lib.rs` has `mod canvas;` (private) and then `pub use canvas::{Canvas, Color, ...};`, so other crates write `oxide_engine::Canvas` without knowing which file it's in.

**One struct, many files.** Rust lets you write `impl SomeType { ... }` blocks in any module of the crate. The app uses this heavily: the one big `OxideApp` struct is defined in `app.rs`, and each file in `app/` adds its own methods (`app/layers.rs` has `impl OxideApp { fn layers_section(...) }`, `app/hatch.rs` has the Hatch tool's methods, and so on). So `app/` is "OxideApp, one feature per file".

**Tests live next to the code.** At the bottom of most files there's `#[cfg(test)] mod tests { ... }` with `#[test]` functions. `cargo test` finds and runs them all (about 180). The document's tests are big enough to have their own file, `document/tests.rs`.

**Doc comments.** `//!` at the top of a file describes the module; `///` above an item describes that item. Every file in Oxide starts with a `//!` line saying what it's for, so opening a file and reading line 1 is the fastest way to orient yourself. `cargo doc --open` turns them into a website.

## `oxide-engine`: the paint engine

Knows about pixels and paint, nothing else. Its heaviest work runs on every CPU core with **rayon**.

### The core types (from the bottom up)
| Type | File | What it is |
|---|---|---|
| `Color` | `canvas.rs` | RGBA, each 0.0–1.0 |
| `Region` | `region.rs` | A rectangle of pixels. Used everywhere to say "only this part changed" so nothing redoes the whole canvas |
| `Canvas` | `canvas.rs` | One layer's pixels: a **dry** buffer, a **wet** buffer (paint that can still be pushed around), **relief** (paint thickness for impasto) and its wet part. Also tracks what changed (for the screen and for undo) |
| `Paper` | `paper.rs` | The surface texture (paper, canvas weave, panel) as a height map that paint catches on |
| `Brush` | `brush.rs` | All the settings of one brush: size, hardness, color, wetness, taper, tip, bristles, pressure response... Just data |
| `StrokePoint` | `stroke.rs` | One input sample: x, y, pressure, tilt, rotation |
| `Stroke` | `stroke.rs` | One stroke from pen down to pen up. Fills the gaps between input points with evenly spaced **dabs**, carries and mixes wet paint, applies taper and lift-off |
| `Layer` | `document.rs` | A `Canvas` plus name, visibility, opacity, blend mode, locks, mask, group |
| `Document` | `document.rs` | The whole painting: the layers, the paper, the selection, the active layer and the undo history |
| `Edit` / `History` | `history.rs` | Undo records (see "Undo" below) |

### Files
| File | What it does |
|---|---|
| `lib.rs` | Lists the modules and re-exports the public types |
| `canvas.rs` | `Canvas`, `Color`, `Buffers`; stamping one dab (paint, erase, smudge, knife), wet/dry, relief |
| `stroke.rs` | `Stroke`: spacing dabs along the path, wet-paint pickup and mixing, taper, lift-off, live preview of the stroke's end |
| `stroke/bristle.rs` | The bristle engine: a brush made of separate hairs instead of one stamped tip |
| `brush.rs` | `Brush` and its settings enums (`Rotation`, `PaintMode`, `TaperEnds`, `Bristles`) |
| `tip.rs` | Natural, ragged tip shapes and streaks generated by math |
| `tips.rs` | Texture tips: stamping a grayscale image (built-in and imported) |
| `multicolor.rs` | The MultiColored brush: several colors side by side on one brush |
| `paint.rs` | How two paints combine (pigment mixing vs. plain RGB) |
| `spectral.rs` | Pigment-style mixing (Kubelka-Munk), ported from spectral.js: blue + yellow makes green, not grey |
| `paper.rs` | Generating paper and canvas textures; how much paint the surface accepts |
| `blend.rs` | Layer blend modes (Multiply, Screen, Overlay, ...) |
| `selection.rs` | Selections as a soft mask (rectangle, ellipse, lasso, feathering) |
| `transform.rs` | The math of moving, scaling, rotating and flipping pixels |
| `history.rs` | `Edit` and `History`, the undo/redo stacks |
| `file.rs` | The native `.oxide` format (a zip with `document.toml` and raw layer data) |
| `psd.rs` | Writing layered Photoshop files |
| `document.rs` | `Document` and `Layer`; starting and ending a stroke (with undo); paper; wet paint |
| `document/layers.rs` | Add, delete, move, rename, show/hide, opacity, blend, locks, merge |
| `document/groups.rs` | Layer groups |
| `document/masks.rs` | Layer masks |
| `document/select.rs` | Select, invert, feather, fill, clear |
| `document/clipboard.rs` | Copy, cut, paste (with wetness and thickness) |
| `document/transforming.rs` | Transform (⌘T) on a layer or the selection |
| `document/crop.rs` | Crop the painting to a box (every layer, mask and the selection) |
| `document/undo.rs` | Undo and redo: applying an `Edit` backwards |
| `document/composite.rs` | Flattening the layers over the paper for display and export, with impasto lighting |
| `document/tests.rs` | Tests for all of the above |
| `examples/*.rs` | Small benchmark programs (`cargo run --release -p oxide-engine --example bench_mix`) |

## `oxide-commands`: actions as data

Turns "do something to the painting" into a value you can store, send or read from JSON.

| File | What it does |
|---|---|
| `command.rs` | The `Command` enum: one variant per action (`NewPainting`, `Stroke`, `SetBrush`, `Hatch`, `Export`, ...), each with an `...Args` struct. `serde` turns them to and from JSON; `schemars` describes them to AI agents |
| `session.rs` | `Session`: a `Document` plus the "hand holding the brush" (tool, color, brush settings). `Session::execute(command)` is one big `match` that carries out any `Command`. Also the `DESCRIBE` text agents read first |
| `presets.rs` | Brush presets: `BrushPreset`, the built-in list, and your own saved as TOML files in `~/Library/Application Support/Oxide/brushes/`. Shared by the app's Brushes panel and by `list_brushes` / `set_brush preset` |
| `tools.rs` | `Tool` (Oils, Ink, Pencil, Marker, Airbrush, Eraser, Smudge, Knife, Hatch, Select, Picker), each tool's default brush (`ToolState`), and the starter swatches. Shared by the app and agents so they paint the same |
| `hatch.rs` | Engraving hatching: lines between two rails (and an optional edge), break-up into dashes and dots |
| `export.rs` | PNG, JPEG, BMP, TIFF, WebP, PSD export |
| `import.rs` | Loading a photo onto a layer |
| `tip_import.rs` | Importing brush tips from other apps; the tip library on disk |
| `palette.rs` | Mixing-palette helpers shared by the app and agents |

**Note:** the app doesn't send `Command`s yet. It calls the engine directly and borrows `tools`, `hatch`, `export`, `import`, `palette` and `tip_import` from this crate. Routing the app through `Session` too is a possible later step (it would give the app a free macro/scripting system).

## `oxide-app`: the desktop app

Built on **egui**, an *immediate-mode* UI library: every frame (up to 60 times a second) the code describes the whole screen again ("a slider here, the layer list there"), and egui works out clicks and layout. There are no button objects that live on; a button is just `if ui.button("+").clicked() { ... }` run every frame. **eframe** gives egui a window and draws it on the GPU through **wgpu** (Metal on the Mac).

### Files at the top of `src/`
| File | What it does |
|---|---|
| `main.rs` | Starts the program: opens the window and creates `OxideApp` |
| `app.rs` | `OxideApp`, the struct holding *all* app state (document, tool, color, view, dialogs...), and `ui()`, the function egui calls every frame, which lays out menu bar, icon rails, canvas and windows |
| `tiles.rs` | Shows the painting as a grid of 1024 px GPU textures, re-uploading only tiles that changed |
| `pen.rs` | Reads pen pressure, tilt and rotation (winit doesn't pass them on): AppKit events on macOS, `WM_POINTER` messages on Windows, the Wayland tablet protocol (via `octotablet`) on Linux |
| `smoothing.rs` | Stroke smoothing (a "pulled string" stabilizer) and pressure smoothing |
| `presets.rs` | The Brushes panel's side of presets: thumbnails and the list the UI shows. The presets themselves are in `oxide-commands/src/presets.rs` |
| `settings.rs` | App settings saved between runs (`~/Library/Application Support/Oxide/`) |
| `theme.rs` | The look: colors, rounding, sliders, fonts; theme files |
| `color_wheel.rs` | The hue ring and saturation/value square, and the classic square-plus-sliders picker |
| `palette_library.rs` | Saved, named mixing palettes |
| `open_files.rs` | Files Finder sends (double-click a `.oxide`, Open With, drop on the Dock icon) |

### `src/app/`: one feature per file (all `impl OxideApp`)
| File | What it does |
|---|---|
| `canvas_view.rs` | The canvas in the middle: zoom, pan, rotate, and **turning pointer input into strokes**. Also `ViewXform`, converting between screen and canvas coordinates |
| `panels.rs` | The left and right icon rails and the popovers each section opens in |
| `layers.rs` | The Layers panel and the Paper panel |
| `menus.rs` | The menus, described once and shown either in the Mac menu bar or in-window; keyboard shortcuts |
| `files.rs` | New, Open, Save, Save As, Import, Export, unsaved-changes prompts |
| `brush_creator.rs` | The Brush Creator window |
| `mixing_palette.rs` | The Mixing Palette window |
| `hatch.rs` | The Hatch tool's rails and settings |
| `select_tool.rs` | The Select tool: rectangle, ellipse, lasso |
| `transform.rs` | Transform handles on the canvas |
| `crop.rs` | Crop (⌥⌘C): the box, handles and Crop panel |
| `new_artwork.rs` | The New Artwork dialog |
| `select_canvas.rs` | The Select Canvas dialog (paper textures) |
| `export_dialog.rs` | The Export dialog |
| `reference_image.rs` | The floating reference-photo window |
| `theming.rs` | Choosing and live-reloading themes |
| `bench.rs` | A painting benchmark inside the real app |

## How it fits together

### One frame of the app
egui calls `OxideApp::ui()` (in `app.rs`) every frame. In order, it:
1. handles keyboard shortcuts and files dropped on the window
2. draws the menu bar, status bar, left and right panels (their code changes settings directly as you click)
3. draws the canvas (`canvas_view`), which also handles painting
4. draws any open windows and dialogs
5. closes the current undo step once the mouse is up (`seal_history`)
6. `upload_changes()`: asks the document which `Region` changed, flattens just that part, and re-uploads those GPU tiles

### The life of a brush stroke
1. **Pen down** on the canvas. `canvas_view.rs` turns the screen position into canvas pixels (`ViewXform::to_canvas`), adds pressure and tilt from `pen.rs`, and builds a `Brush` from the current tool's settings.
2. `document.begin_stroke()` takes a snapshot of the layer for undo.
3. `Stroke::begin_at(canvas, &brush, ...)` starts the stroke.
4. **Each frame while dragging**, new pointer samples are smoothed (`smoothing.rs`) and fed to `stroke.line_to_point(...)`. The stroke places dabs every few pixels; each dab mixes and lays paint into the layer's `Canvas` and marks the changed `Region`. `stroke.preview(...)` draws the stroke's end ahead of time so paint reaches the cursor.
5. `upload_changes()` re-composites only the changed region and uploads it.
6. **Pen up**: `stroke.finish(...)` paints the held-back dabs (taper, lift-off), and `document.end_stroke()` compares against the snapshot and records one undo step.

An agent's `stroke` command takes the same path inside `Session`, minus the screen: steps 2–4 and 6 with points from JSON.

### Undo
Every change is an `Edit` (in `history.rs`): "these pixels went from *before* to *after*", "layer added at 3", "opacity 0.5 → 0.8", and so on. The trick: **undoing an edit produces its opposite edit.** Undo pops an edit, applies it backwards, and pushes the reverse onto the redo stack; redo does the same the other way. Only the changed rectangle of pixels is stored, not whole layers. `seal_history()` closes the current step so a slider drag becomes one undo instead of a hundred.

### AI agents
`oxide-mcp` (in `oxide-agent/src/bin/`) runs as a background process that Claude talks to over stdin/stdout using **MCP**. Each MCP tool (`stroke`, `set_brush`, `hatch`, ... 45 of them) turns its arguments into a `Command` and hands it to a `Session`. `oxide-run` does the same for a text file with one JSON command per line, handy for test renders. Neither one opens a window.

## Where your data lives
| What | Where |
|---|---|
| Paintings | `.oxide` files wherever you save them (a zip: `document.toml` plus raw layers, relief, masks, palette) |
| Settings, your brush presets, imported tips, palettes, themes | `~/Library/Application Support/Oxide/` |

## Everyday commands
| Command | Does |
|---|---|
| `cargo build` | Compile everything (debug) |
| `cargo run -p oxide-app` | Build and start the app (bare binary; the menu bar shows "oxide-app") |
| `scripts/bundle-macos.sh` | Build `target/release/Oxide.app`; add `--install` to put it in /Applications |
| `cargo test` | Run all tests (`-p oxide-engine` for one crate, add a name to filter: `cargo test hatch`) |
| `cargo fmt` | Format the code (settings in `rustfmt.toml`). Run before committing; CI fails on unformatted code |
| `cargo clippy --workspace --all-targets -- -D warnings` | Rust's linter: catches likely bugs and suggests more idiomatic code. CI treats warnings as errors |
| `cargo doc --open` | Browse the code's doc comments as a website |

## Where to start reading
A suggested path through the code, smallest ideas first:
1. `oxide-engine/src/lib.rs`: the list of everything the engine offers.
2. `region.rs` and the top of `canvas.rs` (`Color`, `Canvas`): small, plain structs.
3. `brush.rs`: a big struct of settings, plus `enum`s with methods.
4. The top of `stroke.rs` (`Stroke::begin_at`, `line_to_point`): how a line becomes dabs.
5. `history.rs`: a tidy example of an `enum` carrying different data per variant.
6. `oxide-commands/src/command.rs` and the `execute` match in `session.rs`: the whole program's abilities in one list.
7. `oxide-app/src/main.rs`, then `ui()` at the bottom of `app.rs`: how the app runs each frame.
8. `app/layers.rs`: a typical egui panel, short and readable.
9. `app/hatch.rs` with `oxide-commands/src/hatch.rs`: a whole feature, UI to math, in about 700 lines.
