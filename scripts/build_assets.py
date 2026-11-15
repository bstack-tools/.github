"""Generate original, self-contained SVG artwork and GitHub-compatible PNGs."""
from pathlib import Path
from html import escape
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'profile' / 'assets'
FONT = "Avenir Next,Arial,sans-serif"

def text(x, y, content, size=20, color=None, weight=500, tracking=None):
    tracking = f' letter-spacing="{tracking}"' if tracking is not None else ''
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{color}"{tracking}>{escape(content)}</text>'

def rect(x,y,w,h,fill,rx=16,stroke='none'):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"/>'

def mark(x,y,size,color):
    return f'<g transform="translate({x} {y}) scale({size/40})" fill="none" stroke="{color}" stroke-width="3.5" stroke-linejoin="round"><path d="M3 12 20 3l17 9-17 9Z"/><path d="m3 21 17 9 17-9M3 30l17 9 17-9"/></g>'

def palette(dark, product='hero'):
    if dark:
        return dict(bg='#111824', ink='#F0F4FF', muted='#AAB8CC', line='#334258', card='#1B2738', accent='#A9F0D1', wash='#1E3640', blue='#A5CCFF')
    return dict(bg='#F4F6F3', ink='#17273D', muted='#53667B', line='#CED9DC', card='#FFFFFF', accent='#286753', wash='#DCECE4', blue='#436AC2')

