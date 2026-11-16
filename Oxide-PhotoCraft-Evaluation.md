Back to [[Oxide|Home]]

[PhotoCraft](https://github.com/storytold/photocraft) is an open-source, from-scratch Rust reimplementation of Photoshop. I reviewed it on 2026-10-12 as a possible base for Oxide.

## What PhotoCraft is
- 100% Rust, split into 24 crates; ~1,900 commits, ~54k stars, early alpha
- GPU rendering with **wgpu** (Metal, Vulkan, DX12, WebGPU) plus a CPU reference renderer; **egui** UI
- Copy-on-write sparse 256² tiles (cheap undo, big canvases)
- Desktop (macOS, Windows, Linux) plus a WebAssembly browser build
- Dab-based brush engine (Photoshop style): shape and color dynamics, scattering, texture, wet edges, smoothing (Pulled String), pressure, tilt, and rotation. Added a Mixer Brush in 0.5.0.
- Reads and writes PSD/PSB, Krita .kra, OpenRaster, PNG, TIFF, and EXR
- **License: MIT or Apache-2.0.** I can fork, modify, sell, and copy code if I keep the notice.

## Option 1: Plugin. ❌ Not possible
Plugin ABI v1 (`docs/plugins.md`) is **filter-only**:
- A WASM module receives one layer's pixels, modifies them once, and returns them
- No pen or mouse events, so it can't be a brush or tool
- No per-frame or continuous running, and no state between calls
- Can't create layers, no GPU access (runs in the wasmi interpreter)
- Tool and panel plugins are "not in v1." The roadmap lists plugins at ~15% and waiting on owner decisions.

A plugin could only do a one-shot "make it look painted" filter, not real painting.

## Option 2: Fork. Possible but a poor fit for me
- Gains: GPU pipeline, tiles and undo, tablet input, file formats, and UI already exist
- Costs: a huge codebase that's hard to learn Rust in, mostly Photoshop features I don't need, and constant merge work because upstream moves daily
- If done: keep changes isolated (a new `wetpaint` crate, a new tool, a new layer type) to limit merge conflicts

## Option 3: Start from scratch. ✅ Chosen
- Better for **learning Rust**, since I write the code myself
- The core (the paint engine) is small and shows results quickly
- Use the **same stack (wgpu + egui)** so PhotoCraft stays readable as a reference
- **Borrow** from PhotoCraft where it saves time: tablet/pen input (pen pressure is a known pain point in Rust), tiled canvas, undo, file I/O
- Build the paint engine as its own library crate so it could later go into a PhotoCraft fork or be contributed upstream

## Other references
- **Krita** and **MyPaint/libmypaint** have some wet-paint features, but they're GPL. Fine for study; copying code would force Oxide to be GPL.
