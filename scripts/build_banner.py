#!/usr/bin/env python3
"""Generate the animated profile banner.

Usage, from the repo root:

    python3 scripts/build_banner.py assets/banner.svg

Edit PHRASES to change the typed line and CHIPS to change the floating tech
chips, then run the command again and commit the regenerated SVG. Keep each
phrase under about 45 characters so it stays clear of the chips.
"""
import sys

W, H = 1200, 380
X0 = 64                     # left text margin
FS = 24                     # typed-line font size
CW = round(FS * 0.6, 2)     # monospace advance; textLength pins it on every font
PHRASES = [
    "I build APIs, services and databases.",
    "Specified clearly. Built to hold.",
    "6+ years shipping backends in production.",
    "Currently building REST APIs in Go.",
]
SLOT, HOLD, DELETE, TYPE = 4.6, 2.5, 0.6, 1.3   # seconds per phrase
TOTAL = SLOT * len(PHRASES)

MONO = 'ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace'
SANS = '-apple-system,BlinkMacSystemFont,"Segoe UI","Helvetica Neue",Helvetica,Arial,sans-serif'

# (label, x, y, dot colour, float duration, float delay)
CHIPS = [
    ("Go", 792, 78, "#00ADD8", 6.0, -1.0),
    ("Node.js", 892, 60, "#5FA04E", 7.5, -3.2),
    ("NestJS", 1030, 88, "#E0234E", 6.8, -0.4),
    ("PostgreSQL", 770, 142, "#6E8BFF", 8.2, -2.1),
    ("MongoDB", 944, 134, "#47A248", 6.4, -4.0),
    ("AWS", 1078, 158, "#FF9900", 7.1, -1.7),
    ("Docker", 832, 206, "#2496ED", 7.8, -5.0),
    ("MySQL", 974, 200, "#5BA3D0", 6.6, -2.8),
]


def events(i, n):
    """(time, visible chars) steps for phrase i: full at its slot start, deleted, retyped before the next loop."""
    start = i * SLOT
    ev = [((start - TYPE + k * TYPE / n) % TOTAL, k) for k in range(1, n + 1)]
    ev += [(start + HOLD + (n - k) * DELETE / n, k) for k in range(n - 1, -1, -1)]
    ev = [(0.0 if abs(t - TOTAL) < 1e-9 else t, k) for t, k in ev]
    return ev


def animate(attr, steps, to_value):
    steps = sorted(steps)
    if steps[0][0] > 1e-9:
        steps.insert(0, (0.0, 0))
    times = ";".join("%.5f" % (t / TOTAL) for t, _ in steps)
    values = ";".join(to_value(k) for _, k in steps)
    return ('<animate attributeName="%s" calcMode="discrete" dur="%ss" repeatCount="indefinite" '
            'keyTimes="%s" values="%s"/>' % (attr, TOTAL, times, values))


def wave(y, a):
    pts = "M0,%d" % y
    for k in range(4):
        x, s = k * 600, (-a if k % 2 == 0 else a)
        pts += " C%d,%d %d,%d %d,%d" % (x + 200, y + s, x + 400, y + s, x + 600, y)
    return pts + " V%d H0Z" % H


def main(out):
    typed, cursor_steps = [], []
    for i, phrase in enumerate(PHRASES):
        n = len(phrase)
        ev = events(i, n)
        cursor_steps += ev
        width = animate("width", list(ev), lambda k: "%.2f" % (k * CW))
        full = n * CW if i == 0 else 0
        typed.append(
            '<clipPath id="c%d"><rect x="%d" y="226" width="%.2f" height="40">%s</rect></clipPath>\n'
            '<text clip-path="url(#c%d)" x="%d" y="254" textLength="%.2f" lengthAdjust="spacing">%s</text>'
            % (i, X0, full, width, i, X0, n * CW, phrase))
    cursor = animate("x", cursor_steps, lambda k: "%.2f" % (X0 + k * CW + 4))

    chips = []
    for label, x, y, colour, dur, delay in CHIPS:
        w = round(len(label) * 10.4 + 46)
        chips.append(
            '<g class="chip" style="animation-duration:%ss;animation-delay:%ss">'
            '<rect x="%d" y="%d" width="%d" height="38" rx="19" fill="#fff" fill-opacity=".09" stroke="#fff" stroke-opacity=".22"/>'
            '<circle cx="%d" cy="%d" r="5" fill="%s"/>'
            '<text x="%d" y="%d">%s</text></g>'
            % (dur, delay, x, y, w, x + 20, y + 19, colour, x + 34, y + 25, label))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">Manjish Pradhan. Backend Software Engineer, Bhaktapur, Nepal. I build APIs, services and databases.</title>
