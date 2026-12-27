"""Generate the bstack organization profile artwork.

Original, self-contained SVG sources rendered to 2x PNGs with `rsvg-convert`.
Palette: navy + neon green. ContextLens keeps its own blues. Mascot: Stacky, a little block stack with a sprout.
The ContextLens character is reused from the ContextLens repository (MIT, including branding).

Usage: python3 scripts/build_assets.py
"""
from pathlib import Path
from html import escape
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'profile' / 'assets'
LENS_WORDMARK = Path(__file__).resolve().parent / 'contextlens-wordmark.svg'  # ContextLens Brand/wordmark.svg (MIT)
LENS_MASCOT = Path(__file__).resolve().parent / 'contextlens-mascot-peek.svg'  # ContextLens Brand/mascot-peek.svg (MIT)

SANS = "Avenir Next,Avenir,Helvetica Neue,Arial,sans-serif"
ROUND = "Arial Rounded MT Bold,Avenir Next,Arial,sans-serif"

NAVY = '#0B1E4A'
OUTLINE = '#0A1A3F'
NEON = '#39FF88'
BLUSH = '#FF8FB1'

# ContextLens has its own colours, from Brand/readme/render.swift in its repository
LENS_INK, LENS_BLUE, LENS_SKY, LENS_RED = '#1E2A5A', '#4580DB', '#87BFFF', '#F55C66'


def palette(dark):
    if dark:
        return dict(dark=True, bg1='#060E29', bg2='#12296A', ink='#F2F6FF', muted='#AFC0EA', eyebrow=NEON,
                    card='#FFFFFF', card_op=.06, edge='#FFFFFF', edge_op=.14, shadow='#000000', shadow_op=.25,
                    ring=NEON, ring_op=.05, chip='#FFFFFF', chip_op=.08, chip_ink='#E6EEFF', dot='#FFFFFF', dot_op=.07)
    return dict(dark=False, bg1='#F4FFF9', bg2='#DCE7FF', ink=NAVY, muted='#4A5B85', eyebrow='#078A47',
                card='#FFFFFF', card_op=.78, edge='#FFFFFF', edge_op=.95, shadow='#1B3A8A', shadow_op=.09,
                ring='#FFFFFF', ring_op=.45, chip='#FFFFFF', chip_op=.85, chip_ink=NAVY, dot=NAVY, dot_op=.07)


def lens_palette(dark):
    if dark:
        return dict(dark=True, bg1='#0E152E', bg2='#1F2E5E', ink='#F7FAFF', muted='#B8D1F5', accent=LENS_SKY, back='#0E152E',
                    card='#FFFFFF', card_op=.06, edge='#FFFFFF', edge_op=.13, shadow='#000000', shadow_op=.22,
                    ring='#8CC2FF', ring_op=.07, chip='#FFFFFF', chip_op=.06, chip_ink='#F7FAFF')
    return dict(dark=False, bg1='#F6FBFF', bg2='#C9E0FF', ink=LENS_INK, muted='#4D638C', accent=LENS_BLUE, back='#F6FBFF',
                card='#FFFFFF', card_op=.66, edge='#FFFFFF', edge_op=.9, shadow='#4A7AB8', shadow_op=.10,
                ring='#FFFFFF', ring_op=.34, chip='#FFFFFF', chip_op=.66, chip_ink=LENS_INK)


# ---------------------------------------------------------------- primitives

def text(x, y, s, size, fill, weight=500, family=SANS, track=None, anchor='start', extra=''):
    t = f' letter-spacing="{track}"' if track is not None else ''
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{t}{extra}>{escape(s)}</text>')


