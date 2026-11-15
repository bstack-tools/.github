"""Generate the bstack organization profile artwork.

Original, self-contained SVG sources rendered to 2x PNGs with `rsvg-convert`.
Palette: navy + neon green. Mascot: Stacky, a little block stack with a sprout.
The ContextLens character is reused from the ContextLens repository (MIT, including branding).

Usage: python3 scripts/build_assets.py
"""
from pathlib import Path
from html import escape
import json
import math
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'profile' / 'assets'
LENS_MASCOT = Path(__file__).resolve().parent / 'contextlens-mascot-peek.svg'  # ContextLens Brand/mascot-peek.svg (MIT)

SANS = "Avenir Next,Avenir,Helvetica Neue,Arial,sans-serif"
ROUND = "Arial Rounded MT Bold,Avenir Next,Arial,sans-serif"

NAVY = '#0B1E4A'
OUTLINE = '#0A1A3F'
NEON = '#39FF88'
NEON_SOFT = '#C9FFE0'
BLUSH = '#FF8FB1'


def palette(dark):
    if dark:
        return dict(dark=True, bg1='#060E29', bg2='#12296A', ink='#F2F6FF', muted='#AFC0EA', eyebrow=NEON,
                    card='#FFFFFF', card_op=.06, edge='#FFFFFF', edge_op=.14, shadow='#000000', shadow_op=.25,
                    ring=NEON, ring_op=.05, chip='#FFFFFF', chip_op=.08, chip_ink='#E6EEFF', dot='#FFFFFF', dot_op=.07)
    return dict(dark=False, bg1='#F4FFF9', bg2='#DCE7FF', ink=NAVY, muted='#4A5B85', eyebrow='#078A47',
                card='#FFFFFF', card_op=.78, edge='#FFFFFF', edge_op=.95, shadow='#1B3A8A', shadow_op=.09,
                ring='#FFFFFF', ring_op=.45, chip='#FFFFFF', chip_op=.85, chip_ink=NAVY, dot=NAVY, dot_op=.07)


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


def loopy(x, y, s):
    """Loopy, the ALL character: a round buddy inside a learning loop, with a safeguard badge. 220x220 box."""
    o = OUTLINE
    g = '<ellipse cx="110" cy="206" rx="62" ry="7" fill="#0A1A3F" opacity=".14"/>'
    # orbit arrow
    cx, cy, r = 110, 110, 92
    a0, a1 = math.radians(-60), math.radians(215)
    sx, sy = cx + r * math.cos(a0), cy + r * math.sin(a0)
    ex, ey = cx + r * math.cos(a1), cy + r * math.sin(a1)
    arc = f'M{sx:.1f} {sy:.1f} A{r} {r} 0 1 1 {ex:.1f} {ey:.1f}'
    g += f'<path d="{arc}" fill="none" stroke="{o}" stroke-width="17" stroke-linecap="round"/>'
    g += f'<path d="{arc}" fill="none" stroke="{NEON}" stroke-width="9" stroke-linecap="round"/>'
    # arrow head at the end, pointing along the tangent (clockwise, toward -60 deg start direction)
    t = a1 + math.pi / 2
    hx, hy = ex + 14 * math.cos(t), ey + 14 * math.sin(t)
    lx, ly = ex + 18 * math.cos(t + 2.4), ey + 18 * math.sin(t + 2.4)
    rx_, ry_ = ex + 18 * math.cos(t - 2.4), ey + 18 * math.sin(t - 2.4)
    g += f'<path d="M{hx:.1f} {hy:.1f} L{lx:.1f} {ly:.1f} L{rx_:.1f} {ry_:.1f}Z" fill="{NEON}" stroke="{o}" stroke-width="5" stroke-linejoin="round"/>'
    # body
    g += ('<defs><radialGradient id="loopbody" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#FFFFFF"/>'
          f'<stop offset=".6" stop-color="{NEON_SOFT}"/><stop offset="1" stop-color="#7CF5B0"/></radialGradient></defs>')
    g += f'<circle cx="110" cy="114" r="56" fill="url(#loopbody)" stroke="{o}" stroke-width="6"/>'
    g += '<path d="M76 98 A38 38 0 0 1 96 72" stroke="#fff" stroke-width="6" stroke-linecap="round" fill="none"/>'
    g += f'<ellipse cx="94" cy="110" rx="6.5" ry="9" fill="{o}"/><circle cx="96.4" cy="106" r="2.5" fill="#fff"/>'
    g += f'<ellipse cx="126" cy="110" rx="6.5" ry="9" fill="{o}"/><circle cx="128.4" cy="106" r="2.5" fill="#fff"/>'
    g += f'<ellipse cx="80" cy="126" rx="8.5" ry="4.8" fill="{BLUSH}" opacity=".9"/><ellipse cx="140" cy="126" rx="8.5" ry="4.8" fill="{BLUSH}" opacity=".9"/>'
    g += f'<path d="M102 124 Q110 132 118 124" stroke="{o}" stroke-width="4.5" stroke-linecap="round" fill="none"/>'
    # safeguard badge
    g += f'<path d="M168 136 L196 146 V166 C196 184 182 194 168 200 C154 194 140 184 140 166 V146Z" fill="#2449B0" stroke="{o}" stroke-width="5.5" stroke-linejoin="round"/>'
    g += check(156, 168, 24, NEON, 6)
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


