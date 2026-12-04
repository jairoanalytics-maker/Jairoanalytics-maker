"""Cards de links e pílula de visitas para o README (SVG puro, sem fontes externas).

As letras são desenhadas como traços (estilo técnico largo, cantos arredondados),
então aparecem iguais em qualquer navegador/celular.
"""
import base64, math, os, sys

BG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bg")


def bg_uri(name):
    f = os.path.join(BG_DIR, f"{name}.jpg")
    if not os.path.exists(f):
        return None
    return "data:image/jpeg;base64," + base64.b64encode(open(f, "rb").read()).decode()

R = 0.30     # raio dos cantos das letras
GP = 0.28    # folga dos cortes


def rpath(pts, r=R, closed=False):
    """polilinha com cantos arredondados (quadráticas)."""
    if len(pts) < 3:
        return "M{:.3f},{:.3f} L{:.3f},{:.3f}".format(*pts[0], *pts[1])
    P = pts + ([pts[0], pts[1]] if closed else [])

    def toward(a, b, d):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        k = min(d, L / 2) / L
        return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)

    out = ["M{:.3f},{:.3f}".format(*(toward(P[0], P[1], r) if closed else P[0]))]
    for i in range(1, len(P) - 1):
        a, v, b = P[i - 1], P[i], P[i + 1]
        out.append("L{:.3f},{:.3f} Q{:.3f},{:.3f} {:.3f},{:.3f}".format(*toward(v, a, r), *v, *toward(v, b, r)))
    out.append("Z" if closed else "L{:.3f},{:.3f}".format(*P[-1]))
    return " ".join(out)


def poly(pts):
    return "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in pts)


def arc(cx, cy, r, a0, a1, n=40):
    """arco em coordenadas com y para baixo (0° = direita, 90° = baixo)."""
    return [(cx + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t)))
            for t in [a0 + (a1 - a0) * k / (n - 1) for k in range(n)]]


