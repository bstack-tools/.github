"""Generate the animated ALL demo: a real run with Claude Code, shortened, as self-contained SVG.

The words come from the recorded run. Text is drawn as outlines, so it looks the same everywhere.
Without animation (reduced motion, or a viewer that ignores CSS) the review step is shown.

Usage: python3 scripts/build_demo.py PATH_TO_ALL      (needs macOS fonts, rsvg-convert, cwebp and `pip install fonttools`)
"""
from pathlib import Path
import subprocess
import sys
import tempfile

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTCollection

from build_assets import (NEON, OUTLINE, background, loopy, palette, rect, svg)

FONTS = '/System/Library/Fonts/'
MONO, MONO_BOLD = (TTCollection(FONTS + 'Menlo.ttc').fonts[i] for i in (0, 1))
DEMI, BOLD = (TTCollection(FONTS + 'Avenir Next.ttc').fonts[i] for i in (2, 0))
WHITE, SOFT, DIM = '#F2F6FF', '#AFC0EA', '#7F93C9'
WINDOW, BAR = '#0A1533', '#13234F'
TOTAL = 23.0
SCENES = [(0, 7.0), (7.0, 15.4), (15.4, 23.0)]
LABELS = ['Correct', 'Approve', 'Remind']


def width(font, s, size):
    cmap, metrics, units = font.getBestCmap(), font['hmtx'], font['head'].unitsPerEm
    return sum(metrics[cmap[ord(c)]][0] for c in s) * size / units


