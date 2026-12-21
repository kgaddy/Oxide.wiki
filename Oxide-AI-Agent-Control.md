Back to [[Oxide|Home]] · See also [[Oxide Development Plan]] · [[Oxide PhotoCraft Evaluation]]

**Goal (Kevin, 2026-10-13):** Claude, or any other AI agent, should be able to use Oxide: open and create paintings, pick colors and brushes, paint strokes, manage layers, mix on the palette, dry, export, and **see the result**.

**Status:** ✅ **Phase 1 done (2026-10-13):** command layer + headless `oxide-mcp` (27 tools) + `oxide-run` CLI/JSON channel, verified over the real MCP protocol. Phase 2 (live link to the open app) is **on hold** (Kevin, 2026-10-13); phase 3 (route the UI through commands) after that.

## The standard: MCP (Model Context Protocol)
- An open protocol: an app exposes **tools** (functions with JSON parameters) and **resources**; any MCP client (Claude Code, Claude Desktop, other agents) can discover and call them.
- Official Rust SDK: the **`rmcp`** crate. It supports stdio (the agent launches the server) and HTTP/socket transports.
- PhotoCraft does this (one command registry shared by UI, CLI, JSON control channel, and MCP server).

## What Oxide needs
### 1. A command layer (the foundation)
Every action an agent may take becomes a **serializable command** (a serde enum), applied to a `Document` in one place:
- **Document:** new (size, DPI, paper), open, save, export (format options)
- **Color:** set color (hex / RGB), pick from canvas, Natural Colors on/off
- **Tools & brushes:** select tool / paint mode, set volumes (size, opacity, loading, oiliness, pressure), apply preset, dirty brush / clean
- **Painting:** **stroke** (list of points with x, y, pressure, tilt), plus helpers: line, polyline, ellipse, fill a region with strokes; **fill** (paint bucket, 2026-11-30): fills the area around a point, bounded by all visible layers; **let_dry** (2026-11-30): lets watercolor washes dry for a number of seconds
- **Layers:** add, select, rename, opacity, visibility, reorder, delete
- **Wet media:** dry layer, dry all, rewet
- **Paper:** set surface (kind, depth, scale, light), paper color
- **Mixing palette:** add swatch (hex + name), blend, pick, notes, save/load library palettes
- **History:** undo, redo
- **Read-only queries:** document info (size, layers, paper, DPI), current tool/brush/color, **pixel color at x,y**, **a rendered snapshot (PNG)** of the canvas, a region, or the palette

Each agent command is **one undo step**, labelled e.g. "Agent: stroke", so you can undo anything an agent did.

Good for Oxide anyway: it's the same layer a **macro recorder**, **time-lapse replay**, and **automated tests** would use.

### 2. Seeing the result (vision)
Agents need feedback. A `snapshot` tool returns a PNG (MCP image content, downscaled, e.g. 1024 px) so Claude can **look at the painting** and decide the next stroke. Optionally return a crop or a zoomed region.

### 3. Transports: how an agent connects
| Mode | How | Best for |
|---|---|---|
| **A. Headless MCP server** (`oxide-mcp` binary, stdio) | The agent launches it; it works on `.oxide` files using the engine directly, no window | Batch work, automation, testing; simplest and most robust |
| **B. Live link to the running app** | Oxide listens on a **local socket** (localhost only); a small MCP bridge forwards tool calls to the open window | Watching Claude paint **in your open painting**, collaborating |
| C. CLI scripts | `oxide-cli run script.json` (same commands as JSON) | Scripting without an AI |

### 4. Safety & control
- **Local only** (stdio or a localhost socket), never exposed to the network
- **Off by default** in the app: a "Allow AI agents to control Oxide" switch (Preferences / Window menu) and a visible indicator while an agent is connected
- Every agent action is undoable and logged (an "Agent activity" list)
- Limits on canvas size and number of strokes per call, so a runaway agent can't freeze the app
- Files: only paths the user allows (or a sandbox folder) for open, save, and export

### 5. Agent-friendly design
- Clear tool names and descriptions; parameters in **canvas pixels** with the canvas size reported up front
- Colors by **hex** and by **pigment name** (the swatch list: "Ultramarine Blue", "Burnt Umber", …)
- Paint-oriented helpers so an agent doesn't need thousands of points: `stroke_path` (smooth curve through a few points), `scumble_area`, `glaze_layer`
- A `describe` tool that explains the paint model (wet/dry, modes, pigment mixing) so agents use it well

## Gap found: reference photos (2026-10-13)
When writing a "paint from my photo in the style of Sargent" prompt: the agent tools can't load a reference photo. Claude can view the photo itself, but colors are judged by eye. **To add next (small):**
- [x] `import_image`: a photo as a layer, or with `reference: true` the **tracing layer** (2026-10-13); strokes take their color from it
- [x] `pick_color` with `from: "reference"` (2026-10-13)
- [x] `transform_layer`: move / scale / rotate / flip, or `fit: "fit"/"fill"` to size an imported image to the canvas (2026-10-13)
- [ ] `reference_snapshot`: the photo at canvas scale, for side-by-side comparison