def svg(w,h,body,p,title,description):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>
<defs><clipPath id="bounds"><rect width="{w}" height="{h}" rx="24"/></clipPath><pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{p['line']}"/></pattern></defs>
<g clip-path="url(#bounds)">{rect(0,0,w,h,p['bg'],24)}{body}</g></svg>'''

def screenshot(x,y,s,p):
    # A diagram, deliberately distinct from the real app interface.
    art = rect(0,0,330,220,p['card'],16,p['line'])
    art += f'<path d="M0 36H330" stroke="{p["line"]}"/>'
    for i,c in enumerate(['#ED968F','#E8CA84','#97C8B1']):
        art += f'<circle cx="{19+15*i}" cy="18" r="4" fill="{c}"/>'
    art += rect(22,59,122,12,p['line'],6) + rect(22,84,238,7,p['line'],3)
    art += rect(22,104,190,7,p['line'],3)
    art += rect(154,145,66,31,p['bg'],6,p['line']) + rect(230,145,76,31,p['wash'],6,p['accent'])
    art += f'<rect x="142" y="133" width="176" height="56" rx="8" fill="none" stroke="{p["accent"]}" stroke-width="2" stroke-dasharray="5 4"/>'
    art += f'<path d="m272 182 18 36 4-14 14-4Z" fill="{p["accent"]}" stroke="{p["card"]}" stroke-width="2"/>'
    art += rect(-20,237,285,45,p['wash'],12)
    art += text(-3,265,'CL-001',13,p['accent'],700) + text(63,265,'Align these buttons.',14,p['ink'],600)
    return f'<g transform="translate({x} {y}) scale({s})">{art}</g>'

def safeguards(x,y,s,p):
    body = ''
    labels = [('01','A correction',False),('02','Review the evidence',False),('03','Verify the check',True)]
    for i,(num,label,check) in enumerate(labels):
        yy = i*80
        body += rect(0,yy,320,62,p['wash'] if check else p['card'],12,p['line'])
        body += text(18,yy+38,num,13,p['accent'],700)
        body += text(55,yy+38,label,19,p['ink'],600)
        if check:
            body += f'<path d="m277 {yy+31} 7 7 13-15" stroke="{p["accent"]}" stroke-width="3" fill="none" stroke-linecap="round"/>'
        if i<2:
            body += f'<path d="M160 {yy+63}v16m-4-5 4 5 4-5" stroke="{p["accent"]}" stroke-width="1.5" fill="none"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{body}</g>'

def hero(dark,mobile):
    p=palette(dark)
    w,h=(720,650) if mobile else (1280,530)
    body = f'<circle cx="{w-60}" cy="{h//2}" r="{280 if mobile else 350}" fill="{p["wash"]}" opacity=".55"/>'
    body += f'<rect x="{w-430}" y="0" width="430" height="{h}" fill="url(#grid)" opacity=".45"/>'
    body += mark(42 if mobile else 62,41,33,p['accent'])
    body += text(89 if mobile else 110,71,'bstack',36,p['ink'],700,-1.5)
    if mobile:
        body += text(42,172,'Less friction.',66,p['ink'],700,-2.5)
        body += text(42,248,'More building.',66,p['ink'],700,-2.5)
        body += text(44,298,'Developer tools for working with coding agents.',21,p['muted'])
        body += screenshot(65,370,.70,p) + safeguards(400,377,.74,p)
        body += text(43,608,'CONTEXTLENS  /  ALL',14,p['muted'],600,2)
    else:
        body += text(58,210,'Less friction.',80,p['ink'],700,-3)
        body += text(58,300,'More building.',80,p['ink'],700,-3)
        body += text(62,359,'Developer tools for working',24,p['muted'])
        body += text(62,393,'with coding agents.',24,p['muted'])
        body += text(63,475,'CONTEXTLENS  /  ALL',14,p['muted'],600,2.5)
        body += screenshot(765,101,.91,p)
        body += rect(710,398,420,64,p['card'],14,p['line'])
        body += f'<circle cx="741" cy="430" r="9" fill="{p["wash"]}"/><path d="m737 430 3 3 5-6" stroke="{p["accent"]}" fill="none" stroke-width="2"/>'
        body += text(765,436,'A correction. A check. A better next run.',17,p['ink'],600)
    return svg(w,h,body,p,'bstack. Less friction. More building.','Developer tools for working with coding agents. ContextLens and ALL.')

def product(kind,dark,mobile):
    p=palette(dark)
    if kind=='contextlens':
        if dark: p.update(bg='#14213A',wash='#213D60',accent='#ADD4FF')
        else: p.update(bg='#EAF3FF',wash='#D6E7FC',accent='#365D9B')
    w,h=(720,440) if mobile else (1280,350)
    x=38 if mobile else 58
    body=f'<circle cx="{w-60}" cy="{h//2}" r="{240 if mobile else 300}" fill="{p["wash"]}" opacity=".65"/>'
    label='CONTEXTLENS' if kind=='contextlens' else 'ALL / AGENT LEARNING LOOP'
    body += text(x,55,label,16,p['accent'],700,2)
    lines=['Show your agent','what you mean.'] if kind=='contextlens' else ['Turn corrections','into checks.']
    size=48 if mobile else 59
    body += text(x,129 if mobile else 151,lines[0],size,p['ink'],700,-1.8)
    body += text(x,186 if mobile else 220,lines[1],size,p['ink'],700,-1.8)
    if mobile:
        if kind=='contextlens':
            body += text(x,242,'Capture. Mark up. Hand off.',20,p['muted'])
            body += screenshot(435,210,.65,p)
            body += text(x,395,'NATIVE MAC APP',13,p['accent'],600,1.5)
        else:
            body += text(x,242,'Your project. Your review.',20,p['muted'])
            body += safeguards(446,253,.70,p)
            body += rect(x,345,173,38,p['wash'],19)
            body += text(x+17,369,'IN DEVELOPMENT',12,p['accent'],700,1)
    else:
        body += text(x,281,'Capture. Mark up. Hand off.' if kind=='contextlens' else 'Your project. Your review. Your approval.',22,p['muted'])
        if kind=='contextlens': body+=screenshot(853,43,.86,p)
        else:
            body+=safeguards(860,48,.90,p)
            body+=rect(58,304,164,27,p['wash'],13)
            body+=text(72,322,'IN DEVELOPMENT',11,p['accent'],700,1)
    title='ContextLens. Show your agent what you mean.' if kind=='contextlens' else 'ALL. Turn corrections into checks. In development.'
    return svg(w,h,body,p,title,'Illustrative product diagram. '+('A marked window with a request to align buttons.' if kind=='contextlens' else 'A correction leads to evidence review and a verified check.'))

OUT.mkdir(parents=True,exist_ok=True)
for kind in ['hero','contextlens','all']:
    for mobile in [False,True]:
        for dark in [False,True]:
            stem=kind+('-mobile' if mobile else '')+('-dark' if dark else '-light')
            source=hero(dark,mobile) if kind=='hero' else product(kind,dark,mobile)
            path=OUT/(stem+'.svg')
            path.write_text(source)
            subprocess.run(['rsvg-convert',str(path),'-o',str(OUT/(stem+'.png'))],check=True)
print('Generated 12 SVG sources and 12 PNG assets.')