def rect(x, y, w, h, fill, rx=16, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'


METRICS = json.loads((Path(__file__).resolve().parent / 'font_metrics.json').read_text())


def text_width(s, size, weight=600, track=0):
    """Exact advance width from CoreText metrics (scripts/font_metrics.swift)."""
    table = METRICS[str(weight)]
    return sum(table.get(c, .6) for c in s) * size + track * max(len(s) - 1, 0)


def sparkle(x, y, r, fill, op=1):
    k = r * .28
    d = f'M{x} {y-r} Q{x+k} {y-k} {x+r} {y} Q{x+k} {y+k} {x} {y+r} Q{x-k} {y+k} {x-r} {y} Q{x-k} {y-k} {x} {y-r}Z'
    return f'<path d="{d}" fill="{fill}" opacity="{op}"/>'


def check(x, y, s, color, width=4):
    return (f'<path d="M{x} {y} l{s*.35} {s*.35} l{s*.65} {-s*.7}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')


def glass(x, y, w, h, p, rx=28):
    return (rect(x, y + 8, w, h, p['shadow'], rx, f'opacity="{p["shadow_op"]}"') +
            rect(x, y, w, h, p['card'], rx, f'fill-opacity="{p["card_op"]}"') +
            rect(x + .5, y + .5, w - 1, h - 1, 'none', rx, f'stroke="{p["edge"]}" stroke-opacity="{p["edge_op"]}" stroke-width="1.5"'))


def chips(x, y, labels, p, size=19, gap=12, h=44, dot=True):
    out = ''
    for label in labels:
        w = text_width(label, size, 600) + 44 + (16 if dot else 0)
        out += rect(x, y, w, h, p['chip'], h / 2, f'fill-opacity="{p["chip_op"]}" stroke="{p["edge"]}" stroke-opacity="{p["edge_op"]}"')
        tx = x + 22
        if dot:
            out += f'<circle cx="{x+24}" cy="{y+h/2}" r="5.5" fill="{NEON}" stroke="{OUTLINE}" stroke-width="{0 if p["dark"] else 1.6}"/>'
            tx += 16
        out += text(tx, y + h / 2 + size * .36, label, size, p['chip_ink'], 600)
        x += w + gap
    return out


def background(w, h, p, ring_cx, ring_cy, ring_r):
    body = (f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p["bg1"]}"/>'
            f'<stop offset="1" stop-color="{p["bg2"]}"/></linearGradient>'
            f'<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{NEON}" stop-opacity="{.22 if p["dark"] else .30}"/>'
            f'<stop offset="1" stop-color="{NEON}" stop-opacity="0"/></radialGradient>'
            f'<pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.6" fill="{p["dot"]}" fill-opacity="{p["dot_op"]}"/></pattern>'
            f'<filter id="neonglow" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="9" result="b"/>'
            f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
    body += rect(0, 0, w, h, 'url(#bg)', 0)
    body += rect(0, 0, w, h, 'url(#dots)', 0)
    for i, r in enumerate([ring_r, ring_r * .78]):
        body += f'<circle cx="{ring_cx}" cy="{ring_cy}" r="{r}" fill="{p["ring"]}" fill-opacity="{p["ring_op"] * (1 + i * .6):.3f}"/>'
    body += f'<circle cx="{ring_cx}" cy="{ring_cy}" r="{ring_r * .62}" fill="url(#glow)"/>'
    return body


def svg(w, h, body, title, desc, rx=28):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>'
            f'<defs><clipPath id="bounds"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath></defs>'
            f'<g clip-path="url(#bounds)">{body}</g></svg>')


# ---------------------------------------------------------------- characters