def outline(font, s, x, y, size, fill):
    cmap, metrics, glyphs = font.getBestCmap(), font['hmtx'], font.getGlyphSet()
    k = size / font['head'].unitsPerEm
    pen = SVGPathPen(glyphs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
    for c in s:
        name = cmap[ord(c)]
        glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += metrics[name][0] * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def wrap(s, columns):
    rows, row = [], ''
    for word in s.split():
        if row and len(row) + len(word) + 1 > columns:
            rows.append(row)
            row = word
        else:
            row = f'{row} {word}'.strip()
    return rows + [row]


class Film:
    """Collects elements that appear at a moment, with the CSS that makes them do so."""

    def __init__(self):
        self.css, self.count = [], 0

    def shown(self, body, start, end, still, soft=.25):
        """Visible from start to end. `still` says whether it is drawn when nothing animates."""
        self.count += 1
        name, a, b, fade = f'a{self.count}', start / TOTAL * 100, end / TOTAL * 100, (soft or .01) / TOTAL * 100
        frames = '0%{opacity:1}' if start == 0 else f'0%,{a:.2f}%{{opacity:0}}{a + fade:.2f}%{{opacity:1}}'
        frames += f'{b - fade:.2f}%{{opacity:1}}' + (f'{b:.2f}%,100%{{opacity:0}}' if end < TOTAL else '100%{opacity:0}')
        self.css.append(f'@keyframes {name}{{{frames}}}.{name}{{animation-name:{name}}}')
        return f'<g class="m {name}" opacity="{1 if still else 0}">{body}</g>'

    def typed(self, body, x, y, w, h, start, seconds, letters, cover, lead=0):
        """The text is uncovered from left to right, one letter at a time."""
        self.count += 1
        name, a, b = f'a{self.count}', start / TOTAL * 100, (start + seconds) / TOTAL * 100
        self.css.append(f'@keyframes {name}{{0%,{a:.2f}%{{transform:none;animation-timing-function:steps({letters})}}'
                        f'{b:.2f}%,100%{{transform:translateX({w:.0f}px)}}}}.{name}{{animation-name:{name}}}')
        clip = f'c{self.count}'
        return (f'<clipPath id="{clip}"><rect x="{x - 4}" y="{y}" width="{w + 8:.0f}" height="{h}"/></clipPath>'
                f'<g clip-path="url(#{clip})">{body}<g class="m cover {name}">{rect(x, y, f"{w + 8:.0f}", h, cover, 0)}'
                f'{self.shown(rect(x, y + 5, 11, h - 10, NEON, 2), start - lead, start + seconds + .1, False, 0)}</g></g>')


def demo(dark, mobile):
    p, film = palette(dark), Film()
    if mobile:
        w, h, size, row, wx, wy, ww, pad = 720, 860, 25, 39, 28, 116, 664, 32
    else:
        w, h, size, row, wx, wy, ww, pad = 1280, 720, 23, 37, 70, 112, 1140, 44
    wh = h - wy - (28 if mobile else 48)
    x, top, inside = wx + pad, wy + 62 + (42 if mobile else 48), ww - 2 * pad
    columns = int(inside / width(MONO, 'M', size))
    body = background(w, h, p, w / 2, h * .55, w * .62)

    # the three steps, above the window
    gap, sizes = 16, 21 if not mobile else 22
    widths = [width(BOLD, f'{i + 1}  {label}', sizes) + 46 for i, label in enumerate(LABELS)]
    cx = (w - sum(widths) - gap * 2) / 2
    for i, label in enumerate(LABELS):
        t = f'{i + 1}  {label}'
        body += rect(cx, 38, widths[i], 46, p['chip'], 23, f'fill-opacity="{p["chip_op"]}" stroke="{p["edge"]}" stroke-opacity="{p["edge_op"]}"')
        body += outline(BOLD, t, cx + 23, 68.5, sizes, p['muted'])
        lit = rect(cx, 38, widths[i], 46, NEON, 23, f'stroke="{OUTLINE}" stroke-width="{0 if dark else 3}"') + outline(BOLD, t, cx + 23, 68.5, sizes, OUTLINE)
        body += film.shown(lit, *SCENES[i], still=i == 1)
        cx += widths[i] + gap

    # the window
    body += rect(wx, wy + 14, ww, wh, '#040A1E' if dark else '#1B3A8A', 24, f'opacity="{.45 if dark else .16}"')
    body += rect(wx, wy, ww, wh, WINDOW, 24, f'stroke="{"#2A3F7D" if dark else OUTLINE}" stroke-width="3"')
    body += f'<path d="M{wx+1.5} {wy+62} V{wy+24} a22.5 22.5 0 0 1 22.5 -22.5 H{wx+ww-24} a22.5 22.5 0 0 1 22.5 22.5 V{wy+62}Z" fill="{BAR}"/>'
    for i, c in enumerate([NEON, '#7FA4FF', '#3D63C9']):
        body += f'<circle cx="{wx + 32 + i * 24}" cy="{wy + 32}" r="7.5" fill="{c}"/>'

    def title(s):
        return outline(DEMI, s, wx + ww / 2 - width(DEMI, s, 20) / 2, wy + 39, 20, SOFT)

    def lines(rows, y, fill, indent=0, font=MONO):
        return ''.join(outline(font, r, x + indent, y + i * row, size, fill) for i, r in enumerate(rows)), y + len(rows) * row

    char = width(MONO, 'M', size)

    def prompt(s, y, start, seconds):
        """What the person types, uncovered row by row."""
        rows, out = wrap(s, columns - 2), outline(MONO_BOLD, '>', x, y, size, NEON)
        letters = sum(map(len, rows))
        for r in rows:
            part = seconds * len(r) / letters
            out += film.typed(outline(MONO_BOLD, r, x + 2 * char, y, size, WHITE), x + 2 * char, y - size - 3, len(r) * char, size + 13, start, part, len(r), WINDOW, .5 if r is rows[0] else 0)
            start, y = start + part, y + row
        return out, y

    def reply(s, y, fill=SOFT):
        rows = wrap(s, columns - 2)
        dot = f'<circle cx="{x + 7}" cy="{y - size * .34}" r="6" fill="{"#7FA4FF" if fill == SOFT else NEON}"/>'
        out, y = lines(rows, y, fill, 2 * char)
        return dot + out, y

    # 1. the correction
    a, b = SCENES[0]
    scene, y = title('Claude Code'), top
    out, y = prompt('You forgot to keep the click handler on the card when you added sale prices.', y, a + .3, 1.7)
    scene += out
    out, y = reply('The card click handler is back, so clicking a card calls onOpen with the product id again. npm test passes all 3 tests.', y + 24)
    scene += film.shown(out, a + 2.4, b, False)
    out, y = reply('ALL has a lesson for you to confirm. Run: bstack-all review', y + 24, NEON)
    scene += film.shown(out, a + 3.8, b, False)
    body += film.shown(scene, a, b, False)

    # 2. the review
    a, b = SCENES[1]
    scene, y = title('Terminal'), top
    scene += outline(MONO_BOLD, '$', x, y, size, NEON) + outline(MONO_BOLD, 'bstack-all review', x + 2 * char, y, size, WHITE)
    y += row + (14 if mobile else 12)
    at = a + .9
    fields = [('What went wrong', 'The card click handler (onClick calling onOpen with the product id) was dropped from card() when sale prices were added.'),
              ('How it stays fixed', 'card.test.js now clicks a card and checks onOpen receives the product id. Keep that test passing when card() changes.')]
    if not mobile:
        fields.append(('Evidence it gave', 'npm test: 3 tests, 3 passed, 0 failed'))
    for name, value in fields:
        head, y = lines([name], y, NEON)
        text_, y = lines(wrap(value, columns - 2), y, WHITE, 2 * char)
        scene += film.shown(head + text_, at, b, True)
        at, y = at + .9, y + (8 if mobile else 4)
    y += 10
    ask = 'Is it fixed? [y] yes, keep the lesson:' if not mobile else 'Is it fixed? [y] yes, keep it:'
    scene += film.shown(outline(MONO, ask, x, y, size, SOFT), at, b, True)
    kx = x + (len(ask) + 1) * char
    key = rect(kx - 4, y - size - 4, 36, size + 16, NEON, 8) + outline(MONO_BOLD, 'y', kx + 14 - char / 2, y, size, OUTLINE)
    scene += film.shown(key, at + 1.1, b, True)
    out, y = lines(wrap('Kept. Your agent will be reminded when a prompt touches this.', columns), y + row + 8, NEON, font=MONO_BOLD)
    scene += film.shown(out, at + 1.7, b, True)
    body += film.shown(scene, a, b, True)

    # 3. the reminder, in a new session
    a, b = SCENES[2]
    scene, y = title('Claude Code: a new session'), top
    out, y = prompt('Rewrite the product card from scratch as a class called ProductCard.', y, a + .5, 2.2)
    scene += out
    y += 6 if not mobile else 4
    card_x, face = x, 104 if not mobile else 92
    inner = card_x + face + 26
    note = wrap('card.test.js now clicks a card and checks onOpen receives the product id. Keep that test passing when card() changes.', int((x + inside - inner - 16) / char))
    ch = max(face + 26, 40 + (len(note) + 1) * row)
    card = rect(card_x, y, inside, ch, NEON, 18, f'fill-opacity=".10" stroke="{NEON}" stroke-width="2.5"')
    card += loopy(card_x + 12, y + (ch - face) / 2, face / 220)
    card += outline(BOLD, 'ALL reminds your agent', inner, y + 44, 24, NEON)
    card += ''.join(outline(MONO, r, inner, y + 44 + (i + 1) * row, size, WHITE) for i, r in enumerate(note))
    scene += film.shown(card, a + 3.0, b, False)
    out, y = reply('I rewrote card.js as a ProductCard class. All 3 tests pass.', y + ch + 50)
    scene += film.shown(out, a + 4.4, b, False)
    out, y = reply('Clicking a card still calls onOpen with the product id.', y + 20, NEON)
    scene += film.shown(out, a + 5.2, b, False)
    body += film.shown(scene, a, b, False)

    style = (f'<style>.cover{{opacity:0}}@media (prefers-reduced-motion:no-preference){{.cover{{opacity:1}}.m{{animation:{TOTAL:g}s linear infinite}}'
             + ''.join(film.css) + '}</style>')
    return svg(w, h, style + body, 'ALL in a real run with Claude Code, shortened.',
               'You tell your agent it dropped a click handler. It fixes the card, and ALL shows you the lesson. You press y to keep it. '
               'In a new session you ask for the card to be rewritten, ALL reminds the agent, and the click handler stays.')


if __name__ == '__main__':
    out = Path(sys.argv[1]) / 'docs' / 'media' / 'readme'
    out.mkdir(parents=True, exist_ok=True)
    for mobile in (False, True):
        for dark in (False, True):
            path = out / f'demo{"-mobile" if mobile else ""}-{"dark" if dark else "light"}.svg'
            path.write_text(demo(dark, mobile))
            png = Path(tempfile.gettempdir()) / (path.stem + '.png')  # the still, for people who turn motion off
            subprocess.run(['rsvg-convert', '-z', '2', str(path), '-o', str(png)], check=True)
            subprocess.run(['cwebp', '-quiet', '-q', '90', str(png), '-o', str(out / path.name.replace('demo', 'still').replace('.svg', '.webp'))], check=True)
            print(path.name, path.stat().st_size // 1024, 'KB')