# mesmas letras ultrafinas do nome no banner (y para baixo: 0 = topo, 1 = base)
G = 0.10
GLYPHS = {
    "A": (0.92, [poly([(0, 1), (0.46, 0), (0.92, 1)]), poly([(0.30, 0.70), (0.62, 0.70)])]),
    "C": (0.88, [poly(arc(0.5, 0.5, 0.5, -40, -320))]),
    "D": (0.92, [poly([(0, 0), (0, 1)]), poly([(G, 0), (0.42, 0)] + arc(0.42, 0.5, 0.5, -90, 90)[1:] + [(G, 1)])]),
    "E": (0.70, [poly([(0, 0), (0.70, 0)]), poly([(0, 0.5), (0.58, 0.5)]), poly([(0, 1), (0.70, 1)])]),
    "G": (0.96, [poly(arc(0.5, 0.5, 0.5, -40, -360) + [(0.6, 0.5)])]),
    "I": (0.0, [poly([(0, 0), (0, 1)])]),
    "J": (0.72, [poly([(0.72, 0), (0.72, 0.64)] + arc(0.36, 0.64, 0.36, 0, 180)[1:])]),
    "K": (0.74, [poly([(0, 0), (0, 1)]), poly([(0.74, 0), (0.16, 0.5), (0.74, 1)])]),
    "L": (0.66, [poly([(0, 0), (0, 1 - G)]), poly([(G, 1), (0.66, 1)])]),
    "M": (0.92, [poly([(0, 1), (0, 0), (0.46, 0.62), (0.92, 0), (0.92, 1)])]),
    "N": (0.82, [poly([(0, 1), (0, G)]), poly([(G * 0.4, 0), (0.82 - G * 0.4, 1)]), poly([(0.82, 1 - G), (0.82, 0)])]),
    "O": (1.0, [poly(arc(0.5, 0.5, 0.5, 0, 360, 72))]),
    "P": (0.76, [poly([(0, 0), (0, 1)]), poly([(G, 0), (0.5, 0)] + arc(0.5, 0.26, 0.26, -90, 90)[1:] + [(G, 0.52)])]),
    "R": (0.78, [poly([(0, 0), (0, 1)]), poly([(G, 0), (0.5, 0)] + arc(0.5, 0.25, 0.25, -90, 90)[1:] + [(G, 0.5)]),
                 poly([(0.42, 0.5 + G * 0.6), (0.78, 1)])]),
    "S": (0.74, [poly(arc(0.37, 0.25, 0.25, -20, -270) + arc(0.37, 0.75, 0.25, -90, 160)[1:])]),
    "T": (0.82, [poly([(0, 0), (0.82, 0)]), poly([(0.41, G * 1.4), (0.41, 1)])]),
    "V": (0.92, [poly([(0, 0), (0.46, 1), (0.92, 0)])]),
    "F": (0.66, [poly([(0.66, 0), (0, 0), (0, 1)]), poly([(0, 0.5), (0.56, 0.5)])]),
    "Ç": (0.88, [poly(arc(0.5, 0.5, 0.5, -40, -320)), poly([(0.5, 1.04), (0.5, 1.13), (0.38, 1.24)])]),
    "Õ": (1.0, [poly(arc(0.5, 0.5, 0.5, 0, 360, 72)), poly([(0.26, -0.16), (0.42, -0.27), (0.58, -0.17), (0.74, -0.28)])]),
    " ": (0.6, []),
    ".": (0.0, [poly([(0, 0.97), (0, 1.0)])]),
    "0": (0.74, [poly([(0.37 + 0.37 * math.cos(math.radians(t)), 0.5 + 0.5 * math.sin(math.radians(t)))
                       for t in range(0, 361, 6)])]),
    "1": (0.36, [poly([(0, 0.2), (0.36, 0), (0.36, 1)])]),
    "2": (0.72, [poly(arc(0.36, 0.3, 0.32, 200, 360)[0:] + [(0.68, 0.36), (0, 1), (0.72, 1)])]),
    "3": (0.70, [poly(arc(0.33, 0.25, 0.25, 200, 450)[:] + [(0.30, 0.5)]),
                 poly([(0.30, 0.5)] + arc(0.33, 0.75, 0.25, -90, 160)[1:])]),
    "4": (0.74, [poly([(0.56, 1), (0.56, 0), (0, 0.68), (0.74, 0.68)])]),
    "5": (0.70, [poly([(0.66, 0), (0.06, 0), (0.02, 0.44)] + arc(0.33, 0.70, 0.30, -120, 160)[1:])]),
    "6": (0.72, [poly([(0.62, 0.02), (0.10, 0.58)]), poly(arc(0.36, 0.68, 0.32, 0, 360, 60))]),
    "7": (0.70, [poly([(0, 0), (0.70, 0), (0.24, 1)])]),
    "8": (0.70, [poly(arc(0.35, 0.25, 0.25, 0, 360, 48)), poly(arc(0.35, 0.74, 0.26, 0, 360, 48))]),
    "9": (0.72, [poly(arc(0.36, 0.32, 0.32, 0, 360, 60)), poly([(0.66, 0.42), (0.14, 0.98)])]),
}


def word(s, x, y, cap, track):
    out, cx = [], x
    for i, ch in enumerate(s):
        gw, ps = GLYPHS[ch]
        out += [f'<path transform="translate({cx:.2f},{y:.2f}) scale({cap})" d="{p}" '
                f'vector-effect="non-scaling-stroke"/>' for p in ps]
        cx += gw * cap + (track * cap if i < len(s) - 1 else 0)
    return out, cx - x


def wordwidth(s, cap, track):
    return word(s, 0, 0, cap, track)[1]