def stacky(x, y, s, wave=False, sticker=False, wink=False):
    """Stacky: a neon block head on a navy block body, with a sprout. Drawn in a 200x200 box."""
    o = OUTLINE
    shapes = [  # bottom, middle, head
        ('rect', 30, 140, 140, 40, 16, '#14307A'),
        ('rect', 42, 108, 116, 40, 15, '#2449B0'),
        ('rect', 32, 38, 136, 82, 32, NEON),
    ]
    g = ''
    if sticker:  # white die-cut border so the character reads on any background
        for _, rx_, ry_, rw, rh, rr, _c in shapes:
            g += rect(rx_, ry_, rw, rh, '#FFFFFF', rr, 'stroke="#FFFFFF" stroke-width="22" stroke-linejoin="round"')
        g += '<path d="M100 40 C100 28 100 22 100 16" stroke="#fff" stroke-width="22" stroke-linecap="round"/>'
        g += '<ellipse cx="82" cy="14" rx="18" ry="11" fill="#fff" stroke="#fff" stroke-width="16"/><ellipse cx="118" cy="10" rx="18" ry="11" fill="#fff" stroke="#fff" stroke-width="16"/>'
        if wave:
            g += '<path d="M158 122 Q178 112 182 86" stroke="#fff" stroke-width="28" stroke-linecap="round" fill="none"/>'
    else:
        g += '<ellipse cx="100" cy="192" rx="70" ry="7" fill="#0A1A3F" opacity=".16"/>'
    # sprout
    g += f'<path d="M100 40 C100 30 101 24 100 18" stroke="{o}" stroke-width="5" stroke-linecap="round" fill="none"/>'
    g += f'<path d="M100 20 C92 6 74 6 66 14 C76 24 92 26 100 20Z" fill="{NEON}" stroke="{o}" stroke-width="4.5" stroke-linejoin="round"/>'
    g += f'<path d="M101 18 C110 2 130 0 138 8 C128 20 110 22 101 18Z" fill="{NEON}" stroke="{o}" stroke-width="4.5" stroke-linejoin="round"/>'
    # arm(s)
    if wave:
        g += f'<path d="M156 124 Q176 114 180 90" stroke="{o}" stroke-width="13" stroke-linecap="round" fill="none"/>'
        g += f'<path d="M156 124 Q176 114 180 90" stroke="#2449B0" stroke-width="6" stroke-linecap="round" fill="none"/>'
        g += f'<path d="M172 70 q6 -6 12 -4 M186 76 q8 -2 10 4" stroke="{NEON}" stroke-width="4" stroke-linecap="round" fill="none"/>'
    # blocks
    for _, rx_, ry_, rw, rh, rr, c in shapes:
        g += rect(rx_, ry_, rw, rh, c, rr, f'stroke="{o}" stroke-width="6"')
    # body details: terminal dots + a code bar
    for i, c in enumerate([NEON, '#7FA4FF', '#7FA4FF']):
        g += f'<circle cx="{62 + i * 13}" cy="128" r="4" fill="{c}"/>'
    g += rect(104, 124, 38, 8, '#7FA4FF', 4, 'opacity=".7"')
    g += rect(48, 156, 56, 7, '#3D63C9', 3.5) + rect(112, 156, 30, 7, NEON, 3.5, 'opacity=".9"')
    # head shine
    g += '<path d="M48 70 Q50 52 70 48" stroke="#fff" stroke-width="7" stroke-linecap="round" fill="none" opacity=".75"/>'
    # face
    g += f'<ellipse cx="78" cy="78" rx="7.5" ry="10" fill="{o}"/><circle cx="80.8" cy="73.6" r="2.9" fill="#fff"/>'
    if wink:
        g += f'<path d="M114 80 q8 -9 16 0" stroke="{o}" stroke-width="5" stroke-linecap="round" fill="none"/>'
    else:
        g += f'<ellipse cx="122" cy="78" rx="7.5" ry="10" fill="{o}"/><circle cx="124.8" cy="73.6" r="2.9" fill="#fff"/>'
    g += f'<ellipse cx="60" cy="94" rx="10" ry="5.5" fill="{BLUSH}" opacity=".9"/><ellipse cx="140" cy="94" rx="10" ry="5.5" fill="{BLUSH}" opacity=".9"/>'
    g += f'<path d="M91 92 Q100 103 109 92" stroke="{o}" stroke-width="5" stroke-linecap="round" fill="none"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def lens_mascot(x, y, size):
    src = LENS_MASCOT.read_text()
    inner = re.sub(r'^<svg[^>]*>|</svg>\s*$', '', src.strip())
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="10 16 80 80">{inner}</svg>'


def tile(x, y, size, p, inner):
    r = size * .24
    g = ('<defs><linearGradient id="tilefill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F2FFF8"/>'
         '<stop offset="1" stop-color="#A8F5C9"/></linearGradient></defs>')
    g += rect(x, y + 14, size, size, '#0A1A3F', r, f'opacity="{.35 if p["dark"] else .10}"')
    g += rect(x, y, size, size, 'url(#tilefill)', r, 'stroke="#FFFFFF" stroke-width="7"')
    return g + inner


