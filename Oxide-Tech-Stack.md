Back to [[Oxide|Home]] · See also [[Oxide Development Plan]] · [[Oxide UI Layout]] · [[Oxide Setup]] · [[Oxide Architecture]] (how the code is organized)

What Oxide is built with, and why. Language: **Rust** (2024 edition), a Cargo workspace of four crates.

## The UI: egui (via eframe)
Oxide's interface is built with **egui 0.36**, running inside **eframe**, egui's app framework.

- **egui** draws everything you see: panels, buttons, sliders, menus, floating windows (Brush Creator, Mixing Palette, Transform, Reference Image). It's an **"immediate mode"** toolkit: every frame, the code simply describes what should be on screen ("a Size slider here, the layer list there"), and egui handles layout, clicks and drags. UI code stays short and in plain Rust, a good fit for learning the language.
- **eframe** gives egui a real window. Under it:
  - **winit**: the window, keyboard, mouse, trackpad and drag & drop
  - **wgpu**: drawing on the graphics card. On the Mac, wgpu runs on Apple's **Metal**.
- **The canvas** is a GPU texture that egui shows. The paint engine computes the pixels on the CPU (in parallel), and only the changed parts are re-uploaded each frame, split into 1024 px tiles (egui textures max out at 2048 px).

**The trade-off:** egui doesn't look exactly like a native Mac app (its widgets are its own, styled with Oxide's dark theme). In return it's fast, fully customizable, and the same code runs on Windows and Linux. (2026-10-23: the workspace compiles for Windows and Linux, but neither has been run on a real machine yet; see [[Oxide Progress]].) Its sister project [[PhotoCraft|Oxide PhotoCraft Evaluation]] uses the same stack, which is why it was chosen at the start (see [[Oxide|Home]] → Key decisions).

**Icons:** the Tools panel buttons use **egui-phosphor 0.14** (the [Phosphor](https://phosphoricons.com/) icon font, MIT), added to egui's fonts as a fallback behind the UI font in `theme.rs` `set_fonts` (since 2026-10-25).

### Icons: where to look and how to use them
The app already ships Phosphor, so any icon in the set can go into a label or button without a new dependency.
- **Browse and preview** (all icons, six weights: regular, bold, fill, light, thin, duotone): [phosphoricons.com](https://phosphoricons.com/)
- **Icon source files:** [phosphor-icons/core](https://github.com/phosphor-icons/core)
- **Rust binding:** [egui-phosphor](https://github.com/amPerl/egui-phosphor). The exact constant names for the installed version are in the [0.14.0 docs](https://docs.rs/egui-phosphor/0.14.0/egui_phosphor/regular/index.html).
- **Name mapping:** the Rust constant is the site name in SCREAMING_SNAKE_CASE, so `drop-half` is `DROP_HALF`. Weights are modules: `egui_phosphor::regular`, `bold`, `fill`, `light`, `thin`, `duotone`.
- **Use:** put the glyph in the text, for example `egui::Button::new(format!("{}  Dry layer", egui_phosphor::regular::DROP_SIMPLE))`.
- **Candidates for the Dry / Rewet buttons:** `sun`, `wind` (drying), `drop`, `drop-half`, `drop-simple` (wet), `stack` (all layers). Hair-dryer (`hair-dryer`) is now on Dry layer, and shower (`shower`) on Rewet.
- **Other options:** egui's built-in symbols (a small set, varies by platform); SVG or PNG art through `egui::Image` and `include_image!` (`egui_extras` is already a dependency); other icon-font crates such as `egui-material-icons`.


**Docking panels** (drag, tab and float panels) will use `egui_dock` or `egui_tiles` when built (see [[Oxide UI Layout]]).

## Mac integration (what egui doesn't do by itself)
| Library | What it does in Oxide | Since |
|---|---|---|
| **muda** | The real **Mac menu bar** at the top of the screen (Oxide · File · Edit · View · Layer · Select · Window · Help), with shortcuts, check marks and live labels | 2026-10-13 |
| **rfd** | Native Mac **Open / Save** dialogs | 2026-10-12 |
| **arboard** | The **Mac clipboard**: copy/paste images to and from other apps | 2026-10-13 |
| **objc2**, **objc2-app-kit**, **objc2-foundation**, **block2** | Direct calls into macOS: **pen pressure, tilt and rotation** from the tablet (winit doesn't pass them on), **opening files from Finder** (double-click, Open With, Dock), naming the app menu | 2026-10-13 |
| `scripts/bundle-macos.sh` | Builds **Oxide.app** (name, icon, file types) with `sips`, `iconutil`, `codesign`, `lsregister` | 2026-10-13 |

## The paint engine (`oxide-engine`, no UI)
| Library | Used for |
|---|---|
| **rayon** | Using every CPU core: compositing, lighting, resampling, selections |
| **serde** + **toml** | Settings and the `.oxide` file's `document.toml` |
| **zip** | The `.oxide` file is a zip (document.toml + raw float layers, relief, masks, palette, reference photo) |

Everything else in the engine is written from scratch: wet/dry paint, pigment mixing (a port of spectral.js, see THIRD-PARTY-NOTICES.md), impasto and lighting, bristle and texture tips, selections, masks, blend modes, the PSD writer.

## Commands and files (`oxide-commands`)
| Library | Used for |
|---|---|
| **plist** | Reading Procreate brush names (binary plists inside .brush / .brushset files) |
| **image**, **png**, **tiff** | Reading images (import, tips, reference photos) and writing PNG / JPEG / BMP / TIFF / WebP exports (16-bit PNG/TIFF too) |
| **serde_json** + **schemars** | Agent commands as JSON, with schemas that describe each tool to AI agents |
| **base64** | Sending snapshots (PNG) to agents |
| **dirs** | Finding `~/Library/Application Support/Oxide/` (settings, brushes, tips, palettes) |

## AI agents (`oxide-agent`)
| Library | Used for |
|---|---|
| **rmcp** | The **MCP server** (`oxide-mcp`) that lets Claude and other agents paint |
| **tokio** | The async runtime rmcp needs |

See [[Oxide AI Agent Control]].

## The four crates
```
oxide-engine    paint engine: canvas, brushes, mixing, impasto, layers, files (no UI)
oxide-commands  every action as data (Command + Session), shared tools, export, import
oxide-app       the egui/eframe desktop app
oxide-agent     oxide-mcp (MCP server) and oxide-run (JSON command runner)
```
The engine knows nothing about the UI, so the same painting code serves the app, the command line, and AI agents.
