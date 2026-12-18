"""Builds every README graphic (assets/readme/*.svg) in the pixel-valley style.
Run from repo root:  python scripts/build_readme.py"""
import base64, os, html
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(R, 'assets', 'readme'); os.makedirs(OUT, exist_ok=True)
E = html.escape
CREAM, PAPER, INK, SOFT, OLIVE, SKY = '#f5f0e3', '#fbf8f0', '#1b2230', '#4b5566', '#6b8f23', '#86c3f3'

def b64(p): return base64.b64encode(open(os.path.join(R, p), 'rb').read()).decode()
def png(p): return 'data:image/png;base64,' + b64(p)
def fonts(*n):
    fam = {'px7': ('PX', 700), 'px5': ('PX', 500), 'in4': ('IN', 400), 'in6': ('IN', 600)}
    css = ''.join("@font-face{font-family:'%s';font-weight:%d;src:url(data:font/woff2;base64,%s) format('woff2')}" % (fam[k][0], fam[k][1], b64(f'assets/fonts/{k}.woff2')) for k in n)
    return css + ".px{font-family:'PX',monospace}.in{font-family:'IN',sans-serif}image{image-rendering:pixelated;image-rendering:crisp-edges}" \
                 ".rv{animation:rv .8s cubic-bezier(.2,.8,.2,1) both}@keyframes rv{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}" \
                 "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
def svg(w, h, body, f=('px7', 'px5', 'in4', 'in6')):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<style>{fonts(*f)}</style>{body}</svg>')
def save(n, s): open(os.path.join(OUT, n), 'w').write(s); print(f'{n:22s}{len(s)//1024:5d} KB')
def pxbox(x, y, w, h, fill=PAPER, b=3, col=INK):
    """rectangle with a pixel border whose corners are notched"""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'
            f'<rect x="{x}" y="{y-b}" width="{w}" height="{b}" fill="{col}"/><rect x="{x}" y="{y+h}" width="{w}" height="{b}" fill="{col}"/>'
            f'<rect x="{x-b}" y="{y}" width="{b}" height="{h}" fill="{col}"/><rect x="{x+w}" y="{y}" width="{b}" height="{h}" fill="{col}"/>')
def img(href, x, y, w, h, extra=''): return f'<image href="{href}" xlink:href="{href}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none" {extra}/>'

# ------------------------------------------------------------------ hero
def hero():
    W, H, S = 1152, 648, 3
    L = lambda k: img(png(f'assets/scene/day-{k}.png'), 0, 0, W, H)
    sheet = png('assets/scene/ritik-sheet.png')
    sw, sh = 14 * S * 1.15, 23 * S * 1.15
    frame = (f'<svg x="0" y="0" width="{sw:.1f}" height="{sh:.1f}" viewBox="0 0 14 23">'
             f'<image href="{sheet}" xlink:href="{sheet}" x="0" y="0" width="70" height="23">'
             f'<animate attributeName="x" values="-14;0;-42;0" dur=".56s" repeatCount="indefinite" calcMode="discrete"/></image></svg>')
    y0 = 590 - sh
    walker = (f'<g><animateTransform attributeName="transform" type="translate" values="180 {y0:.0f};840 {y0:.0f};840 {y0:.0f};180 {y0:.0f};180 {y0:.0f}" keyTimes="0;.46;.5;.96;1" dur="22s" repeatCount="indefinite"/>'
              f'<rect x="{sw*.1:.0f}" y="{sh-3:.0f}" width="{sw*.8:.0f}" height="5" fill="#1b2230" opacity=".2"/>'
              f'<g transform="translate({sw/2:.1f} 0)"><g><animateTransform attributeName="transform" type="scale" values="1 1;-1 1" keyTimes="0;.48" dur="22s" repeatCount="indefinite" calcMode="discrete"/>'
              f'<g transform="translate({-sw/2:.1f} 0)">{frame}</g></g></g></g>')
    btn = lambda x, w, label, dark: pxbox(x, 318, w, 50, INK if dark else PAPER) + f'<text x="{x+w/2}" y="350" text-anchor="middle" class="px" font-weight="500" font-size="19" fill="{PAPER if dark else INK}">{label}</text>'
    body = (L('sky') + f'<g>{L("clouds")}<animateTransform attributeName="transform" type="translate" values="-30 0;30 0;-30 0" dur="80s" repeatCount="indefinite"/></g>'
            + L('far') + L('mid') + L('side') + L('meadow') + walker +
            f'<text x="576" y="196" text-anchor="middle" class="px rv" font-weight="700" font-size="112" fill="{INK}" letter-spacing="-1">hey, i’m ritik.</text>'
            f'<g class="rv" style="animation-delay:.2s"><text x="576" y="250" text-anchor="middle" class="in" font-size="23" fill="{INK}">b.tech ai/ml, bengaluru. i find patterns in data</text>'
            f'<text x="576" y="280" text-anchor="middle" class="in" font-size="23" fill="{INK}">and build the apps around them.</text></g>'
            f'<g class="rv" style="animation-delay:.4s">{btn(408, 176, "see my work ↓", True)}{btn(602, 140, "my site ↗", False)}</g>'
            + pxbox(18, 606, 170, 28, PAPER, 2) + f'<text x="103" y="626" text-anchor="middle" class="px" font-weight="500" font-size="15" fill="{INK}">hi! i’m ritik</text>')
    save('hero.svg', svg(W, H, body))