def bubble(x, y, label, size, p, tail='left', neon=False):
    w = text_width(label, size, 'round') + 40
    h = size + 26
    fill = NEON if neon else '#FFFFFF'
    g = rect(x, y + 5, w, h, '#0A1A3F', h / 2, f'opacity="{.3 if p["dark"] else .1}"')
    if tail == 'left':
        g += f'<path d="M{x+18} {y+h-6} L{x+4} {y+h+12} L{x+34} {y+h-4}Z" fill="{fill}" stroke="{OUTLINE}" stroke-width="3.5" stroke-linejoin="round"/>'
    else:
        g += f'<path d="M{x+w-18} {y+h-6} L{x+w-4} {y+h+12} L{x+w-34} {y+h-4}Z" fill="{fill}" stroke="{OUTLINE}" stroke-width="3.5" stroke-linejoin="round"/>'
    g += rect(x, y, w, h, fill, h / 2, f'stroke="{OUTLINE}" stroke-width="3.5"')
    g += f'<rect x="{x+3}" y="{y+h-12}" width="{w-6}" height="10" fill="{fill}"/>' if False else ''
    g += text(x + w / 2, y + h / 2 + size * .36, label, size, OUTLINE, 700, ROUND, anchor='middle')
    return g


def sticker_note(x, y, tag, label, p, size=17):
    w = text_width(tag, size - 2, 700) + text_width(label, size, 600) + 60
    h = 46
    g = rect(x, y + 6, w, h, '#0A1A3F', 14, f'opacity="{.3 if p["dark"] else .09}"')
    g += rect(x, y, w, h, '#FFFFFF', 14, f'stroke="{OUTLINE}" stroke-width="3"')
    tw = text_width(tag, size - 2, 700) + 20
    g += rect(x + 10, y + 10, tw, h - 20, NEON, 8, f'stroke="{OUTLINE}" stroke-width="2"')
    g += text(x + 10 + tw / 2, y + h / 2 + 5.5, tag, size - 2, OUTLINE, 700, SANS, anchor='middle')
    g += text(x + 24 + tw, y + h / 2 + 6, label, size, OUTLINE, 600)
    return g


def wordmark(x, y, size, p, logo=True):
    g = ''
    if logo:
        g += stacky(x, y - size * 1.15, size * .0068, sticker=False)
        x += size * 1.55
    g += text(x, y, 'bstack', size, p['ink'], 700, ROUND, -0.5)
    return g


# ---------------------------------------------------------------- compositions

def hero(dark, mobile):
    p = palette(dark)
    if mobile:
        w, h = 720, 900
        body = background(w, h, p, 360, 660, 330)
        body += wordmark(44, 86, 40, p)
        body += headline(44, 200, 70, p, mobile=True)
        body += text(46, 336, 'Small, friendly tools for building', 25, p['muted'], 500)
        body += text(46, 370, 'with coding agents.', 25, p['muted'], 500)
        body += chips(44, 400, ['Made for coding agents', 'Local-first'], p, 17, 10, 40)
        body += hero_art(210, 510, 280, p, mobile=True)
    else:
        w, h = 1280, 560
        body = background(w, h, p, 1040, 280, 360)
        body += wordmark(76, 104, 40, p)
        body += headline(72, 228, 88, p)
        body += text(78, 398, 'Small, friendly tools for building with coding agents.', 27, p['muted'], 500)
        body += chips(76, 440, ['Made for coding agents', 'Local-first', 'Built in Singapore'], p)
        body += hero_art(880, 120, 300, p)
    return svg(w, h, body, 'bstack. Less friction. More building.',
               'Stacky, the bstack mascot, a smiling neon-green block stack with a sprout, waves hello. Small, friendly tools for building with coding agents.')


