Back to [[Oxide|Home]] · See also [[Oxide Feature List]] · [[Oxide Development Plan]]

Goal: a familiar natural-media painting workspace: the canvas in the middle, painting controls on the left, view, color and layers on the right (planned 2026-10-12).

## Clean-room rule
Oxide's interface, art and code are its own. General layouts, features and ideas are common to painting apps and aren't owned, but Oxide never copies another app's:
- icons, artwork, paper/canvas textures, brush preset files, or UI graphics
- code (no decompiling or disassembling)
- name or branding

Build everything from public descriptions, painting knowledge, and published research.

## Workspace plan
Dark theme. A large paper canvas sits in the middle with a menu bar on top, and panels on both sides.

### Left column (painting controls)
| Panel | What it does | Oxide tier | Notes |
|---|---|---|---|
| **Tools panel** | Brush tool icons (brush, pencil, knife, eraser, blend, smudge, fill, picker, selection, ...) | Core | ✅ Tools are media: Oils & Acrylics, Ink, Pencil, Marker, Airbrush + Eraser, Smudge, Knife, Hatch, Select, Picker. Icon-only buttons (Phosphor icons); the name and shortcut are in the tooltip |
| **Properties panel** | Settings for the current tool: Size, **Loading** (paint on the brush), **Oiliness**, plus mode buttons | Core | Oxide's current brush panel grows into this |
| **Brush presets** | Thumbnail grid grouped by type (Round, Flat, Knife, Grunge, ...), e.g. "Round Soft", "Flat Oily", "Knife Smooth" | v1 | ✅ Shapes only; any medium can use any shape |
| **Brush creator** | Detailed brush editor: Stroke / Shape & Grain / Paint tabs; Max size, size behavior, tip tilt, brush form, opacity behavior, spacing, smudge | v1 | Edits the same data the presets save |
| **Volume presets** | Quick buttons for paint thickness (impasto amount) | v1 | Needs impasto (milestone 6) |

### Center
| Panel | What it does | Oxide tier | Notes |
|---|---|---|---|
| **Workspace / canvas** | Paper with a visible texture | Core | Have it (fit-to-window); add zoom, pan, rotate |
| **Ruler tool** | On-canvas ellipse/line guide with handles | v1 | Important for ink work |
| **Preview panel** | Small live view of the whole painting | v1 | |
| **Reference image** | Floating reference photo(s) | v1 | Ties in with Paint Project Studio |
| **Mixing palette** | Scratch area for mixing colors with real pigment mixing, then picking from it | v1 | Reuses the mixing engine; a signature feature |
| **Assets library** (+ stencil library) | Stencils, structures (texture stamps), bubbles/shapes | Later | |

### Right column (view, color, layers)
| Panel | What it does | Oxide tier | Notes |
|---|---|---|---|
| **Navigator** | Thumbnail plus zoom % and rotation controls | v1 | Pairs with zoom and pan |
| **Rulers panel** | Ruler and perspective tool toggles | v1 | |
| **Rec. time-lapse** | Record and export painting playback | Later | Easy with stroke replay |
| **Tilt panel** | Tilts the canvas so wet paint flows | Out | Watercolor feature |
| **Color palette** | HSV wheel with a square, RGB sliders, swatch grid | Core/v1 | egui has a basic picker; build a wheel later (RYB option) |
| **Visual settings** | Per-medium behavior. Watercolor section (absorbency, re-wet, drips, granulation) is Out. **Oils & Acrylics** section: **impasto depth, gloss, soft shadows, shadow altitude, environment** (lighting) | Core (oils part) | These are the impasto lighting controls |
| **Wet media** | Wet/dry state of the painting, dry button, pause | v1 | ✅ Dry layer, Rewet, Show wet paint (Dry all is in the Layer menu only) |
| **Layers** | Layer list with visibility, lock, opacity, blend mode; pigment options | v1 | |
| **Layer settings** | Per-layer impasto depth and impasto blend | v1 | |
| **Paper selector** (bottom) | Pick the paper/canvas surface | Core | Surface texture matters for impasto and ink |

## Plan for Oxide's interface (egui)
- **Docking:** use the **`egui_dock`** or **`egui_tiles`** crate, so panels can be dragged, docked, tabbed, and floated. Pick one when we build it.
- **Start smaller:** a fixed layout first, then make it dockable:
  - **Left:** Tools + Properties + Brush presets
  - **Center:** canvas
  - **Right:** Navigator, Color, Visual settings (oils), Layers
- **Menu bar:** File / Edit / View / Layer / Window / Help. On macOS it's the **real menu bar at the top of the screen** (2026-10-13, via the `muda` crate); elsewhere egui draws it inside the window
- **Theme:** dark grays with a blue accent, compact. Use our own icons.
- Save the panel layout between runs (egui persistence)

## Movable sections ✅ (2026-10-29)
Each side panel is a column of **sections**: Tools, Properties, Brush presets, Navigator, Color, Wet Media, Layers, Paper. Drag a section by its title (the ⋮⋮ grip on the right shows it can move) to put it above or below another, or over to the other side. A blue line shows where it will land; the section being moved is tinted. Clicking the title still folds it.
- Built by hand on egui's drag-and-drop payload, not `egui_dock`/`egui_tiles`: sections stay stacked in the two side columns (no tabs or floating yet).
- The order is saved in `settings.toml` as `[panels] left = [...]`, `right = [...]`. Old settings files get the default layout; any section missing from a saved layout comes back at the end of its usual side.
- **Window → Reset Panel Layout** puts everything back. The Window menu's panel toggles are now **Left Panel** / **Right Panel**, since what's in them can change.
- The "Brush · size" line now sits at the top of the **Properties** section (it used to sit between Tools and Properties).
- Code: `crates/oxide-app/src/panel_layout.rs` (the layout and its tests), `app/panels.rs` (`side_panel`, `section`, `section_drop`).
- Folding is remembered between runs (`panels.folded` in `settings.toml`). New layouts start with Properties and Brush presets folded, since the Quick section holds what's used most.

