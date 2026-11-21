Back to [[Oxide|Home]] · See also [[Oxide Development Plan]]

Developer environment for Oxide on my Mac (Apple Silicon, arm64).

## Already installed (checked 2026-10-12)
- **Xcode**: compiler tools and Metal (wgpu renders through Metal on macOS)
- **Git**
- **Homebrew**
- **Editors:** VS Code, Zed, Cursor

## To install
### 1. Rust toolchain (rustup)
rustup is the official installer and version manager. It provides `rustc` (compiler), `cargo` (build tool and package manager), and easy updates.

```sh
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
source ~/.cargo/env   # or open a new terminal
```

Verify:
```sh
rustc --version
cargo --version
```

**Gotcha: `command not found: cargo` (2026-10-12).** Terminals and Claude Code sessions opened *before* the install don't know where cargo is. Fix it by opening a new Terminal window, running `source ~/.cargo/env`, or calling it by full path: `~/.cargo/bin/cargo`. The installer adds cargo to the PATH in `~/.zshenv`, so new terminals work automatically.

Use rustup, **not** `brew install rust`. The Homebrew version is harder to keep updated and manage.

Update later with `rustup update`. Oxide needs **Rust 1.88 or newer** (the code uses `if let` chains).

Before a pull request, run `cargo fmt`, `cargo test --workspace` and `cargo clippy --workspace --all-targets -- -D warnings`; CI checks the same on macOS, Windows and Linux. The contribution guide is `CONTRIBUTING.md` in the repository.

- [x] Installed rustup — rustc 1.99.0, cargo 1.99.0, rustup 1.29.1 (2026-10-12)

### 2. Editor support: rust-analyzer
Gives autocomplete, inline errors, and hover docs. Essential while learning.
- **VS Code:** install the **rust-analyzer** extension (plus **CodeLLDB** for step-through debugging)
- **Zed:** Rust support is built in, nothing to install

- [x] Editor set up

## Not needed up front
- **wgpu, egui, and other libraries.** Cargo downloads them automatically on the first build, based on `Cargo.toml`.

## Drawing tablet: XP-Pen ✅ (I own one)
Pen support is a must-have. Needed from milestone 2; a mouse is fine for milestone 1.