def headline(x, y, size, p, mobile=False, words=('Less friction.', 'More building.')):
    lh = size * 1.06
    g = text(x, y, words[0], size, p['ink'], 800, track=-2.5)
    y2 = y + lh
    label = words[1]
    w = text_width(label, size, 800, -2.5)
    if p['dark']:
        g += rect(x - 6, y2 - size * .30, w + 16, size * .34, NEON, size * .17, 'opacity=".22"')
        g += text(x, y2, label, size, NEON, 800, track=-2.5, extra=' filter="url(#neonglow)"')
    else:
        g += f'<g transform="rotate(-1.2 {x} {y2})">' + rect(x - 10, y2 - size * .40, w + 22, size * .46, NEON, size * .2) + '</g>'
        g += text(x, y2, label, size, p['ink'], 800, track=-2.5)
    return g


def hero_art(x, y, size, p, mobile=False):
    g = tile(x, y, size, p, stacky(x + size * .14, y + size * .17, size * .0036, wave=True))
    g += sparkle(x + size * .14, y + size * .16, 13, '#FFFFFF')
    g += sparkle(x - 34, y + size * .62, 15, NEON)
    g += sparkle(x + size + 30, y + size * .9, 11, NEON, .9)
    g += bubble(x + size * .70, y - 26, 'hi there!', 22, p, tail='left', neon=False)
    g += sticker_note(x - 120, y + size * .80, 'CL-001', 'Align these buttons.', p) if not mobile else ''
    if not mobile:
        g += pill_check(x + size * .30, y + size + 30, 'Correction kept as a lesson', p)
    else:
        g += sticker_note(x - 10, y + size + 26, 'CL-001', 'Align these buttons.', p)
    return g


def pill_check(x, y, label, p, size=17):
    w = text_width(label, size, 600) + 66
    h = 46
    g = rect(x, y + 6, w, h, '#0A1A3F', h / 2, f'opacity="{.3 if p["dark"] else .09}"')
    g += rect(x, y, w, h, NAVY, h / 2, f'stroke="{OUTLINE}" stroke-width="3"')
    g += f'<circle cx="{x+24}" cy="{y+h/2}" r="12" fill="{NEON}"/>' + check(x + 18, y + h / 2 + 1, 12, OUTLINE, 3)
    g += text(x + 46, y + h / 2 + 6, label, size, '#FFFFFF', 600)
    return g


def lens_background(w, h, p, cx, cy, r):
    body = (f'<defs><linearGradient id="bg" x1="0" y1=".2" x2="1" y2=".8"><stop offset="0" stop-color="{p["bg1"]}"/>'
            f'<stop offset="1" stop-color="{p["bg2"]}"/></linearGradient></defs>') + rect(0, 0, w, h, 'url(#bg)', 0)
    for k in (1, .74):
        body += f'<circle cx="{cx}" cy="{cy}" r="{r * k:.0f}" fill="{p["ring"]}" fill-opacity="{p["ring_op"]}"/>'
    return body


def lens_wordmark(x, y, w, p):
    inner = re.sub(r'^<svg[^>]*>|</svg>\s*$', '', LENS_WORDMARK.read_text().strip()).replace(LENS_INK, p['ink'])
    return f'<svg x="{x}" y="{y}" width="{w}" height="{w * 77 / 500:.1f}" viewBox="-7 -8 500 77">{inner}</svg>'


def contextlens(dark, mobile):
    p = lens_palette(dark)
    sub = 'Stop explaining your UI. Just show it.'
    tags = ['Native macOS', 'Local-first', 'Open source']
    if mobile:
        w, h = 720, 880
        body = lens_background(w, h, p, 360, 620, 330) + lens_wordmark(42, 48, 250, p)
        for i, line in enumerate(['Give your', 'agent eyes.']):
            body += text(41, 180 + i * 72, line, 70, p['ink'], 700, track=-1.6)
        body += text(44, 302, sub, 28, p['muted'], 500) + chips(44, 332, tags, p, 19, 10, 44, dot=False)
        body += lens_art(215, 446, 290, p)
    else:
        w, h = 1280, 480
        body = lens_background(w, h, p, 1040, 236, 330) + lens_wordmark(74, 66, 270, p)
        body += text(72, 214, 'Give your agent eyes.', 70, p['ink'], 700, track=-1.8)
        body += text(75, 274, sub, 28, p['muted'], 500) + chips(74, 316, tags, p, 19, 12, 46, dot=False)
        body += lens_art(900, 66, 280, p)
    return svg(w, h, body, 'ContextLens. Give your agent eyes. Stop explaining your UI. Just show it.',
               'The ContextLens character, a magnifying glass, peeks over a window. A box marks part of it, with the note CL-001: Align these buttons.')