## Quick section ✅ (2026-10-29)
Kevin: "I really dislike scrolling up and down for items in the panel." When painting he wants the few tool properties he uses, **plus the color palette and the Dry button**, in one place.
- A **Quick** section (left panel, below Tools) shows a short list of controls for the **current tool**; its title says whose: "Quick · Oils & Acrylics". Switching tools switches the list.
- Items can come from three places: **Tool properties** (Brush drop-down, Size, Opacity/Strength, Taper, Paint mode or Spread/Scrape, Loading, Oiliness, Thickness, Dirty brush, Mouse pressure, Hatch kind, Hatch settings, Selection options, Picker sample size), **Color** (Current colors, Color wheel, RGB sliders, Pigment swatches, Recent colors, MultiColored brush, Mixing Palette button) and **Wet paint** (Dry & Rewet buttons, Show wet paint). Only items that fit the tool are offered.
- **✎ Edit** (a button in the Quick section's title bar; it reads **Done** while editing) opens the editor: drag rows to reorder, **Remove** to take one out, "+ Name" buttons to add, **Reset** for the usual items, **Done** to go back.
- Defaults: Oils = Brush, Size, Paint mode, Loading, Oiliness, Current colors, Pigments, Recent, Dry. Knife = Size, Spread/Scrape, Loading, Oiliness, Current colors, Pigments, Dry. Ink/Pencil/Marker/Airbrush = Brush, Size, Opacity, Current colors, Pigments, Recent. Hatch = Hatch kind, Size, Taper, Hatch settings, Current colors. Eraser = Brush, Size, Opacity. Smudge = Brush, Size, Strength, Dry. Select = Selection options. Picker = Sample size, Current colors, Recent.
- The controls are the same code as in Properties, Color and Wet Media (those sections were split into pieces: `size_slider`, `paint_mode_buttons`, `current_colors`, `pigment_swatches`, `dry_buttons`, …), so they always behave the same.
- Saved per tool in `settings.toml` as `[quick_items]`, keyed by tool name. Tools not listed use the defaults.
- Code: `crates/oxide-app/src/quick_panel.rs` (items, groups, which fit which tool, defaults, tests), `app/quick.rs` (the section and its editor).

## Help ✅ (2026-11-18)
**Help → Oxide Help** opens the wiki's *Using Oxide* pages inside Oxide, in a window with a contents list on the left and the page on the right.
- **Contents:** built from the *Using Oxide* section of [[Home|Home]]. Its bold lines become headings and its links become entries; hovering an entry shows the rest of its line. To change what the help lists, edit that section of Home.
- **Links:** links between wiki pages stay inside the window. **Back** returns to the previous page. Links to pages that aren't bundled open the online wiki.
- **Search:** the box at the top lists every page containing the words, with title matches first.
- **Online:** opens the current page in the online wiki, in the browser.
- **"?" buttons:** each panel section's title has a small **?** next to its grip. Tools and Properties open the current tool's page, Brush presets opens Tools & Brush Properties, Paper opens Paper & Canvas Surfaces, and the rest open this page.
- **Help menu:** Oxide Help (opens where you left off), *Tool* Help (e.g. "Ink Help"), Keyboard Shortcuts…, and Oxide Wiki Online.
- **Tables:** the Markdown viewer's tables don't wrap their cells, so wide ones ran off the side of the window. Tables are shown as lists instead (`- **Setting**: what it does`; with more than two columns, the other cells get their headings). The wiki files themselves still hold real tables.
- **HTML pictures:** a page can lay out pictures with an HTML `<table>` of `<img>` tags (the Hatch page does). The viewer can't draw HTML, and those pictures live on GitHub, so each one shows as its caption with an "open the picture online" link. Pictures stored in `Attachments/` are bundled and shown in the page.
- **Where the pages come from:** a read-only copy of the wiki inside Oxide.app (see [[Oxide Setup]]). The wiki itself is never changed. Wiki links are turned into in-app links in memory as each page loads. Without a copy, the window offers the online wiki.
- Code: `crates/oxide-app/src/app/help.rs` (loading, link rewriting, contents, search, the window, tests). Markdown is drawn with `egui_commonmark` 0.25 (the version for egui 0.36).

## Dialogs
- ✅ **New Artwork** (2026-10-13): size (px/cm/inch, DPI, orientation), Print/Screen/Favorites presets, paper picker with preview, recent files.

## Order to build
1. ✅ Menu bar plus fixed three-column layout (rename the current brush panel to Properties)
2. ✅ Tools panel with a few tools (Brush, Eraser, Picker; ink is a preset)
3. ✅ Navigator: zoom and pan (rotate still to do)
4. ✅ Color panel: wheel plus swatches
5. ✅ Brush presets (with preview thumbnails), brush creator, presets saved as TOML files
6. ✅ Layers (list, visibility, opacity, order, paper color)
7. Visual settings (oils) once impasto exists
8. Mixing palette once pigment mixing exists
9. 🟡 Dockable panels: sections can be reordered and moved between sides ✅ 2026-10-29; tabs and floating panels still to do
