# bstack organization profile

Source for the public [bstack organization profile](https://github.com/bstack-tools).

Edit `profile/README.md` to update the organization overview. Artwork lives in `profile/assets/`, with editable SVG sources alongside the 2× PNGs: a hero, and a card and a four-step strip for ContextLens, each in light/dark and desktop/mobile variants, plus Stacky the mascot.

Regenerate everything with `python3 scripts/build_assets.py` (needs `rsvg-convert` and the macOS Avenir Next and Arial Rounded fonts). Palette: navy `#0B1E4A` and neon green `#39FF88`. Text layout uses glyph widths from `scripts/font_metrics.json`; refresh them with `swift scripts/font_metrics.swift > scripts/font_metrics.json`.

The pictures for [ALL](https://github.com/bstack-tools/all-agent-learning-loop) and [Baton](https://github.com/bstack-tools/baton) are not here: the profile shows them from those repositories, and each one draws its own.

The ContextLens character in `scripts/contextlens-mascot-peek.svg` comes from the [ContextLens](https://github.com/bstack-tools/ContextLens) brand files (MIT).
