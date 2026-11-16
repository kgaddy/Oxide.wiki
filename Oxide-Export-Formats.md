Back to [[Oxide|Home]] · See also [[Oxide Feature List]] · [[Oxide Progress]]

**Status:** ✅ built 2026-10-13: PNG, JPEG, BMP, TIFF, WebP (lossless), layered PSD; transparency, 8/16-bit, DPI, export dialog. Not yet: lossy WebP, ICC profiles, PSD masks/import, height map EXR. See [[Oxide Progress]].

## Formats to support (Kevin's list, from another app)
| Format | another app behavior | Oxide plan |
|---|---|---|
| **PNG** | Full transparency by hiding the background canvas (paper) layer | Option **"Include paper"** on/off. Off → transparent wherever there's no paint (alpha kept, edges unpremultiplied correctly). Optional 16-bit. |
| **JPEG** | Adjustable quality 0–100; custom background color for transparent areas | **Quality slider** (default 90) + **background color** (default: paper color) used where the painting is transparent. JPEG has no alpha. |
| **Bitmap (.bmp)** | Raster image format | Flattened 8-bit RGB(A). Simple. |
| **TIFF (.tif)** | High-resolution raster, large or unlimited print sizes | Flattened, with alpha optional. **8- or 16-bit** (we store floats, so 16-bit keeps smooth gradients for print). Compressed (LZW/Deflate). |
| **WebP** | Modern web-optimized format | Lossless WebP via the `image` crate. **Lossy WebP with a quality slider** needs the `webp` crate (wraps Google's libwebp C library), so decide whether that's worth a C dependency. |
| **Photoshop (.psd)** | Preserves layers, masks, color data (advanced options in Pro) | **Layered PSD:** each Oxide layer becomes a PSD layer with name, opacity, visibility, and transparency. Paper becomes a bottom "Paper" layer (or is left out when "Include paper" is off). Plus the flattened composite image PSD requires. Masks: Oxide has no masks yet; add when masks exist. |

## Notes on how to build it
- **Engine:** add `Document::composite_rgba(region, include_paper) -> RGBA` that returns real transparency (today's `composite_rgba8` always includes the opaque paper). Wet + dry buffers are flattened as you see them.
- **Bit depth:** Oxide stores 32-bit float pixels, so 16-bit exports (PNG/TIFF/PSD) are possible without quality loss. Offer **8-bit (default) / 16-bit**.
- **Libraries:**
  - The `image` crate (already used) can write PNG, JPEG (quality setting), BMP, TIFF, and lossless WebP. Just enable the `bmp`, `tiff`, and `webp` features.
  - **PSD:** no solid Rust PSD *writer* exists. Options:
    1. Write our own minimal PSD writer. The format is publicly documented: header → color mode → image resources → **layer & mask info** (per-layer channels, raw or RLE) → merged image. Roughly a few hundred lines and a good Rust learning exercise.
    2. **Borrow PhotoCraft's PSD/PSB code.** It reads *and writes* PSD and is MIT/Apache-licensed, so we can reuse it with its notice (see [[Oxide PhotoCraft Evaluation]]). Probably the fastest path to a correct file.
  - Test PSD output by opening it in Photoshop/Photopea/GIMP/Krita.
- **Color data:** sRGB for now; embed an sRGB ICC profile in PNG/TIFF/PSD/JPEG so other apps show the same colors. Real color management is a later feature.
- **Print size:** TIFF and PSD can carry **DPI** (e.g. 300) so print size is right. Add a DPI field to the export dialog (and later to the canvas size dialog).

## Export dialog (UI)
**File → Export…** (⇧⌘E) opens a dialog instead of going straight to a save panel:
- **Format** dropdown: PNG, JPEG, BMP, TIFF, WebP, PSD
- Options that change by format:
  - PNG / TIFF / WebP / PSD: **Include paper** (on = opaque; off = transparent background)
  - JPEG: **Quality** slider, **Background color** for transparent areas
  - PNG / TIFF / PSD: **Bit depth** 8 / 16
  - TIFF / PSD: **DPI**
  - WebP: Lossless / Quality (if lossy support is added)
- Remembers the last format and options
- **Export** → native save dialog with the right file extension

## Order to build
1. `composite_rgba` with transparency + export dialog + PNG/JPEG/BMP/TIFF/WebP (lossless) via `image`
2. 16-bit PNG/TIFF + DPI + ICC profile
3. Layered PSD (borrow from PhotoCraft or write our own), verified in Photoshop/Photopea
4. Later: PSD masks (once Oxide has masks), lossy WebP, height map EXR (once impasto exists, a another app feature), PSD import
