**Oxide** is a natural-media painting app for macOS, Windows and Linux, written in Rust. It paints oils and acrylics with real pigment mixing, plus ink, pencil, marker, airbrush and engraving-style hatching. AI agents can paint with it too, through its MCP server.

Code and downloads: [github.com/kgaddy/Oxide](https://github.com/kgaddy/Oxide)

## Using Oxide

Start with **[[Tools & Brush Properties|Oxide Tools & Brush Properties]]**: how tools and brushes fit together, and the Brush Creator.

**Settings every tool shares**
- [[Shared Brush Settings|Oxide Shared Brush Settings]]: size, opacity, taper, rough ends, pressure

**Tools** (shortcut in brackets)
- [[Oils & Acrylics|Oxide Oils & Acrylics Tool]] (B): wet paint, loading, oiliness, thickness, paint modes, flat paint
- [[Watercolor|Oxide Watercolor Tool]] (W): transparent washes that settle, darken at the edges, granulate and bleed wet-in-wet
- [[Knife|Oxide Knife Tool]] (K): spreading and scraping paint
- [[Ink|Oxide Ink Tool]] (N): pen and ink
- [[Hatch|Oxide Hatch Tool]] (H): engraving-style hatching between two rails
- [[Pencil|Oxide Pencil Tool]] (P): graphite on the paper's grain
- [[Marker|Oxide Marker Tool]] (M)
- [[Airbrush|Oxide Airbrush Tool]] (U)
- [[Smudge|Oxide Smudge Tool]] (S): pushing and blending paint
- [[Eraser|Oxide Eraser Tool]] (E)
- [[Fill|Oxide Fill Tool]] (F): paint bucket; fills an area bounded by lines on any layer
- [[Picker|Oxide Picker Tool]] (I): picking colors from the painting
- [[Select|Oxide Select Tool]] (L): selections, copy and paste

**The workspace**
- [[UI Layout|Oxide UI Layout]]: the icon rails, popover panels you move and resize, and the Quick section
- [[Paper & Canvas Surfaces|Oxide Paper & Canvas Surfaces]]: textures, depth and light
- [[Cropping|Oxide Cropping]]: cutting the painting down to a box or to the selection
- [[Importing Brushes|Oxide Importing Brushes]]: bringing in Photoshop (.abr), Procreate (.brush, .brushset) and GIMP brushes, or images as tips
- [[Export Formats|Oxide Export Formats]]: PNG, JPEG, TIFF, WebP, layered PSD
- [[Importing .reb Paintings|Oxide Importing REB Paintings]]: opening layered `.reb` paintings, with their wet paint and thickness
- [[Themes|Oxide Themes]]: changing the app's look, or making your own

## AI agents and scripting

- [[AI Agent Control|Oxide AI Agent Control]]: the MCP server and `oxide-run`, so Claude or another agent can paint
- [[Agent Prompts|Oxide Agent Prompts]]: setting up an agent, with example prompts
- [[Recording Workflow|Oxide Recording Workflow]]: record a mark by hand, turn it into a Python function, reuse it
- [[Abstract Generator|Oxide Abstract Generator]]: Python scripts that make random abstract paintings
- [[Abstract Commands|Oxide Abstract Commands]]: every command for those scripts, and what the tests check
- The conductors: [[Abstract2|Oxide Abstract2]] (plants) · [[Abstract3|Oxide Abstract3]] (a forest) · [[Abstract4|Oxide Abstract4]] (marks)

## Developing Oxide

- [[Setup|Oxide Setup]]: installing Rust, building, making Oxide.app, and the checks to run before a pull request
- Contributing: see [CONTRIBUTING.md](https://github.com/kgaddy/Oxide/blob/main/CONTRIBUTING.md) in the repository (build, checks, issue forms, where to start)
- [[Releasing|Oxide Releasing]]: how a new version is tagged and its downloads are built (maintainer notes)
- [[Architecture|Oxide Architecture]]: how the code is organized, with a map of the crates and files
- [[Tech Stack|Oxide Tech Stack]]: the libraries and why they were chosen
- [[Brush Engine|Oxide Brush Engine]]: how brushes, wet paint and pigment mixing work inside
- [[Progress|Oxide Progress]]: the full development log, newest at the bottom
- [[Development Plan|Oxide Development Plan]]: the original milestones
- [[Code Review Tasks|Oxide Code Review Tasks]]: review findings and their status

## Project notes

Background and planning, kept for the record.

- [[Vision & Features|Oxide Vision & Features]]: what Oxide is meant to be
- [[Feature List|Oxide Feature List]]: features by priority, and what's built