def headline(x, y, size, p, mobile=False):
    lh = size * 1.06
    g = text(x, y, 'Less friction.', size, p['ink'], 800, track=-2.5)
    y2 = y + lh
    label = 'More building.'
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
        g += pill_check(x + size * .30, y + size + 30, 'Correction saved as a check', p)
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


def product(kind, dark, mobile):
    p = palette(dark)
    lens = kind == 'contextlens'
    eyebrow = 'CONTEXTLENS  ·  PUBLIC PREVIEW' if lens else 'ALL  ·  AGENT LEARNING LOOP  ·  IN DEVELOPMENT'
    title = ['Give your agent eyes.'] if lens else ['Make every', 'correction count.']
    sub = 'Stop explaining your UI. Just show it.' if lens else 'Turn agent mistakes into checks you approve.'
    tags = ['Native macOS', 'Local-first', 'Open source'] if lens else ['Local capture', 'Evidence-backed', 'You approve']
    if mobile:
        w, h = 720, 860
        body = background(w, h, p, 380, 640, 300)
        body += text(44, 78, 'CONTEXTLENS · PUBLIC PREVIEW' if lens else 'ALL · IN DEVELOPMENT', 17, p['eyebrow'], 700, track=2.4)
        lines = ['Give your', 'agent eyes.'] if lens else ['Make every', 'correction count.']
        for i, line in enumerate(lines):
            body += text(42, 160 + i * 66, line, 62, p['ink'], 800, track=-2)
        body += text(44, 278, sub, 24, p['muted'], 500)
        body += chips(44, 312, tags, p, 16, 9, 38, dot=False)
        body += lens_art(200, 450, 290, p, mobile=True) if lens else loop_art(210, 440, 300, p, mobile=True)
    else:
        w, h = 1280, 480
        body = background(w, h, p, 1030, 235, 320)
        body += text(76, 104, eyebrow, 16, p['eyebrow'], 700, track=2.6)
        for i, line in enumerate(title):
            body += text(72, 184 + i * 74, line, 68, p['ink'], 800, track=-2.2)
        sy = 184 + (len(title) - 1) * 74 + 62
        body += text(76, sy, sub, 26, p['muted'], 500)
        body += chips(76, sy + 36, tags, p, 18, 12, 44, dot=True)
        body += lens_art(900, 70, 280, p) if lens else loop_art(890, 86, 290, p)
    name = 'ContextLens. Give your agent eyes. Stop explaining your UI. Just show it.' if lens else \
        'ALL, Agent Learning Loop. Make every correction count. In development.'
    desc = 'The ContextLens character peeks over a window, with a neon selection box and the note CL-001: Align these buttons.' if lens else \
        'Loopy, a round smiling character, sits inside a neon learning loop next to a shield with a check mark.'
    return svg(w, h, body, name, desc)


def lens_art(x, y, size, p, mobile=False):
    m = size * .88  # mascot box
    mx, my = x + size * .06, y + size * .06
    g = tile(x, y, size, p, lens_mascot(mx, my, m))
    # neon selection around the content lines in the character's window (peek coords 20..62, 73..90)
    bx, by = mx + (19 - 10) / 80 * m, my + (73 - 16) / 80 * m
    bw, bh = (64 - 19) / 80 * m, (90.5 - 73) / 80 * m
    g += rect(bx, by, bw, bh, NEON, 10, f'fill-opacity=".18" stroke="{OUTLINE}" stroke-width="3" stroke-dasharray="9 7"')
    g += f'<circle cx="{bx}" cy="{by}" r="15" fill="{NEON}" stroke="{OUTLINE}" stroke-width="3"/>'
    g += text(bx, by + 6, '1', 17, OUTLINE, 700, ROUND, anchor='middle')
    g += f'<path d="M{bx+bw-6} {by+bh-8} l16 36 5-14 14-5Z" fill="#FFFFFF" stroke="{OUTLINE}" stroke-width="3.5" stroke-linejoin="round"/>'
    g += sparkle(x - 30, y + size * .3, 14, NEON)
    g += sparkle(x + size + 26, y + size * .12, 10, p['ink'], .45)
    g += sparkle(x + size + 22, y + size * .72, 13, NEON, .9)
    g += sticker_note(x - (40 if mobile else 70), y + size + 22, 'CL-001', 'Align these buttons.', p)
    return g


