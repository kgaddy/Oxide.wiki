Back to [[Oxide|Home]] · See also [[Oxide Code Review Tasks]] · [[Oxide AI Agent Control]] · [[Oxide Tech Stack]]

Plans for publishing and possibly selling Oxide, from a discussion on 2026-10-13. Nothing here is decided yet.

## Status
- **2026-10-13:** ✅ published to a **private** GitHub repo: https://github.com/kgaddy/Oxide (via GitHub Desktop). It goes public only after the checklist below.
- All references to another app were removed from the code (commit `cebaf3a`). Older commits still contain them in comments (8 of the first 10 commits).

## Price
**Idea:** sell it cheap, around **$5**.

**Options discussed:**
| Option | Notes |
|---|---|
| **$5 flat** | Easy impulse buy, but may signal "toy". |
| **Pay what you want, $5 minimum (itch.io)** | ⭐ Recommended first step. Fans can pay more; itch is friendly to early, unpolished software. |
| **$10–15 "early access", higher at 1.0** | Early buyers get a deal and there's room to grow. |

**Competitor prices (2026-10):** another app $89.99 (Pro $149.99), ArtRage Vitae ~$80, Corel Painter (subscription), Procreate $12.99 (iPad only), Krita (free, but not a wet-paint simulator).

**The hook:** AI agents (Claude, etc.) can paint in Oxide through MCP. Market it as "the paint app AI agents can use", not as "a cheaper another app".

## What a sale costs
- **Apple Developer Program: $99/year**, needed to sign and notarize the app. Without it, macOS blocks it ("Apple cannot check it for malware") and most buyers give up. At $5 that's ~25 sales a year just to break even.
- **Store cut:** Mac App Store 15% (small-business rate); Gumroad / Lemon Squeezy / itch.io about 5–10% plus card fees. About **$4 kept per $5 sale**.
- **Sales tax / VAT:** handled by Gumroad, Lemon Squeezy and the App Store.
- **Support:** paying customers expect bug fixes, files that keep opening in new versions, and email replies. This is the real cost; it turns a learning project into an obligation.

## Model: open source + paid app
Open-source the code, and sell the signed, ready-to-run app for convenience (as Krita and Aseprite do in different ways). Most people won't build Rust themselves, and those who do wouldn't have paid anyway. This fits with making the repo public.

## Recommendation (2026-10-13)
**Not yet.** First get it to where a stranger can use it without help:
- [ ] Stable through an hour-long painting session
- [ ] `.oxide` file format stable enough to promise that old files keep opening
- [ ] A short getting-started guide
- [ ] Then: pay-what-you-want on itch.io for a few weeks
- [ ] Pay the $99 for notarization only once people show interest

**Question for Kevin:** keep this a fun learning project, or open to it becoming a small side business? That decides whether the support load is worth it.

## Before going public (or selling)
Not legal advice; these are the checks to do.
- [ ] **Patent search:** [Google Patents](https://patents.google.com) (search the competitor company and its inventors). Building it independently is no defense against a patent. A quick web search found nothing, but it wasn't thorough. Watercolor is out of scope, which helps.
- [ ] **Name check:** "Oxide" is taken in tech (Oxide Computer Company, Oxide Games). Check trademarks before launch; see [[Oxide Name Ideas]].
- [ ] **License:** pick one (recommended **MIT OR Apache-2.0**, the Rust norm; compatible with spectral.js's MIT). Add a `LICENSE` file and `license` fields in the Cargo.toml files.
- [ ] **Third-party code:** spectral.js is credited in `THIRD-PARTY-NOTICES.md`. Confirm no code was copied from PhotoCraft (see [[Oxide PhotoCraft Evaluation]]), or add its notice too.
- [ ] **README:** a public repo needs `README.md` and `LICENSE` in the repo. Add them as exceptions to the docs-in-the-vault rule in `CLAUDE.md`.
- [ ] **Keep `CLAUDE.md` out of the public repo** (it has personal vault paths): `.gitignore` it, or make the paths generic.
- [ ] **Git history:** either publish as is (old commits mention another app in comments; very low risk), or start the public repo from a single fresh commit.
- [ ] Never bundle assets taken from another app (brushes, papers, icons). Today the only image is Oxide's own icon.
- [ ] If you own another app, its license agreement likely forbids reverse engineering. Using the app and reading the manual are fine.