# ícones preenchidos (caixa 48x48), com a cor de cada rede
ICONS = {
    "linkedin": ("#3b9eff",
                 '<rect x="7" y="18" width="7.5" height="23" rx="1.5"/>'
                 '<circle cx="10.75" cy="9.5" r="4.6"/>'
                 '<path d="M19.5 18h7.2v3.3c1.4-2.4 4-3.9 7.2-3.9 5.4 0 7.6 3.5 7.6 9.3V41h-7.5V28.4'
                 'c0-3-1-4.6-3.5-4.6-2.8 0-4.3 1.9-4.3 4.9V41h-6.7z"/>'),
    "gmail": ("#ff5a4a",
              '<path d="M5 14.5c0-2.6 3-4 5-2.4L24 23l14-10.9c2-1.6 5-.2 5 2.4V38c0 1.7-1.3 3-3 3h-5.5'
              'V23.8L24 32.2 13.5 23.8V41H8c-1.7 0-3-1.3-3-3z"/>'),
    "instagram": ("url(#ig)",
                  '<path fill-rule="evenodd" d="M15 5h18c5.5 0 10 4.5 10 10v18c0 5.5-4.5 10-10 10H15'
                  'C9.5 43 5 38.5 5 33V15C5 9.5 9.5 5 15 5zm0 4.2C11.8 9.2 9.2 11.8 9.2 15v18'
                  'c0 3.2 2.6 5.8 5.8 5.8h18c3.2 0 5.8-2.6 5.8-5.8V15c0-3.2-2.6-5.8-5.8-5.8z'
                  'M24 14.6a9.4 9.4 0 1 1 0 18.8 9.4 9.4 0 0 1 0-18.8zm0 4.2a5.2 5.2 0 1 0 0 10.4'
                  ' 5.2 5.2 0 0 0 0-10.4z"/><circle cx="34.3" cy="13.8" r="2.4"/>'),
    "code": ("#3fdc6a",
             '<g fill="none" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round">'
             '<path d="M14 12L4 22l10 10M30 12l10 10"/><path d="M25.5 7l-7 30"/></g>'
             '<g transform="translate(36 35)"><path d="M-1.6-9h3.2l.6 2.6 2.3 1 2.3-1.4 2.2 2.2-1.4 2.3 1 2.3'
             ' 2.6.6v3.2l-2.6.6-1 2.3 1.4 2.3-2.2 2.2-2.3-1.4-2.3 1-.6 2.6h-3.2l-.6-2.6-2.3-1-2.3 1.4'
             '-2.2-2.2 1.4-2.3-1-2.3-2.6-.6v-3.2l2.6-.6 1-2.3-1.4-2.3 2.2-2.2 2.3 1.4 2.3-1z"/>'
             '<circle r="2.8" fill="#0b1522"/></g>'),
    "medal": ("#f5b942",
              '<path d="M14 3h7l3 9-4.5 2zM34 3h-7l-3 9 4.5 2z"/>'
              '<path fill-rule="evenodd" d="M24 14a14 14 0 1 1 0 28 14 14 0 0 1 0-28zm0 4.2a9.8 9.8 0 1 0 0 19.6'
              ' 9.8 9.8 0 0 0 0-19.6z"/>'
              '<path d="M24 21.5l2 4.1 4.5.6-3.3 3.1.8 4.4-4-2.2-4 2.2.8-4.4-3.3-3.1 4.5-.6z"/>'),
    "eye": ("#fbbf24",
            '<path fill-rule="evenodd" d="M24 11c9 0 16.4 5.4 20 13-3.6 7.6-11 13-20 13S7.6 31.6 4 24'
            'C7.6 16.4 15 11 24 11zm0 5.5a7.5 7.5 0 1 0 0 15 7.5 7.5 0 0 0 0-15z"/>'
            '<circle cx="24" cy="24" r="3.4"/>'),
}

DEFS = '''<defs>
    <linearGradient id="glass" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#1b3550" stop-opacity="0.30"/>
      <stop offset="1" stop-color="#07111d" stop-opacity="0.58"/>
    </linearGradient>
    <linearGradient id="shine" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.16"/>
      <stop offset="0.45" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="sw" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#a5f3fc" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#e0fbff" stop-opacity="0.22"/>
      <stop offset="1" stop-color="#a5f3fc" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="ig" x1="0" y1="1" x2="1" y2="0">
      <stop offset="0" stop-color="#feda75"/>
      <stop offset="0.3" stop-color="#fa7e1e"/>
      <stop offset="0.62" stop-color="#d62976"/>
      <stop offset="1" stop-color="#962fbf"/>
    </linearGradient>
    <filter id="halo" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="3.2"/>
    </filter>
    <filter id="shadow" x="-10%" y="-40%" width="120%" height="180%">
      <feDropShadow dx="0" dy="1" stdDeviation="1.4" flood-color="#000" flood-opacity="0.75"/>
    </filter>
    <filter id="soft" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="1.2" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>'''

