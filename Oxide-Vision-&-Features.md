Back to [[Oxide|Home]]

## Inspiration
Natural-media painting apps whose paint behaves like real paint. Oxide aims for that feel in **oils, acrylics, and ink**, rather than the watercolor focus many of them have.

Watercolor is the hardest medium because it needs a real fluid simulation (water flowing through paper, bleeding, granulation). Oils, acrylics, and ink depend mostly on how the brush interacts with the canvas, which is much more achievable. Oxide has a first, simpler take on watercolor (2026-11-30): each stroke settles once when it ends, instead of flowing live. See [[Oxide Watercolor Tool]].

## Oils & acrylics
1. **Paint pickup and smearing.** The brush carries paint, picks up what's already on the canvas, and drags it into the stroke. (Photoshop and PhotoCraft call this the Mixer Brush.)
2. **Pigment-style color mixing.** Blue + yellow should give green, not gray. This uses Kubelka-Munk / spectral mixing.
   - [spectral.js](https://github.com/rvanwijnen/spectral.js) is MIT-licensed and practical to port to Rust.
   - Avoid **Mixbox**, whose license doesn't allow commercial use.
3. **Impasto.** Store a height map alongside the color and light it, so strokes show ridges and catch the light. This is the signature feature that makes it read as "oil paint."
4. **Bristle marks.** Streaks from individual hairs. Start with a texture and refine later.
5. **Drying.** Barely matters. Acrylic dries almost instantly, so a "Dry layer" button is enough. No simulation needed.

## Pen & ink
This is mostly about how the stroke feels:
- Width driven by pressure, with tapered starts and ends
- Line stabilization and smoothing (PhotoCraft uses a "Pulled String" method)
- Nib angle and pen tilt/rotation for calligraphic lines
- Crisp antialiased edges
- Optional extras: ink pooling, paper-grain bite

## Not needed (unlike a Photoshop clone)
PSD editing, adjustment layers, the 67-tool photo toolset, and so on. A painting app needs much less.
