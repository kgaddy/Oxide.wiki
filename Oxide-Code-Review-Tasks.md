Back to [[Oxide|Home]] · See also [[Oxide Progress]] · [[Oxide Tech Stack]]

Tasks from the code review on 2026-10-13. It covered the uncommitted work at the time (blend modes, selections, layer masks, copy/paste, about 1,300 lines) and checked the agent command path for crashes. Clippy was clean and all 156 tests passed.

## Bugs

- [x] **A group's blend modes change suddenly below 100% opacity** (`oxide-engine/src/document.rs`, `plan()`)
	- At exactly 100%, a group's layers blend with everything below the group. Below 100%, the group is combined on its own first, so a Multiply layer inside it stops darkening what's underneath. Moving the group opacity slider from 100 to 99 makes the painting jump.
	- **Decision needed:** Photoshop-style "Pass Through", "Isolated", or a setting on each group. Then use the same behavior at every opacity.
- [x] **Merge Down changes how a blended layer looks** (`document.rs`, `merge_down`)
	- The upper layer's blend mode is applied only against the lower layer. Wherever the lower layer is empty, the paint becomes Normal. Example: a Multiply glaze over bare paper turns into solid paint after merging.
	- **Decision needed:** warn or refuse when merging a non-Normal layer onto partly empty paint, or merge against everything below.
	- Add a test at a pixel where the lower layer is empty (the current test only checks where both layers have paint).
- [x] **Fill and Clear ignore Lock Transparency** (`oxide-engine/src/canvas.rs`, `apply_amount`)
	- Brush dabs respect it (no erasing, paint only where paint already is). Fill colors in empty areas and Clear erases anyway.
	- Fix: `apply_to_selection` should check `preserve_alpha`.
- [x] **One crash permanently breaks the MCP server** (`oxide-agent/src/bin/oxide-mcp.rs`, `run`)
	- If a command panics while holding the session lock, the lock is "poisoned" and `lock().expect(...)` then fails on every later tool call.
	- Fix: `lock().unwrap_or_else(|e| e.into_inner())`, plus `catch_unwind` around `execute`.
	- Also: painting runs directly on tokio's async threads; move it into `spawn_blocking`.
- [x] **Selection undo can push out paint undo** (`document.rs`, `set_selection`; `history.rs`)
	- Every selection change stores a full-canvas copy of the selection, 4 bytes per pixel: about 190 MB on an 8000×6000 canvas. A few clicks with the Select tool can drop all painting undo steps from history.
	- Fix: store only the changed area (the union of old and new bounds).
- [x] **`selection_bounds()` makes a 16-bytes-per-pixel temporary copy** (`document.rs`)
	- It converts the selection to RGBA just to reuse `content_bounds`. It runs on every agent `info` call, plus Copy, Fill/Clear and Transform.
	- Fix: scan the selection directly.
- [x] **Clipboard errors are hidden** (`oxide-app/src/app.rs`, `copy()`)
	- `self.error(...)` is immediately followed by `self.info(...)`, which replaces the status message, so a failed copy to the Mac clipboard looks like it worked.

### Fixed 2026-10-13
All 7 bugs fixed; 160 tests pass (4 new), clippy clean.
- **Groups:** Pass Through at every opacity (Kevin's choice). For Normal layers this gives exactly the same result as before; only blend-mode layers inside a faded group change (they now keep blending with what's below).
- **Merge Down:** warns, then merges (Kevin's choice). New `Document::merge_down_changes_look()`. The app shows a status message; the agent's `merge_down` result starts with a warning.
- **Lock Transparency:** Clear (and Cut with a selection) refuses to erase; Fill only recolors existing paint and keeps its coverage.
- **Selection undo:** each step stores only the box where the old or new selection has something.
- **MCP server:** a panicking command now returns a tool error and the server keeps running. **Correction to the review:** `spawn_blocking` was the wrong advice. Testing found that tool calls could already run out of order (e.g. `merge_down` before `add_layer` when an agent sends several calls at once). The server now uses a single-threaded runtime so commands run strictly in arrival order (checked over stdio).

## Smaller issues

- [x] `paste_image` uses `x: usize::MAX / 2` as a hidden "centre it" signal. Replace it with an `Option` for the position, and check that `rgba.len() == w * h * 4`.
- [x] Agent `mask` command: an unknown action on a layer without a mask returns "no mask" instead of "unknown action".
- [x] Painting on a mask that is switched off shows no change on screen. Warn about it, or switch the mask on.
- [x] `set_layer_blend` and `set_selection` repeat the seal/record/seal steps by hand; use `record_alone`.
- [x] Paste followed by an automatic Deselect adds a "Deselect" step between Paste and the transform, so the undo order feels odd.
- [ ] Test ⌘A / ⌘C / ⌘X / ⌘V inside text fields in the running app. They work by inserting fake key events; check them alongside the menu bar's shortcuts.

### Fixed 2026-10-13 (smaller issues)
- `paste_image` now returns false for a wrong-sized image (the app shows an error); both paste paths share `paste_buffers` with an `Option` position instead of the `usize::MAX / 2` signal.
- Agent `mask`: unknown actions are reported first. Mask strokes on a mask that's off still work, but the agent gets a note and the canvas banner says the mask is off.
- `set_layer_blend` uses `record_alone`.
- Paste now deselects *before* pasting, so undo goes Transform → Paste → Deselect.
- Text-field shortcuts: fixed a double paste on the non-Mac path (egui already sends its own Paste event; the app no longer adds a second one). **Still to test by hand on the Mac:** in a text field (e.g. renaming a layer), ⌘A selects all, ⌘C/⌘X copy/cut the text, ⌘V pastes once, and the canvas isn't affected.

## Structure

- [x] Split `oxide-engine/src/document.rs` (2,656 lines) into submodules: `selection`, `masks`, `clipboard`, `groups`, `transform`, `composite`.
	- Done 2026-10-13: `document.rs` (440 lines) keeps the core types, strokes, paper and wet paint; `document/` has `layers`, `select`, `clipboard`, `masks`, `groups`, `transforming`, `undo`, `composite` and `tests`. Public paths unchanged; same 172 functions and 35 tests.
- [ ] Keep an eye on `oxide-commands/src/session.rs` and `oxide-app/src/app.rs` (about 1,100 lines each). Ongoing: split them the same way when they grow.
- [x] ~~Commit the pending work as four commits: blend modes, selections, layer masks, copy/paste.~~ Moot: it was committed together in " group fixes" (cd8163b); splitting it now would mean rewriting history.
- [x] Decide what to do with `crates/oxide-agent/README.md`: move it to the vault, per the documentation rule in `CLAUDE.md`.
	- Done 2026-10-13: merged into [[Oxide AI Agent Control]] → How to use it (tool list updated to 44), and removed from the repo.