def loop_art(x, y, size, p, mobile=False):
    g = loopy(x, y, size / 220)
    g += sparkle(x - 10, y + 20, 14, NEON)
    g += sparkle(x + size + 10, y + size * .45, 11, p['ink'], .45)
    g += sparkle(x + size * .2, y + size + 10, 9, NEON, .8)
    if mobile:
        g += bubble(x - 150, y + 6, 'oops, again?', 20, p, tail='right')
        g += pill_check(x - 140, y + size + 24, 'Now it’s a check', p)
    else:
        g += bubble(x - 180, y + 40, 'oops, again?', 20, p, tail='right')
        g += pill_check(x - 210, y + size - 60, 'Now it’s a check', p)
    return g


# ---------------------------------------------------------------- step strips

def icon(name, cx, cy, p):
    ink = p['ink']
    sw = 6
    g = ''
    if name == 'capture':
        g += rect(cx - 62, cy - 44, 124, 88, 'none', 16, f'stroke="{ink}" stroke-width="{sw}"')
        g += f'<path d="M{cx-62} {cy-20} H{cx+62}" stroke="{ink}" stroke-width="{sw}"/>'
        for i in range(3):
            g += f'<circle cx="{cx-44+i*14}" cy="{cy-32}" r="4" fill="{ink}"/>'
        g += f'<circle cx="{cx+58}" cy="{cy+40}" r="26" fill="{NEON}" fill-opacity=".25"/>'
        g += f'<circle cx="{cx+58}" cy="{cy+40}" r="16" fill="{NEON}" stroke="{OUTLINE}" stroke-width="4"/>'
    elif name == 'review':
        for i, off in enumerate([24, 12, 0]):
            fill = NEON if i == 2 else 'none'
            g += rect(cx - 58 + off, cy - 44 - off + 12, 104, 76, fill, 14,
                      f'stroke="{OUTLINE if i == 2 else ink}" stroke-width="{sw}" stroke-opacity="{1 if i == 2 else .45 + i*.2}"')
        g += check(cx - 26, cy + 4, 40, OUTLINE, 7)
    elif name == 'markup':
        g += rect(cx - 60, cy - 40, 120, 80, NEON, 14, 'fill-opacity=".14" stroke="%s" stroke-width="5" stroke-dasharray="12 9"' % NEON)
        g += f'<circle cx="{cx-60}" cy="{cy-40}" r="18" fill="{NEON}" stroke="{OUTLINE}" stroke-width="4"/>'
        g += text(cx - 60, cy - 32, '1', 22, OUTLINE, 700, ROUND, anchor='middle')
        g += f'<path d="M{cx+40} {cy+22} l18 42 6-17 17-6Z" fill="{ink}" stroke="{OUTLINE if p["dark"] else "#FFFFFF"}" stroke-width="3" stroke-linejoin="round"/>'
    elif name == 'handoff':
        g += rect(cx - 64, cy - 50, 80, 100, 'none', 14, f'stroke="{ink}" stroke-width="{sw}"')
        for i, w in enumerate([44, 44, 30]):
            g += rect(cx - 48, cy - 26 + i * 18, w, 7, ink, 3.5, 'opacity=".55"')
        g += f'<path d="M{cx+26} {cy} H{cx+70} M{cx+54} {cy-16} L{cx+72} {cy} L{cx+54} {cy+16}" stroke="{NEON}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
    elif name == 'correct':
        g += f'<path d="M{cx-64} {cy-40} q0 -12 12 -12 h104 q12 0 12 12 v58 q0 12 -12 12 h-62 l-24 22 v-22 h-18 q-12 0 -12 -12Z" fill="none" stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>'
        g += rect(cx - 44, cy - 30, 60, 8, ink, 4, 'opacity=".5"')
        g += f'<path d="M{cx-48} {cy-26} L{cx+20} {cy-26}" stroke="#FF6B8B" stroke-width="5" stroke-linecap="round"/>'
        g += rect(cx - 44, cy - 6, 84, 10, NEON, 5)
    elif name == 'inspect':
        g += rect(cx - 62, cy - 50, 84, 100, 'none', 14, f'stroke="{ink}" stroke-width="{sw}" stroke-opacity=".6"')
        for i in range(3):
            g += rect(cx - 46, cy - 28 + i * 18, 50, 7, ink, 3.5, 'opacity=".4"')
        g += f'<circle cx="{cx+18}" cy="{cy+2}" r="30" fill="{NEON}" fill-opacity=".25" stroke="{ink}" stroke-width="{sw}"/>'
        g += f'<path d="M{cx+40} {cy+24} L{cx+64} {cy+48}" stroke="{ink}" stroke-width="11" stroke-linecap="round"/>'
    elif name == 'verify':
        g += rect(cx - 66, cy - 46, 132, 92, '#0A1A3F' if not p['dark'] else '#0A1A3F', 14, f'stroke="{ink}" stroke-width="{sw if not p["dark"] else 3}"')
        g += text(cx - 50, cy - 10, '>', 24, NEON, 700, 'Menlo,monospace')
        g += rect(cx - 30, cy - 22, 60, 8, '#7FA4FF', 4)
        g += f'<circle cx="{cx-40}" cy="{cy+20}" r="11" fill="{NEON}"/>' + check(cx - 46, cy + 21, 12, OUTLINE, 3)
        g += text(cx - 22, cy + 28, 'pass', 22, NEON, 700, 'Menlo,monospace')
    elif name == 'approve':
        g += f'<path d="M{cx} {cy-56} L{cx+52} {cy-38} V{cy+2} C{cx+52} {cy+34} {cx+26} {cy+52} {cx} {cy+62} C{cx-26} {cy+52} {cx-52} {cy+34} {cx-52} {cy+2} V{cy-38}Z" fill="{NEON}" stroke="{OUTLINE}" stroke-width="6" stroke-linejoin="round"/>'
        g += check(cx - 22, cy + 2, 44, OUTLINE, 8)
    return g