**Mac setup**
- [x] Install the latest **XP-Pen driver for macOS** (xp-pen.com → Support → Download, choose my model)
- [x] Grant permissions in System Settings → Privacy & Security: **Accessibility** and **Input Monitoring** for the XP-Pen driver (pressure doesn't work without them)
- [ ] Test pressure in any drawing app to confirm the driver works before blaming Oxide code

**Gotcha: pressure always 0 (2026-10-13).** The tablet is an **XP-Pen 13.3" pen display** (USB name "13.3 inch PenDisplay", vendor UGTABLET). The driver was installed but **not running**, so macOS used its generic tablet support: the pen moves the pointer, clicks only on a hard press, and reports **no pressure**. Oxide's pen log (`OXIDE_PEN_DEBUG=1`) showed ~14,000 pen events, all with pressure 0.000.
- Fix: open **/Applications/XPPen/PenTablet.app** and make sure **PenTablet** and **PenTablet_Driver** are allowed under Accessibility + Input Monitoring.
- It should auto-start at login via `/Library/LaunchAgents/com.ugee.Pentablet2.0.plist`.
- Check: Oxide → Window → Pen settings → "Pressure from the pen" should move.
- Debug: run with `OXIDE_PEN_DEBUG=1 cargo run --release -p oxide-app` to print every pen event.

**Reading pen data in Rust on macOS (research notes, 2026-10-12)**
- The tablet driver sends pressure, tilt, and rotation through standard macOS **tablet events** (`NSEvent` has `pressure`, `tilt`, `rotation`).
- **winit** (the window library under egui) doesn't reliably pass tablet pressure through on macOS. Verify against the current winit version when we get to milestone 2.
- **octotablet** (a cross-platform tablet crate) supports Windows and Linux Wayland only. **macOS is not supported** ("help needed").
- Likely approach: read the `NSEvent` pressure, tilt, and rotation directly with the **objc2 / objc2-app-kit** crates (a local event monitor), behind a small `pen` module so other platforms can plug in later.
- Check how **PhotoCraft** gets pen pressure on macOS first. It supports pressure, tilt, and rotation and is MIT/Apache, so it could be a shortcut.
- [x] Resolve pen input approach (milestone 2): **AppKit `NSEvent` local monitor via objc2** (`crates/oxide-app/src/pen.rs`), built 2026-10-13. If light touches don't register, lower the click/activation pressure in the XP-Pen driver and use Window → Pen settings (Soft curve).

## Learning resources
- *The Rust Programming Language* ("the book"): https://doc.rust-lang.org/book/
- **Rustlings**: small exercises you run in the terminal: https://github.com/rust-lang/rustlings
- egui demo (browse widgets live): https://www.egui.rs
- Learn wgpu tutorial: https://sotrh.github.io/learn-wgpu/

## Code location
Clone it anywhere: `git clone https://github.com/kgaddy/Oxide.git`. The commands below assume you're in that folder (`path/to/Oxide`). Documentation lives in this wiki, not in the repo.


cd path/to/Oxide
cd path/to/Oxide && scripts/bundle-macos.sh --install
cargo run --release -p oxide-app   # fast build for painting (first build ~40 s)
cargo run -p oxide-app             # debug build: quicker to compile, slower to run
## The Oxide app (Oxide.app) ✅ 2026-10-13
To get a real Mac app (Dock, menu bar, Finder and Spotlight say **Oxide**, with its icon; a bare `cargo run` shows "oxide-app" in the Dock):
```sh
cd path/to/Oxide
scripts/bundle-macos.sh --install   # builds release, makes Oxide.app, copies it to ~/Applications
```
- Then open **Oxide** from Spotlight, Launchpad or `~/Applications` (drag it to the Dock to keep it there)
- **Rerun the script after code changes**: the app holds its own copy of the program. `cargo run` still works for quick tests.
- Without `--install` it only builds `target/release/Oxide.app`
- **Icon:** `assets/Oxide.png` (1024×1024, a placeholder rust stroke on charcoal); replace the file and rerun to change it. The script makes the `.icns` with `sips` + `iconutil`.
- Bundle id `com.kevingaddy.oxide`; version from `crates/oxide-app/Cargo.toml`; ad-hoc code signature (fine for this Mac, not for sharing)
- Settings stay in `~/Library/Application Support/Oxide/` either way
- **Help pages** (2026-11-18): the script copies the wiki's `.md` pages (and any pictures the *Using Oxide* pages show) into `Oxide.app/Contents/Resources/help/` for **Help → Oxide Help**. It only reads the wiki. It looks for a wiki clone next to the repo folder (`../Oxide.wiki/Oxide.wiki`); set `OXIDE_WIKI=/path/to/wiki` to use another one. Without a clone, the app's Help offers the online wiki. Rerun the script after editing the wiki to update the app's help. `cargo run` reads the clone directly, and `OXIDE_HELP_DIR` overrides both.
- **`.oxide` files belong to Oxide** (2026-10-13): double-click one in Finder to open it (also starts Oxide), Open With → Oxide, or drop files on the Dock icon. The script declares the file type in Info.plist and registers the app with Finder (`lsregister`).

## Performance benchmark (2026-10-14)
The real app can time itself painting. Run (from the repo, after a release build or `scripts/bundle-macos.sh`):
```sh
OXIDE_BENCH=1 target/release/oxide-app 2>&1 | grep bench
# another brush / size:
OXIDE_BENCH=1 OXIDE_BENCH_PRESET="Bristle Flat" OXIDE_BENCH_SIZE=40 target/release/oxide-app 2>&1 | grep bench
```
A window opens, paints circles at fit, 1×, 2×, 4×, 8× and 16× zoom (a steady speed *on screen*, like a hand, so zoomed in it covers fewer canvas pixels), prints one line per zoom, and quits. It paints on a throwaway canvas.

Columns: **cpu ms** = Oxide's work per frame; **frame ms** = real time between frames (CPU + GPU + display; 8.3 = a 120 Hz display at full speed); **paint ms** = the strokes' share; **dabs/frame**.

**First results (3000 × 2400 canvas, Oils, impasto on, MacBook Pro):** every brush tried (default Oils 14, Bristle Flat 14 and 40, Round 60) held 8.3 ms per frame at every zoom, and painting got cheaper as zoom went up. Fit-to-window was the heaviest (most canvas per hand movement). Kevin saw lag zoomed in with a mouse: it was his custom "test" brush, whose long lift-off and wide spacing made the paint *trail* the cursor (no slowdown at all). Fixed with a live stroke preview, see [[Oxide Brush Engine]] → Lift-off without lag. Code: `oxide-app/src/app/bench.rs` (the benchmark uses the same preview steps as real painting).

Making a release (maintainer only): see [[Oxide Releasing]].