<style>
.blob{{animation:drift 16s ease-in-out infinite alternate}}
.b2{{animation-duration:21s;animation-delay:-6s}}.b3{{animation-duration:18s;animation-delay:-11s}}.b4{{animation-duration:24s;animation-delay:-3s}}
.w{{animation:slide 20s linear infinite}}.w2{{animation-duration:13s;animation-direction:reverse}}.w3{{animation-duration:9s}}
.chip{{animation:float 7s ease-in-out infinite alternate}}
.chip text{{font:600 17px {SANS};fill:#f8fafc}}
.cur{{animation:blink 1s steps(1) infinite}}
.sheen{{animation:sheen 7s ease-in-out infinite}}
@keyframes drift{{to{{transform:translate(90px,46px) scale(1.12)}}}}
@keyframes slide{{to{{transform:translateX(-{W}px)}}}}
@keyframes float{{from{{transform:translateY(-7px)}}to{{transform:translateY(7px)}}}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes sheen{{0%,55%{{transform:translateX(-520px)}}100%{{transform:translateX(900px)}}}}
@media (prefers-reduced-motion:reduce){{.blob,.w,.chip,.cur,.sheen{{animation:none}}}}
</style>
<defs>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="24"/></clipPath>
<filter id="soft" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="72"/></filter>
<pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#fff" fill-opacity=".075"/></pattern>
<linearGradient id="ink" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#a7f3d0"/><stop offset="1" stop-color="#c4b5fd"/></linearGradient>
<linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="nameclip"><text x="{X0 - 4}" y="198" font-family='{SANS}' font-weight="800" font-size="80" letter-spacing="-2">Manjish Pradhan</text></clipPath>
</defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="#070b18"/>
<g filter="url(#soft)">
<circle class="blob" cx="160" cy="40" r="200" fill="#0d9488" fill-opacity=".6"/>
<circle class="blob b2" cx="960" cy="90" r="230" fill="#7c3aed" fill-opacity=".6"/>
<circle class="blob b3" cx="560" cy="400" r="210" fill="#2563eb" fill-opacity=".5"/>
<circle class="blob b4" cx="1160" cy="360" r="150" fill="#db2777" fill-opacity=".4"/>
</g>
<rect width="{W}" height="{H}" fill="url(#dots)"/>
<path class="w" d="{wave(318, 22)}" fill="#2dd4bf" fill-opacity=".16"/>
<path class="w w2" d="{wave(334, 16)}" fill="#a78bfa" fill-opacity=".2"/>
<path class="w w3" d="{wave(352, 11)}" fill="#60a5fa" fill-opacity=".24"/>

<text x="{X0}" y="112" font-family='{MONO}' font-size="17" letter-spacing="3.2" fill="#5eead4">BACKEND SOFTWARE ENGINEER  /  BHAKTAPUR, NEPAL</text>
<text x="{X0 - 4}" y="198" font-family='{SANS}' font-weight="800" font-size="80" letter-spacing="-2" fill="url(#ink)">Manjish Pradhan</text>
<g clip-path="url(#nameclip)"><rect class="sheen" x="0" y="120" width="220" height="100" fill="url(#shine)" transform="skewX(-18)"/></g>

<g font-family='{MONO}' font-size="{FS}" fill="#e2e8f0">
{chr(10).join(typed)}
</g>
<rect class="cur" x="{X0 + len(PHRASES[0]) * CW + 4:.2f}" y="232" width="12" height="28" rx="2" fill="#2dd4bf">{cursor}</rect>

{chr(10).join(chips)}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="23.5" fill="none" stroke="#fff" stroke-opacity=".1"/>
</svg>
'''
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote %s (%d bytes), cycle %.1fs, char width %.2f" % (out, len(svg.encode()), TOTAL, CW))


if __name__ == "__main__":
    main(sys.argv[1])
