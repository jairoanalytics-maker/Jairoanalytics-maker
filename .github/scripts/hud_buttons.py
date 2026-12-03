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


w = 1.38  # largura padrão (em alturas de letra) — largo, mas legível
# y para baixo: 0 = topo, 1 = base
GLYPHS = {
    "A": (w, [rpath([(0, 1), (0, 0), (w, 0), (w, 1)]), rpath([(0, 0.56), (w, 0.56)])]),
    "D": (w, ["M0,0 L{a:.3f},0 Q{w:.3f},0 {w:.3f},0.5 Q{w:.3f},1 {a:.3f},1 L0,1 Z".format(a=w - 0.55, w=w)]),
    "E": (w, [rpath([(w, 0), (0, 0), (0, 1), (w, 1)]), rpath([(0, 0.5), (w * 0.8, 0.5)])]),
    "G": (w, [rpath([(w, 0), (0, 0), (0, 1), (w, 1), (w, 0.52), (w * 0.5, 0.52)])]),
    "I": (0.0, [rpath([(0, 0), (0, 1)])]),
    "J": (w, [rpath([(w, 0), (w, 1), (0, 1), (0, 0.6)])]),
    "K": (w * 0.95, [rpath([(0, 0), (0, 1)]), rpath([(w * 0.95, 0), (0.05, 0.5), (w * 0.95, 1)], r=0.1)]),
    "L": (w, [rpath([(0, 0), (0, 1), (w, 1)])]),
    "M": (w * 1.1, [rpath([(0, 1), (0, 0), (w * 0.55, 0.62), (w * 1.1, 0), (w * 1.1, 1)], r=0.12)]),
    "N": (w, [rpath([(0, 1), (0, 0), (w, 1), (w, 0)], r=0.12)]),
    "O": (w, [rpath([(0, 0), (w, 0), (w, 1), (0, 1)], closed=True)]),
    "P": (w, [rpath([(0, 1), (0, 0), (w, 0), (w, 0.56), (0, 0.56)])]),
    "R": (w, [rpath([(0, 1), (0, 0), (w, 0), (w, 0.52), (0, 0.52)]), rpath([(w * 0.55, 0.52), (w, 1)])]),
    "S": (w, [rpath([(w, 0), (0, 0), (0, 0.5), (w, 0.5), (w, 1), (0, 1)])]),
    "T": (w, [rpath([(0, 0), (w, 0)]), rpath([(w / 2, 0), (w / 2, 1)])]),
    "V": (w, [rpath([(0, 0), (w / 2, 1), (w, 0)], r=0.1)]),
    " ": (0.8, []),
    ".": (0.0, [rpath([(0, 0.97), (0, 1.0)])]),
    "0": (w, [rpath([(0, 0), (w, 0), (w, 1), (0, 1)], closed=True)]),
    "1": (0.45, [rpath([(0, 0.28), (0.45, 0), (0.45, 1)], r=0.08)]),
    "2": (w, [rpath([(0, 0), (w, 0), (w, 0.5), (0, 0.5), (0, 1), (w, 1)])]),
    "3": (w, [rpath([(0, 0), (w, 0), (w, 1), (0, 1)]), rpath([(w * 0.3, 0.5), (w, 0.5)])]),
    "4": (w, [rpath([(0, 0), (0, 0.56), (w, 0.56)]), rpath([(w, 0), (w, 1)])]),
    "5": (w, [rpath([(w, 0), (0, 0), (0, 0.48), (w, 0.48), (w, 1), (0, 1)], r=0.16)]),
    "6": (w, [rpath([(w, 0), (0, 0), (0, 1), (w, 1), (w, 0.5), (0, 0.5)])]),
    "7": (w, [rpath([(0, 0), (w, 0), (w, 1)])]),
    "8": (w, [rpath([(0, 0), (w, 0), (w, 1), (0, 1)], closed=True), rpath([(0, 0.5), (w, 0.5)])]),
    "9": (w, [rpath([(w, 0.52), (0, 0.52), (0, 0), (w, 0), (w, 1), (0, 1)])]),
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
CARD_W, CARD_H = 196, 112
TXT = "#eef9ff"


def frame(x, y, W, H, r, delay, clip_id, bg=None):
    img = ""
    if bg:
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
    cap, track = 11.5, 0.5
    tw = wordwidth(label, cap, track)
    glyphs, _ = word(label, (W - tw) / 2, M + 77, cap, track)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label.title()}">
  {DEFS}
  {frame(M, M, CARD_W, CARD_H, 14, delay, "c", bg_uri(name))}
  {icon(kind, W / 2, M + 38, 46)}
  <g fill="none" stroke="{TXT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" filter="url(#shadow)">
    {"".join(glyphs)}
  </g>
</svg>
'''
    open(os.path.join(out_dir, f"btn-{name}.svg"), "w").write(svg)


def pill(value, out_dir, delay=2.4):
    cap, track = 11.5, 0.5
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
  {frame(M, M, PW, PH, 12, delay, "c", bg_uri("visitas"))}
  {icon("eye", x0 + ic / 2, M + PH / 2, ic)}
  <g fill="none" stroke="{TXT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" filter="url(#shadow)">
    {"".join(gl)}
  </g>
  <g fill="none" stroke="#67e8f9" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" filter="url(#soft)">
    {"".join(vl)}
  </g>
</svg>
'''
    open(os.path.join(out_dir, "btn-visitas.svg"), "w").write(svg)


LINKS = [("linkedin", "LINKEDIN", "linkedin"),
         ("gmail", "GMAIL", "gmail"),
         ("instagram", "INSTAGRAM", "instagram"),
         ("projetos", "PROJETOS", "code")]


def fmt(n):
    """68 -> '68'; 12345 -> '12.3K'"""
    if n >= 10000:
        return f"{n / 1000:.1f}K".replace(".0K", "K")
    return str(n)


def button(name, label, icon_kind, delay, out_dir, value=None):
    """compatibilidade com update_visitas.py"""
    pill(value, out_dir, delay)


def build_all(out_dir, visitas=None):
    for i, (n, l, k) in enumerate(LINKS):
        card(n, l, k, i * 0.5, out_dir)
    if visitas is not None:
        pill(fmt(visitas), out_dir)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets"
    v = int(sys.argv[2]) if len(sys.argv) > 2 else None
    build_all(out, v)