def lens_art(x, y, size, p):
    """The app icon, with a mark drawn on its little window and the note that goes with it."""
    r, unit = size * .224, size / 100
    g = '<defs><linearGradient id="tilefill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D3EBFF"/><stop offset="1" stop-color="#86BFFF"/></linearGradient></defs>'
    g += rect(x, y + 12, size, size, '#0E152E' if p['dark'] else '#4A7AB8', r, f'opacity="{.4 if p["dark"] else .2}"')
    g += rect(x, y, size, size, 'url(#tilefill)', r, 'stroke="#FFFFFF" stroke-opacity=".8" stroke-width="4"')
    g += sparkle(x + 20 * unit, y + 22 * unit, 6 * unit, '#FFFFFF')
    g += lens_mascot(x + 10 * unit, y + 16 * unit, 80 * unit)
    bx, by, bw, bh = x + 19 * unit, y + 73 * unit, 45 * unit, 17 * unit
    g += rect(bx, by, bw, bh, LENS_BLUE, 9, f'fill-opacity=".14" stroke="{LENS_BLUE}" stroke-width="4" stroke-dasharray="10 7" stroke-linecap="round"')
    g += f'<circle cx="{bx}" cy="{by}" r="16" fill="{LENS_BLUE}" stroke="#FFFFFF" stroke-width="3"/>'
    g += text(bx, by + 6.5, '1', 18, '#FFFFFF', 700, anchor='middle')
    g += f'<path d="M{bx + bw - 6} {by + bh - 8} l16 36 5-14 14-5Z" fill="{LENS_INK}" stroke="#FFFFFF" stroke-width="3" stroke-linejoin="round"/>'
    tag, label, s, h = 'CL-001', 'Align these buttons.', 19, 52
    tw = text_width(tag, s - 2, 700) + 22
    w = tw + text_width(label, s, 600) + 44
    nx, ny = x + size / 2 - w / 2, y + size + 28
    g += rect(nx, ny + 6, w, h, '#0E152E' if p['dark'] else '#4A7AB8', 15, f'opacity="{.4 if p["dark"] else .18}"')
    g += rect(nx, ny, w, h, '#FFFFFF', 15) + rect(nx + 11, ny + 11, tw, h - 22, LENS_BLUE, 8)
    g += text(nx + 11 + tw / 2, ny + h / 2 + 6, tag, s - 2, '#FFFFFF', 700, anchor='middle')
    return g + text(nx + 24 + tw, ny + h / 2 + 6.5, label, s, LENS_INK, 600)


# ---------------------------------------------------------------- ContextLens step strip

