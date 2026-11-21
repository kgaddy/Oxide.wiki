Back to [[Oxide|Home]] · See also [[Oxide Setup]] · [[Oxide Progress]]

How a new version of Oxide is published. This is for the maintainer; you don't need it to use or contribute to Oxide.

Downloads for macOS, Windows and Linux are built by GitHub Actions (`.github/workflows/release.yml`) when you push a version tag.

1. Set the version in `crates/oxide-app/Cargo.toml` (and the other crates, to match), commit and push, and wait for the CI checks to pass.
2. Tag and push: `git tag v0.1.0` then `git push origin v0.1.0`. The tag must match the app's version or the workflow stops.
3. The workflow creates the release (a **pre-release** while the version starts with 0.), with the notes from `.github/release-notes.md` plus GitHub's list of changes, then attaches:
   - `Oxide-<version>-macos-arm64.zip`: `Oxide.app` from `scripts/bundle-macos.sh`, with the wiki pages as its help
   - `Oxide-<version>-windows-x64.zip` and `Oxide-<version>-linux-x64.tar.gz`: `oxide-app`, `oxide-mcp` and `oxide-run`, plus the license files
   - a `.sha256` file for each
4. Open the release on GitHub, check the files, and edit the notes if you want to say more.

To build the same macOS zip by hand: `scripts/bundle-macos.sh`, then `ditto -c -k --keepParent target/release/Oxide.app Oxide-0.1.0-macos-arm64.zip`.

**macOS warning:** the app is only ad-hoc signed, so a downloaded copy shows a Gatekeeper warning (the notes and README explain right-click → Open). Removing it needs an Apple Developer ID (a paid account) and notarization; not done yet. The build is **Apple Silicon only**; an Intel Mac would need a universal build.
