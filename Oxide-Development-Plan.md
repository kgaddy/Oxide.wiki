Back to [[Oxide|Home]]

Each step teaches some Rust and ends with something I can paint with.

## Stack
Full details (every library and what it's for): [[Oxide Tech Stack]].
- **Rust** (cargo workspace)
- **wgpu** for GPU rendering
- **egui** for the UI
- Pen/tablet input: **XP-Pen** tablet (owned). octotablet doesn't support macOS, so the likely route is reading `NSEvent` pressure and tilt via objc2, or copying PhotoCraft's approach. See [[Oxide Setup]].
- Code lives at `/Users/kevingaddy/Documents/Rust/Oxide` (outside the vault)

## Milestones
1. **Window + canvas.** Draw with the mouse using a hard round brush. Learn Rust basics and the wgpu/egui setup. ✅ First version done 2026-10-12 (see [[Oxide Progress]])
2. **Pen pressure + smoothing.** The first real pen tool. ✅ Pressure, tilt, rotation, pressure curve done 2026-10-13 (NSEvent monitor). Smoothing still to do.
3. **Ink strokes done right.** Tapering, nib angle and tilt, stabilization.
4. **Wet paint.** The brush carries paint and smears what's already on the canvas. ✅ First version 2026-10-12 (loading, oiliness, dirty brush, smudge, oil and acrylic presets)
5. **Pigment mixing.** Port the spectral.js / Kubelka-Munk approach to Rust. ✅ Done 2026-10-13 (+ Natural Colors toggle)
6. ✅ **Impasto.** Height map plus lighting. The "oil paint" moment. (2026-10-13; see [[Oxide Progress]])
7. **App basics.** ✅ Layers, undo/redo, save/open (.oxide), export PNG, import image, iterative save, all done 2026-10-12.

## Architecture idea
- `oxide-engine`: library crate with the canvas, brushes, mixing, and impasto. No UI dependencies.
- `oxide-app`: the egui/wgpu desktop app that uses the engine.

## Before picking a final name
Check crates.io, GitHub, and the app stores for "Oxide" conflicts. See [[Oxide Name Ideas]].