def icon(name, cx, cy, p):
    ink, accent, back, sw = p['ink'], p['accent'], p['back'], 5
    line = f'stroke="{ink}" stroke-width="{sw}"'
    g = ''
    if name == 'capture':
        g += rect(cx - 60, cy - 42, 120, 84, 'none', 13, line) + f'<path d="M{cx - 60} {cy - 18} H{cx + 60}" {line}/>'
        for i in range(3):
            g += f'<circle cx="{cx - 43 + i * 14}" cy="{cy - 30}" r="4.4" fill="{ink}"/>'
        g += f'<circle cx="{cx + 52}" cy="{cy + 36}" r="22" fill="{back}"/><circle cx="{cx + 52}" cy="{cy + 36}" r="16" fill="{LENS_RED}"/>'
    elif name == 'review':
        for i in (2, 1, 0):
            g += rect(cx - 54 + i * 15, cy - 25 - i * 15, 94, 70, back, 12, line + f' stroke-opacity="{.45 if i else 1}"')
        g += check(cx - 25, cy + 10, 36, accent, 6.5)
    elif name == 'markup':
        g += rect(cx - 55, cy - 34, 110, 76, accent, 11, f'fill-opacity=".10" stroke="{accent}" stroke-width="{sw}" stroke-dasharray="12 9"')
        g += f'<circle cx="{cx - 55}" cy="{cy - 34}" r="20" fill="{accent}"/>' + text(cx - 55, cy - 26, '1', 23, '#FFFFFF' if not p['dark'] else LENS_INK, 700, anchor='middle')
        g += f'<path d="M{cx + 38} {cy + 24} l17 40 6-16 16-6Z" fill="{ink}"/>'
    elif name == 'handoff':
        g += rect(cx - 66, cy - 49, 76, 98, back, 11, line)
        for i, w in enumerate([44, 34, 40]):
            g += rect(cx - 50, cy - 25 + i * 19, w, 5, ink, 2.5, 'opacity=".5"')
        g += f'<path d="M{cx + 26} {cy + 2} H{cx + 70} M{cx + 55} {cy - 14} L{cx + 72} {cy + 2} L{cx + 55} {cy + 18}" stroke="{accent}" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
    return g


def steps(dark, mobile):
    p = lens_palette(dark)
    names = [('Capture', 'capture'), ('Review', 'review'), ('Mark Up', 'markup'), ('Hand Off', 'handoff')]
    if mobile:
        w, h, cw, ch, gap = 720, 700, 312, 300, 24
        spots = [(36 + i % 2 * (cw + gap), 36 + i // 2 * (ch + gap)) for i in range(4)]
    else:
        w, h, cw, ch, gap = 1280, 320, 266, 236, 40
        spots = [(48 + i * (cw + gap), 40) for i in range(4)]
    body = lens_background(w, h, p, -9999, 0, 1)
    for i, ((label, ic), (x, y)) in enumerate(zip(names, spots)):
        body += glass(x, y, cw, ch, p, 30) + text(x + 26, y + 46, f'0{i + 1}', 20, p['muted'], 600, track=1)
        body += icon(ic, x + cw / 2, y + ch * (.46 if mobile else .42), p)
        body += text(x + cw / 2, y + ch - 30, label, 36 if not mobile else 40, p['ink'], 700, anchor='middle', track=-.6)
        if not mobile and i < 3:
            cx, cy = x + cw + gap / 2, y + ch / 2
            body += f'<path d="M{cx - 6} {cy - 12} L{cx + 6} {cy} L{cx - 6} {cy + 12}" stroke="{p["muted"]}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
    return svg(w, h, body, 'Capture, Review, Mark Up, Hand Off.', 'Four steps: Capture, Review, Mark Up, Hand Off.')


def footer():
    w, h = 520, 250
    p = palette(False)
    body = stacky(160, 32, 1.0, wave=True, sticker=True, wink=True)
    body += sparkle(110, 70, 14, NEON) + sparkle(420, 150, 11, NEON, .9) + sparkle(400, 46, 8, NAVY, .35)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Stacky waves goodbye">'
            f'{body}</svg>')


# ---------------------------------------------------------------- build

def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob('*'):
        old.unlink()
    jobs = {}
    for mobile in (False, True):
        for dark in (False, True):
            suffix = ('-mobile' if mobile else '') + ('-dark' if dark else '-light')
            jobs['hero' + suffix] = hero(dark, mobile)
            jobs['contextlens' + suffix] = contextlens(dark, mobile)
            jobs['contextlens-steps' + suffix] = steps(dark, mobile)
    jobs['stacky-wave'] = footer()
    for stem, source in jobs.items():
        path = OUT / (stem + '.svg')
        path.write_text(source)
        subprocess.run(['rsvg-convert', '-z', '2', str(path), '-o', str(OUT / (stem + '.png'))], check=True)
    print(f'Generated {len(jobs)} SVG sources and PNGs in {OUT}')


if __name__ == '__main__':
    build()
