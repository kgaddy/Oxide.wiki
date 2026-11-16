Back to [[Oxide|Home]] · See also [[Oxide UI Layout]] · [[Oxide Tech Stack]]

Since 2026-10-13, Oxide's look (colors, rounding, spacing, sliders, fonts) comes from a **theme** that can be swapped or edited without touching the code. The layout and controls are the same in every theme.

## Choosing a theme
**View → Theme** lists every theme (a check mark shows the current one). The choice is saved in `settings.toml` (`theme = "Graphite"`).

| Built-in | Look |
|---|---|
| **Graphite** (default) | Clean, modern dark: cool neutral grays, blue accent `#4F8CFF`, soft corners (6 pt widgets, 10 pt windows), thin sliders with a round handle and an accent-filled track, SF Pro 13 pt |
| **Porcelain** | The same, light: white panels on soft gray, accent `#2F6FEB` |
| **Classic** | Oxide's original look (egui's dark style, egui's font) |

## Making your own
**View → Theme → Open Themes Folder** opens `~/Library/Application Support/Oxide/themes/`. The first time, it contains `My Theme.toml` (every setting, starting from Graphite) to edit.

- Every `.toml` file there appears in View → Theme, named after the file.
- **Edits show up live** about a second after you save the file. If the file has a mistake, the status bar says what's wrong and the last good look stays.
- **Start from a built-in theme and list only what changes:**
```toml
base = "Graphite"      # or "Porcelain" or "Classic"

[colors]
accent = "#E8590C"     # orange instead of blue

[shape]
widget_radius = 3
```
- A file with a built-in theme's name (e.g. `Graphite.toml`) replaces that built-in theme.
- **Reload Themes** re-reads the folder (for new files).

## Every setting
Colors are `"#RRGGBB"` or `"#RRGGBBAA"`; sizes are in points.

**`[colors]`**
| Key | What it colors |
|---|---|
| `background` | Side panels, menu bar, status bar |
| `surface` | Floating windows and popups |
| `inset` | Text fields and other sunken areas |
| `workspace` | Around the canvas |
| `widget` / `widget_hover` / `widget_active` | Buttons, slider tracks, checkboxes: idle / under the pointer / pressed |
| `border` | Separators and outlines |
| `text` / `text_weak` | Main text / hints and secondary labels |
| `accent` | Selected items, slider fill, focus, links, transform handles |
| `accent_text` | Text on the accent color |
| `info` / `warning` / `error` | Notes (e.g. "View: rotated"), warnings, errors |

**`[shape]`**
| Key | What it sets |
|---|---|
| `window_radius`, `menu_radius`, `widget_radius` | Corner rounding (whole points, 0 = square) |
| `item_spacing` | Space between widgets, `[horizontal, vertical]` |
| `button_padding` | Space inside buttons, `[horizontal, vertical]` |
| `widget_height` | Minimum height of buttons, sliders, fields |
| `border_width` | Outline width (0 = none) |
| `slider_width`, `slider_rail_height` | Slider length and track thickness |
| `slider_handle` | `"circle"` or `"rect"` |
| `slider_fill` | Fill the track up to the handle with the accent (`true`/`false`) |
| `shadow` | Softness of window/popup shadows (0 = none) |

**`[font]`**
| Key | What it sets |
|---|---|
| `family` | `"system"` (the Mac's SF Pro), `"default"` (egui's font), or a path to a .ttf/.otf file (`~/` works) |
| `weight`, `heading_weight` | For variable fonts like SF Pro: 400 = regular, 600 = semibold |
| `size`, `small_size`, `heading_size`, `monospace_size` | Text sizes |

## How it works (code)
- `oxide-app/src/theme.rs`: the `Theme` type (TOML via serde), the built-in themes, merging a file over its `base`, applying it to egui (`Visuals`, `Spacing`, text styles), and fonts.
- `oxide-app/src/app/theming.rs`: View → Theme menu, switching, the folder, and watching the current file for edits.
- **Fonts:** SF Pro is read from macOS at runtime (`/System/Library/Fonts/SFNS.ttf`), never bundled, so there's no font license to ship. It's a variable font: the theme's weight is set per font through egui's variation coordinates, with a second, heavier copy for headings. egui's own fonts stay behind it for symbols SF Pro lacks (◐ ⏷ ➰). On other systems, or if the file is missing, `"system"` falls back to egui's font.
- UI colors that used to be hard-coded (status bar, warnings, swatch outlines, the workspace, the navigator box, transform handles) now come from the theme. Canvas overlays (brush outline, selection "marching ants", cursor labels) stay black and white on purpose, so they show on any paint.