## Gaps found in the first real run (Sargent dog study, 2026-10-13)
See [[Oxide Agent Prompts]]. Besides the reference photo tools above:
- [ ] **Region helpers:** `fill_region` / `scumble_region` (polygon + brush, strokes generated to cover it), `paint_around` (background up to a shape's edge)
- [x] **Protecting finished work:** lock layer + lock transparency (`set_layer locked / lock_transparency`), selections (`select`, `selection`), all 2026-10-13 (layer masks were here too; the `mask` MCP tool was removed 2026-11-15)
- [x] **Brush presets by name** for agents (e.g. "Round", "Flat", "Knife"), so round features don't need manual roundness tweaks: `list_brushes` lists every brush (built-in and saved), and `set_brush preset: "<name>"` selects one (2026-10-16)
- [x] Tone down the canvas texture: Paper/Paint texture split (2026-10-13); `set_paper` takes `paper_texture` / `paint_texture`

## Suggested phases
1. **Command layer + headless `oxide-mcp`** (Mode A): tools for document, color, brush, stroke, layers, dry, export, snapshot. Test it from Claude Code (`claude mcp add oxide -- /path/to/oxide-mcp`).
2. **Live link** (Mode B): the app listens on a local socket; the same commands run in the open window; "agent connected" indicator; enable switch.
3. **Route the app's own UI actions through the command layer** (gives macros, replay, and time-lapse for free) + CLI.

## Decisions
- Kevin chose **headless first** (2026-10-13), following PhotoCraft's design: *every action is a command, so you can drive the same engine from the UI, the CLI, a JSON control channel or an MCP server.*

## Open questions for Kevin
- Which agents besides Claude Code / Claude Desktop matter? MCP covers most; a plain JSON socket would cover anything else.


## How to use it (phase 1)
Prompting guide and examples: [[Oxide Agent Prompts]]

- Build: `cargo build --release -p oxide-agent` → `target/release/oxide-mcp`, `target/release/oxide-run`
- **Claude Code:** `claude mcp add oxide -- /path/to/Oxide/target/release/oxide-mcp`
- **Claude Desktop:** add `"oxide": {"command": ".../oxide-mcp"}` under `mcpServers` in `claude_desktop_config.json`
- **Scripts:** `oxide-run examples/agent-study.jsonl` (one JSON command per line; results as JSON lines)

Two headless programs live in `crates/oxide-agent` (the painting stays in memory until `save` or `export`):

| Program | What it is |
|---|---|
| `oxide-mcp` | MCP server over stdio: Claude Code, Claude Desktop and other MCP agents can paint |
| `oxide-run` | Runs JSON commands (one per line) from a file or stdin; prints one JSON result per line |

Claude Desktop config (`claude_desktop_config.json`):
```json
{ "mcpServers": { "oxide": { "command": "/path/to/Oxide/target/release/oxide-mcp" } } }
```

**oxide-run format:** each line is `{"command": "<name>", ...arguments}`, with the same names and arguments as the MCP tools (`echo '{"command": "describe"}' | oxide-run`). Lines starting with `#` or `//` are comments. Errors come back as `{"ok": false, "line": N, "error": "..."}`, and the exit code is 1.

**Brushes (2026-10-16):** `list_brushes` returns an array with one object per brush: `name`, `group`, `saved` (true for the user's own), and the shape settings under the same names `set_brush` takes (`size` is the radius). `set_brush preset: "<name>"` (case-insensitive) applies a brush's shape first, so other settings in the same call override it; a preset never changes opacity, loading, oiliness or thickness. A saved brush with the same name as a built-in one wins. From Python: `scripts/abstract/brushes.py` (`brushes.list_brushes()`).

**Saved palettes (2026-12-06):** `list_palettes` returns `{"mixing_palettes": [{"name", "notes"}], "color_groups": [{"name", "colors": ["#96C2DF", …]}]}`: the user's Mixing Palette Library and the Color panel's color groups, read from the same files the app uses (`palettes/*.oxide` and `settings.toml` in Oxide's Application Support folder). `load_palette name: "<name>"` (case-insensitive) makes a copy of a saved mixing palette the current one; then `snapshot target: "palette"` and `palette_pick` work on it. Color groups are plain hex colors, so an agent uses them with `set_color`, `set_multicolor` or `palette_add_swatch`. Read-only: agents can't change or delete the user's saved palettes. Code: `oxide-commands/src/user_palettes.rs`.

**Crop (2026-12-08):** `crop` with `x0, y0, x1, y1` (canvas pixels, corners in any order, clamped to the canvas) or `selection: true` (the box around the selection). Every layer keeps just that part and the canvas becomes that size; one undo step. Errors if the box is empty or already the whole canvas.

**Tools (50, 2026-12-10):** describe, info, new_painting, open, save, export, snapshot, list_pigments, list_brushes, set_color, set_tool, set_paint_mode, set_brush, stroke, hatch, pick_color, import_image, import_layers, set_multicolor, transform_layer, crop, import_tip, copy, cut, paste, select, selection, mask, group_layer, ungroup, set_group, duplicate_layer, merge_down, merge_visible, clear_layer, add_layer, select_layer, set_layer, delete_layer, move_layer, dry, rewet, set_paper, undo, redo, palette_add_swatch, palette_pick, palette_notes, list_palettes, load_palette.

**Engraving (2026-10-14):** `set_tool hatch`, then `hatch` with `rail_a` and `rail_b` (point lists) plus optional `direction` ("across" / "along"), `spacing` (px), `fade`, `wobble`, `slant`, `bend`, `break_up`, `vary` (uneven line widths, 0–1), `seed`, and (along) `edge`, a third curve the lines start on. `set_brush taper` (0–1) points both ends of any brush's strokes, and `set_brush taper_ends` ("both" / "start" / "end") picks which ends.

**Safety:**
- Local only (stdio); no network.
- Limits: canvas ≤ 8192 px per side, ≤ 10 000 points per stroke.
- Every change is one undo step (`undo`).
- Commands run one at a time, in the order they arrive. A command that crashes returns an error, and the server keeps running.

(This section replaced `crates/oxide-agent/README.md` on 2026-10-13: all docs live in the vault.)