M = 6          # margem para o brilho da borda


def enter_open(t):
    """abre o grupo que entra deslizando da esquerda com fade, no tempo t (s)."""
    ks = 'calcMode="spline" keyTimes="0;1" keySplines="0.22 0.8 0.3 1"'
    return (f'<g opacity="0" transform="translate(-22 0)">'
            f'<animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" dur="0.9s" fill="freeze" {ks}/>'
            f'<animateTransform attributeName="transform" type="translate" from="-22 0" to="0 0" '
            f'begin="{t:.2f}s" dur="0.9s" fill="freeze" {ks}/>')
CARD_W, CARD_H = 196, 112
TXT = "#eef9ff"


def frame(x, y, W, H, r, delay, clip_id, bg=None, art=""):
    img = ""
    if art:
        img = f'<g clip-path="url(#{clip_id})">{art}</g>'
    elif bg:
        img = (f'<image href="{bg}" x="{x}" y="{y}" width="{W}" height="{H}" '
               f'preserveAspectRatio="xMidYMid slice" clip-path="url(#{clip_id})"/>')
    return f'''<clipPath id="{clip_id}"><rect x="{x}" y="{y}" width="{W}" height="{H}" rx="{r}"/></clipPath>
  <rect x="{x}" y="{y}" width="{W}" height="{H}" rx="{r}" fill="none" stroke="#5ee7f9" stroke-width="2.4" opacity="0.55" filter="url(#halo)"/>
  <rect x="{x}" y="{y}" width="{W}" height="{H}" rx="{r}" fill="#0a1320"/>
  {img}
  <rect x="{x}" y="{y}" width="{W}" height="{H}" rx="{r}" fill="url(#glass)"/>
  <rect x="{x}" y="{y}" width="{W}" height="{H}" rx="{r}" fill="url(#shine)"/>
  <g clip-path="url(#{clip_id})">
    <rect x="{x - 70}" y="{y}" width="70" height="{H}" fill="url(#sw)">
      <animate attributeName="x" values="{x - 70};{x + W + 10};{x + W + 10}" keyTimes="0;0.3;1" dur="6s" begin="{delay}s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="{x}" y="{y}" width="{W}" height="{H}" rx="{r}" fill="none" stroke="#7ff0ff" stroke-width="1.6"/>'''


def icon(kind, cx, cy, size):
    color, body = ICONS[kind]
    s = size / 48
    return (f'<g transform="translate({cx - size / 2:.2f},{cy - size / 2:.2f}) scale({s:.4f})" '
            f'fill="{color}" stroke="{color}" filter="url(#soft)">{body}</g>')


def card(name, label, kind, delay, out_dir):
    W, H = CARD_W + 2 * M, CARD_H + 2 * M
    cap, track = 12.5, 0.42
    tw = wordwidth(label, cap, track)
    if tw > CARD_W - 30:  # rótulos longos encolhem para caber
        cap *= (CARD_W - 30) / tw
        tw = wordwidth(label, cap, track)
    glyphs, _ = word(label, (W - tw) / 2, M + 77, cap, track)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label.title()}">
  {DEFS}
  {enter_open(0.25 + delay)}
  {frame(M, M, CARD_W, CARD_H, 14, delay + 1.6, "c", bg_uri(name))}
  {icon(kind, W / 2, M + 38, 46)}
  <g fill="none" stroke="{TXT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" filter="url(#shadow)">
    {"".join(glyphs)}
  </g>
  </g>