# ------------------------------------------------------------------ big section title
def title(n, lines, sub=None, w=1152):
    h = 40 + len(lines) * 86 + (40 if sub else 10)
    t = ''.join(f'<text x="24" y="{108 + i*86}" class="px" font-weight="700" font-size="88" fill="{INK}" letter-spacing="-1">{E(l)}</text>' for i, l in enumerate(lines))
    if sub: t += f'<text x="28" y="{h-18}" class="in" font-size="21" fill="{SOFT}">{E(sub)}</text>'
    save(f'title-{n}.svg', svg(w, h, f'<rect width="{w}" height="{h}" fill="{CREAM}"/><g class="rv">{t}</g>', f=('px7', 'in4')))

# ------------------------------------------------------------------ "where i've built" tiles
def where():
    W, H = 1152, 190
    tiles = [('ISRO BAH 2026', 'team lead · LUPEX — Bhāskara II'), ('Polaris', 'school of technology · b.tech ai/ml'),
             ('TCGA', 'cancer genomics, ~1,100 patients'), ('with Prakhar', 'co-builder on two projects')]
    b = f'<rect width="{W}" height="{H}" fill="{CREAM}"/>' + pxbox(27, 14, 300, 36, INK) + f'<rect x="42" y="28" width="9" height="9" fill="{OLIVE}"/><text x="62" y="38" class="px" font-weight="500" font-size="16" fill="{PAPER}">hackathons, study and teams</text>'
    tw = (W - 54 - 3 * 18) / 4
    for i, (a, s) in enumerate(tiles):
        x = 27 + i * (tw + 18)
        b += f'<g class="rv" style="animation-delay:{i*.1:.1f}s">' + pxbox(x, 72, tw, 100) + f'<text x="{x+tw/2:.0f}" y="118" text-anchor="middle" class="px" font-weight="700" font-size="22" fill="{INK}">{E(a)}</text><text x="{x+tw/2:.0f}" y="146" text-anchor="middle" class="in" font-size="15" fill="{SOFT}">{E(s)}</text></g>'
    save('where.svg', svg(W, H, b, f=('px7', 'px5', 'in4')))

# ------------------------------------------------------------------ project cards
PROJ = [('cancer', 'cancer-subtype-discovery', 'research', [('3', 'subtypes found'), ('~1,100', 'tcga patients')], 'subtypes',
         ['unsupervised clustering on gene expression.', 'found three subtypes where two are usually reported.']),
        ('vayu', 'vayu · isro bah 2026', 'team lead', [('PINN', '+ LSTM'), ('AQI', '+ HCHO hotspots')], 'vayu',
         ['air-quality and formaldehyde hotspots from', 'satellite data, with uncertainty-aware forecasts.']),
        ('skillmap', 'skillmap ai', 'co-builder', [('AI', 'career mentor'), ('3', 'gaps · roadmap · mentors')], 'skillmap',
         ['an ai career mentor. finds your skill gaps,', 'plans a roadmap and matches you with mentors.']),
        ('monastery', 'monastery360', 'shipped', [('360°', 'panoramas'), ('web', 'no install')], 'monastery360',
         ['walk through ancient monasteries in your', 'browser with interactive 360° panoramas.'])]