def steps(kind, dark, mobile):
    p = palette(dark)
    items = [('01', 'Capture', 'capture'), ('02', 'Review', 'review'), ('03', 'Mark Up', 'markup'), ('04', 'Hand Off', 'handoff')] \
        if kind == 'contextlens' else \
        [('01', 'Correct', 'correct'), ('02', 'Review', 'inspect'), ('03', 'Verify', 'verify'), ('04', 'Approve', 'approve')]
    if mobile:
        w, h = 720, 700
        cw, ch, gap = 312, 300, 24
        positions = [(36, 36), (36 + cw + gap, 36), (36, 36 + ch + gap), (36 + cw + gap, 36 + ch + gap)]
    else:
        w, h = 1280, 320
        cw, ch = 266, 236
        gap = (1280 - 4 * cw - 2 * 48) / 3
        positions = [(48 + i * (cw + gap), 40) for i in range(4)]
    body = background(w, h, p, w / 2, h * 1.6, max(w, h) * .5)
    for i, ((num, label, ic), (x, y)) in enumerate(zip(items, positions)):
        body += glass(x, y, cw, ch, p, 30)
        body += text(x + 26, y + 46, num, 20, p['eyebrow'], 700, track=1.5)
        body += icon(ic, x + cw / 2, y + ch * .45, p)
        body += text(x + cw / 2, y + ch - 32, label, 36 if not mobile else 38, p['ink'], 800, anchor='middle', track=-.8)
        if not mobile and i < 3:
            cx = x + cw + gap / 2
            body += f'<path d="M{cx-7} {y+ch/2-15} L{cx+8} {y+ch/2} L{cx-7} {y+ch/2+15}" stroke="{NEON}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
    name = 'Capture, Review, Mark Up, Hand Off.' if kind == 'contextlens' else 'Correct, Review, Verify, Approve.'
    return svg(w, h, body, name, 'Four steps: ' + name)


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
            for kind in ('contextlens', 'all'):
                jobs[kind + suffix] = product(kind, dark, mobile)
                jobs[kind + '-steps' + suffix] = steps(kind, dark, mobile)
    jobs['stacky-wave'] = footer()
    for stem, source in jobs.items():
        path = OUT / (stem + '.svg')
        path.write_text(source)
        subprocess.run(['rsvg-convert', '-z', '2', str(path), '-o', str(OUT / (stem + '.png'))], check=True)
    print(f'Generated {len(jobs)} SVG sources and PNGs in {OUT}')


if __name__ == '__main__':
    build()