</svg>
'''
    open(os.path.join(out_dir, f"btn-{name}.svg"), "w").write(svg)


def pill_art(x, y, W, H):
    """fundo do contador: azul-noite em degradê, brilho ciano atrás do olho,
    grade de pontos discreta, linhas de circuito e brilho atrás do número."""
    cy = y + H / 2
    dots = "".join(
        f'<circle cx="{x + i:.1f}" cy="{y + j:.1f}" r="0.7"/>'
        for i in range(8, int(W), 9) for j in range(6, int(H), 9))
    return f'''<defs>
    <linearGradient id="pbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0d2238"/><stop offset=".55" stop-color="#081524"/><stop offset="1" stop-color="#040a13"/>
    </linearGradient>
    <radialGradient id="pglowL" cx=".5" cy=".5" r=".5">
      <stop offset="0" stop-color="#22d3ee" stop-opacity=".42"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="pglowR" cx=".5" cy=".5" r=".5">
      <stop offset="0" stop-color="#3b9eff" stop-opacity=".30"/><stop offset="1" stop-color="#3b9eff" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="pfade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity=".05"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity=".05"/>
    </linearGradient>
    <mask id="pmask"><rect x="{x}" y="{y}" width="{W}" height="{H}" fill="url(#pfade)"/></mask>
  </defs>
  <rect x="{x}" y="{y}" width="{W}" height="{H}" fill="url(#pbg)"/>
  <g fill="#5ee7f9" opacity=".16" mask="url(#pmask)">{dots}</g>
  <ellipse cx="{x + 34}" cy="{cy}" rx="70" ry="46" fill="url(#pglowL)"/>
  <ellipse cx="{x + W - 40}" cy="{cy}" rx="64" ry="40" fill="url(#pglowR)"/>
  <g fill="none" stroke="#5ee7f9" stroke-opacity=".22" stroke-width="1">
    <path d="M{x} {y + 11} H{x + 52} l7 -7 H{x + 110}"/>
    <path d="M{x + W} {y + H - 11} H{x + W - 56} l-7 7 H{x + W - 120}"/>
  </g>
  <g fill="#7ff0ff" opacity=".55"><circle cx="{x + 110}" cy="{y + 4}" r="1.4"/><circle cx="{x + W - 120}" cy="{y + H - 4}" r="1.4"/></g>
  <rect x="{x}" y="{y + H - 1.5}" width="{W}" height="1.5" fill="#22d3ee" opacity=".35"/>'''


def pill(value, out_dir, delay=1.45):
    cap, track = 13, 0.42
    tw = wordwidth("VISITAS", cap, track)
    vw = wordwidth(value, cap, track)
    ic, g1, g2, pad = 26, 12, 22, 22
    inner = ic + g1 + tw + g2 + vw
    PW, PH = int(round(inner + 2 * pad)), 52
    W, H = PW + 2 * M, PH + 2 * M
    x0 = M + pad
    ty = M + (PH - cap) / 2
    gl, _ = word("VISITAS", x0 + ic + g1, ty, cap, track)
    vl, _ = word(value, x0 + ic + g1 + tw + g2, ty, cap, track)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Visitas: {value}">
  {DEFS}
  {enter_open(delay)}
  {frame(M, M, PW, PH, 12, delay + 1.4, "c", art=pill_art(M, M, PW, PH))}
  {icon("eye", x0 + ic / 2, M + PH / 2, ic)}
  <g fill="none" stroke="{TXT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" filter="url(#shadow)">
    {"".join(gl)}
  </g>
  <g fill="none" stroke="#67e8f9" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" filter="url(#soft)">
    {"".join(vl)}
  </g>
  </g>
</svg>
'''
    open(os.path.join(out_dir, "btn-visitas.svg"), "w").write(svg)


LINKS = [("linkedin", "LINKEDIN", "linkedin"),
         ("gmail", "GMAIL", "gmail"),
         ("instagram", "INSTAGRAM", "instagram"),
         ("projetos", "PROJETOS", "code"),
         ("certificacoes", "CERTIFICAÇÕES", "medal")]


def fmt(n):
    """68 -> '68'; 12345 -> '12.3K'"""
    if n >= 10000:
        return f"{n / 1000:.1f}K".replace(".0K", "K")
    return str(n)


def button(name, label, icon_kind, delay, out_dir, value=None):
    """compatibilidade com update_visitas.py"""
    pill(value, out_dir)


def build_all(out_dir, visitas=None):
    for i, (n, l, k) in enumerate(LINKS):
        card(n, l, k, i * 0.28, out_dir)
    if visitas is not None:
        pill(fmt(visitas), out_dir)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets"
    v = int(sys.argv[2]) if len(sys.argv) > 2 else None
    build_all(out, v)