def cards():
    for k, host, role, stats, name, desc in PROJ:
        W, H = 560, 590
        b = f'<rect width="{W}" height="{H}" fill="{CREAM}"/>'
        b += pxbox(6, 6, W - 12, 352, INK)
        b += f'<rect x="20" y="20" width="11" height="11" fill="{SKY}"/><text x="42" y="31" class="px" font-weight="500" font-size="16" fill="{PAPER}">{E(host)}</text>'
        b += ''.join(f'<rect x="{W-72+i*16}" y="20" width="11" height="11" fill="{"#5b6474" if i<2 else PAPER}"/>' for i in range(3))
        b += img(png(f'assets/art/{k}.png'), 9, 42, W - 18, 313)
        # chips
        x = 8; y = 386
        def chip(x, label, bold='', dark=False):
            w = (len(label) + len(bold)) * 8.6 + (30 if dark else 22) + (6 if bold else 0)
            s = pxbox(x, y, w, 30, INK if dark else PAPER, 2)
            if dark: s += f'<rect x="{x+11}" y="{y+11}" width="8" height="8" fill="{OLIVE}"/>'
            tx = x + (26 if dark else 11)
            s += f'<text x="{tx}" y="{y+20}" class="px" font-size="14" fill="{PAPER if dark else INK}"><tspan font-weight="700">{E(bold)}</tspan>{" " if bold else ""}<tspan font-weight="500">{E(label)}</tspan></text>'
            return s, w
        s, w = chip(x, role, dark=True); b += s; x += w + 12
        for a, l in stats:
            s, w = chip(x, l, a); b += s; x += w + 12
        b += f'<text x="4" y="478" class="px" font-weight="700" font-size="58" fill="{INK}">{E(name)}</text>'
        b += ''.join(f'<text x="6" y="{516+i*26}" class="in" font-size="18" fill="{SOFT}">{E(l)}</text>' for i, l in enumerate(desc))
        save(f'card-{k}.svg', svg(W, H, f'<g class="rv">{b}</g>'))

# ------------------------------------------------------------------ research steps
def steps():
    W, H = 1152, 230
    S = [('01', 'select', ['keep the 2,000 most variable', 'genes by median abs. deviation.']), ('02', 'compress', ['PCA down to the components', 'that actually carry signal.']),
         ('03', 'cluster', ['no labels in the loop.', 'three stable groups.']), ('04', 'scale', ['now testing on TCGA:', '~1,100 patients, many cancers.'])]
    b = f'<rect width="{W}" height="{H}" fill="{CREAM}"/>'
    tw = (W - 54 - 3 * 18) / 4
    for i, (n, t, d) in enumerate(S):
        x = 27 + i * (tw + 18)
        b += f'<g class="rv" style="animation-delay:{i*.12:.2f}s">' + pxbox(x, 20, tw, 190) + f'<text x="{x+20}" y="68" class="px" font-weight="700" font-size="36" fill="{OLIVE}">{n}</text><text x="{x+20}" y="104" class="px" font-weight="700" font-size="22" fill="{INK}">{t}</text>'
        b += ''.join(f'<text x="{x+20}" y="{140+j*22}" class="in" font-size="15" fill="{SOFT}">{E(l)}</text>' for j, l in enumerate(d)) + '</g>'
    save('steps.svg', svg(W, H, b, f=('px7', 'in4')))

