# bstack organization profile

Source for the public [bstack organization profile](https://github.com/bstack-tools).

Edit `profile/README.md` to update the organization overview. Artwork lives in `profile/assets/`, with editable SVG sources alongside the 2× PNGs: a hero, a card and a four-step strip per product, each in light/dark and desktop/mobile variants, plus Stacky the mascot.

Regenerate everything with `python3 scripts/build_assets.py` (needs `rsvg-convert` and the macOS Avenir Next and Arial Rounded fonts). Palette: navy `#0B1E4A` and neon green `#39FF88`. Text layout uses glyph widths from `scripts/font_metrics.json`; refresh them with `swift scripts/font_metrics.swift > scripts/font_metrics.json`. `python3 scripts/build_assets.py --all PATH` and `python3 scripts/build_demo.py PATH` make the images for the [ALL](https://github.com/bstack-tools/all-agent-learning-loop) README, in a clone of that repository. They also need `cwebp` and `pip install fonttools`. The animated demo uses the words of a recorded run, shortened.

Baton's pictures are not here: the profile shows them from the [Baton](https://github.com/bstack-tools/baton) repository, which draws its own.

The ContextLens character in `scripts/contextlens-mascot-peek.svg` comes from the [ContextLens](https://github.com/bstack-tools/ContextLens) brand files (MIT).