# ------------------------------------------------------------------ about + right now
def about():
    W, H = 1152, 470
    left = ["i'm ritik, a b.tech ai/ml student at polaris", "school of technology in bengaluru.", "",
            "i like the whole pipeline: the maths that finds", "structure in messy data, and the backend,", "database and front-end that make it usable.", "",
            "i led a team at the isro bharatiya antariksh", "hackathon 2026, and i build most things with", "my friend prakhar."]
    b = f'<rect width="{W}" height="{H}" fill="{CREAM}"/><text x="24" y="92" class="px" font-weight="700" font-size="82" fill="{INK}">a bit about me</text>'
    b += ''.join(f'<text x="28" y="{160+i*29}" class="in" font-size="20" fill="{INK if i<2 else SOFT}">{E(l)}</text>' for i, l in enumerate(left) if l)
    x0, y0, w = 640, 130, 486
    b += '<g class="rv">' + pxbox(x0, y0, w, 316) + f'<text x="{x0+26}" y="{y0+44}" class="px" font-weight="700" font-size="26" fill="{INK}">right now</text>'
    for i, t in enumerate(['scaling cancer-subtype discovery to tcga', 'building skillmap ai with prakhar', 'learning go and variational autoencoders']):
        b += f'<rect x="{x0+28}" y="{y0+66+i*28}" width="9" height="9" fill="{OLIVE}"/><text x="{x0+48}" y="{y0+75+i*28}" class="in" font-size="17" fill="{INK}">{t}</text>'
    b += f'<text x="{x0+26}" y="{y0+186}" class="px" font-weight="700" font-size="26" fill="{INK}">what i use</text>'
    x = x0 + 28; y = y0 + 206
    for u in ['python', 'pytorch', 'scikit-learn', 'fastapi', 'postgresql', 'neo4j', 'next.js', 'react', 'docker', 'go', 'three.js', 'vercel']:
        cw = len(u) * 8.6 + 20
        if x + cw > x0 + w - 20: x = x0 + 28; y += 40
        b += pxbox(x, y, cw, 26, CREAM, 2) + f'<text x="{x+10}" y="{y+18}" class="px" font-weight="500" font-size="14" fill="{INK}">{u}</text>'
        x += cw + 10
    b += '</g>'
    save('about.svg', svg(W, H, b, f=('px7', 'px5', 'in4')))

# ------------------------------------------------------------------ sunset contact
def contact():
    W, H, S = 1152, 648, 3
    b = img(png('assets/scene/sunset.png'), 0, 0, W, H)
    b += f'<text x="576" y="150" text-anchor="middle" class="px rv" font-weight="700" font-size="96" fill="{INK}">building something?</text>'
    b += '<g class="rv" style="animation-delay:.2s">' + pxbox(400, 186, 352, 112, INK) + f'<text x="576" y="272" text-anchor="middle" class="px" font-weight="700" font-size="96" fill="{PAPER}">say hi.</text></g>'
    b += '<g class="rv" style="animation-delay:.4s">' + pxbox(316, 334, 520, 170) + f'<text x="576" y="378" text-anchor="middle" class="in" font-size="20" fill="{INK}">internships, research collabs, hackathon teams.</text>'
    b += f'<text x="576" y="404" text-anchor="middle" class="in" font-size="20" fill="{INK}">i read everything on github.</text>'
    b += pxbox(396, 432, 200, 46, OLIVE, 2) + f'<text x="496" y="461" text-anchor="middle" class="px" font-weight="500" font-size="17" fill="#fff">follow on github ↗</text>'
    b += pxbox(612, 432, 144, 46, INK, 2) + f'<text x="684" y="461" text-anchor="middle" class="px" font-weight="500" font-size="17" fill="{PAPER}">my site ↗</text></g>'
    b += pxbox(30, 596, W - 60, 34) + f'<text x="50" y="619" class="px" font-weight="500" font-size="16" fill="{INK}">made in bengaluru · 2026</text><text x="{W-50}" y="619" text-anchor="end" class="px" font-weight="500" font-size="16" fill="{INK}">thanks for scrolling ↑</text>'
    save('contact.svg', svg(W, H, b))

if __name__ == '__main__':
    hero(); where(); cards(); steps(); about(); contact()
    title('where', ["where i've built"]); title('work', ["things i've built"])
    title('research', ['3 clusters where', 'there should be 2.'], 'my current research: cancer subtypes from gene expression, without labels.')
    title('numbers', ['github, in numbers'], 'refreshed every night by a github action.')
