"""Botões HUD para os links do README.
Letras extra largas desenhadas como traços SVG (sem depender de fonte)."""
import math, os, sys


WL = 1.75   # largura padrão de letra (em alturas)
GP = 0.30   # folga dos cortes
R = 0.32    # raio dos cantos


def rpath(pts, r=R, closed=False):
    """polilinha com cantos arredondados (quadráticas)."""
    n = len(pts)
    if n < 3:
        return "M{:.3f},{:.3f} L{:.3f},{:.3f}".format(*pts[0], *pts[1])
    P = pts + ([pts[0], pts[1]] if closed else [])
    out = []
    def toward(a, b, d):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        k = min(d, L / 2) / L
        return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
    start = toward(P[0], P[1], r) if closed else P[0]
    out.append("M{:.3f},{:.3f}".format(*start))
    rng = range(1, len(P) - 1)
    for i in rng:
        a, v, b = P[i - 1], P[i], P[i + 1]
        p1 = toward(v, a, r)
        p2 = toward(v, b, r)
        out.append("L{:.3f},{:.3f} Q{:.3f},{:.3f} {:.3f},{:.3f}".format(*p1, *v, *p2))
    if not closed:
        out.append("L{:.3f},{:.3f}".format(*P[-1]))
    else:
        out.append("Z")
    return " ".join(out)


w = WL
# y para baixo: 0 = topo, 1 = base
GLYPHS = {
    "A": (w, [rpath([(0, 1), (0, 0), (w, 0), (w, 1)]), rpath([(GP, 0.56), (w - GP, 0.56)])]),
    "D": (w, [rpath([(0, 0), (0, 1)]), rpath([(GP, 0), (w, 0), (w, 1), (GP, 1)])]),
    "E": (w, [rpath([(w, 0), (0, 0), (0, 1), (w, 1)]), rpath([(GP, 0.5), (w * 0.78, 0.5)])]),
    "G": (w, [rpath([(w, 0), (0, 0), (0, 1), (w, 1), (w, 0.52), (w * 0.52, 0.52)])]),
    "I": (0.0, [rpath([(0, 0), (0, 1)])]),
    "J": (w, [rpath([(w, 0), (w, 1), (0, 1), (0, 0.55)])]),
    "K": (w * 0.9, [rpath([(0, 0), (0, 1)]),
                   rpath([(w * 0.9, 0), (GP + 0.25, 0.5), (w * 0.9, 1)], r=0.12)]),
    "L": (w, [rpath([(0, 0), (0, 1), (w, 1)])]),
    "M": (w, [rpath([(0, 1), (0, 0), (w, 0), (w, 1)]), rpath([(w / 2, GP + 0.05), (w / 2, 1)])]),
    "N": (w, [rpath([(0, 1), (0, 0), (w, 0), (w, 1)])]),
    "O": (w, [rpath([(0, 0), (w, 0), (w, 1), (0, 1)], closed=True)]),
    "P": (w, [rpath([(0, 1), (0, 0), (w, 0), (w, 0.56), (GP, 0.56)])]),
    "R": (w, [rpath([(0, 1), (0, 0), (w, 0), (w, 0.5), (GP, 0.5)]),
              rpath([(w * 0.62, 0.5 + 0.14), (w, 1)])]),
    "S": (w, [rpath([(w, 0), (0, 0), (0, 0.5), (w, 0.5), (w, 1), (0, 1)])]),
    "T": (w, [rpath([(0, 0), (w, 0)]), rpath([(w / 2, GP + 0.05), (w / 2, 1)])]),
    "V": (w, [rpath([(0, 0), (w / 2, 1), (w, 0)], r=0.1)]),
    " ": (0.9, []),
    # dígitos
    "0": (w, [rpath([(0, 0), (w, 0), (w, 1), (0, 1)], closed=True), rpath([(w * 0.62, 0.28), (w * 0.38, 0.72)])]),
    "1": (0.45, [rpath([(0, 0.28), (0.45, 0), (0.45, 1)], r=0.08)]),
    "2": (w, [rpath([(0, 0), (w, 0), (w, 0.5), (0, 0.5), (0, 1), (w, 1)])]),
    "3": (w, [rpath([(0, 0), (w, 0), (w, 1), (0, 1)]), rpath([(w * 0.3, 0.5), (w - GP, 0.5)])]),
    "4": (w, [rpath([(0, 0), (0, 0.56), (w - GP, 0.56)]), rpath([(w, 0), (w, 1)])]),
    "5": (w, [rpath([(w, 0), (0, 0), (0, 0.48), (w, 0.48), (w, 1), (0, 1)], r=0.18)]),
    "6": (w, [rpath([(w, 0), (0, 0), (0, 1), (w, 1), (w, 0.5), (GP, 0.5)])]),
    "7": (w, [rpath([(0, 0), (w, 0), (w, 1)])]),
    "8": (w, [rpath([(0, 0), (w, 0), (w, 1), (0, 1)], closed=True), rpath([(GP, 0.5), (w - GP, 0.5)])]),
    "9": (w, [rpath([(w - GP, 0.52), (0, 0.52), (0, 0), (w, 0), (w, 1), (0, 1)])]),
    ".": (0.0, [rpath([(0, 0.98), (0, 1.0)])]),
    "K": (w * 0.9, [rpath([(0, 0), (0, 1)]),
                   rpath([(w * 0.9, 0), (GP + 0.25, 0.5), (w * 0.9, 1)], r=0.12)]),
}


def word(s, x, y, cap, track):
    paths = []
    cx = x
    for i, ch in enumerate(s):
        gw, ps = GLYPHS[ch]
        for p in ps:
            paths.append((p, cx, y, cap))
        cx += gw * cap + (track * cap if i < len(s) - 1 else 0)
    return paths, cx - x


def wordwidth(s, cap, track):
    return word(s, 0, 0, cap, track)[1]


# ícones em traço (24x24)
ICONS = {
    "linkedin": '<rect x="3" y="3" width="18" height="18" rx="4"/>'
                '<path d="M8 10.5v6"/><circle cx="8" cy="7.4" r="0.9" fill="currentColor" stroke="none"/>'
                '<path d="M12 16.5v-6M12 13.2c0-1.6 1-2.7 2.4-2.7s2.1 1 2.1 2.6v3.4"/>',
    "mail": '<rect x="3" y="5.5" width="18" height="13" rx="2.5"/><path d="M4 7.5l8 6 8-6"/>',
    "instagram": '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/>'
                 '<circle cx="17" cy="7" r="1" fill="currentColor" stroke="none"/>',
    "code": '<path d="M8.5 7L3.5 12l5 5M15.5 7l5 5-5 5M13.5 4.5l-3 15"/>',
    "eye": '<path d="M2.5 12c2.2-4 5.4-6 9.5-6s7.3 2 9.5 6c-2.2 4-5.4 6-9.5 6s-7.3-2-9.5-6z"/><circle cx="12" cy="12" r="3"/>'
           '<circle cx="12" cy="12" r="0.9" fill="currentColor" stroke="none"/>',
}

ICON_COLOR = {
    "linkedin": "#3b9eff",
    "mail": "#ff5a4a",
    "instagram": "url(#ig)",
    "code": "#3fdc6a",
    "eye": "#fbbf24",
}
ICON_FILL = {"instagram": "#ff4f8b"}

CAP = 9
TRACK = 0.55
STROKE = 1.6
H = 42


def button(name, label, icon, delay, out_dir, value=None):
    tw = wordwidth(label, CAP, TRACK)
    padL, ic, gap, padR = 14, 18, 12, 16
    vw = wordwidth(value, CAP, TRACK) + 2 * gap if value else 0
    W = int(round(padL + ic + gap + tw + vw + padR))
    c = 9  # chanfro
    shape = f"M{c},0.75 H{W - 0.75} V{H - c} L{W - c},{H - 0.75} H0.75 V{c} Z"
    ty = (H - CAP) / 2
    tx = padL + ic + gap
    paths, _ = word(label, tx, ty, CAP, TRACK)
    gl = []
    for p, x, y, cap in paths:
        gl.append(f'<path transform="translate({x:.2f},{y:.2f}) scale({cap})" d="{p}" '
                  f'vector-effect="non-scaling-stroke"/>')
    glyphs = "\n      ".join(gl)
    vgl, vsep = "", ""
    if value:
        vx = tx + tw + 2 * gap
        sx = tx + tw + gap
        vsep = (f'<line x1="{sx:.1f}" y1="{H * 0.3:.1f}" x2="{sx:.1f}" y2="{H * 0.7:.1f}" '
                f'stroke="#22d3ee" stroke-opacity="0.35" stroke-width="1"/>')
        vp, _ = word(value, vx, ty, CAP, TRACK)
        vgl = "\n      ".join(
            f'<path transform="translate({x:.2f},{y:.2f}) scale({cap})" d="{p}" vector-effect="non-scaling-stroke"/>'
            for p, x, y, cap in vp)
    iy = (H - ic) / 2
    sweep_w = 60
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label.title()}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#0d1a2b"/>
      <stop offset="1" stop-color="#060b14"/>
    </linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#22d3ee" stop-opacity="0.95"/>
      <stop offset="0.5" stop-color="#38bdf8" stop-opacity="0.35"/>
      <stop offset="1" stop-color="#22d3ee" stop-opacity="0.8"/>
    </linearGradient>
    <linearGradient id="sw" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#7dd3fc" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#e0f7ff" stop-opacity="0.55"/>
      <stop offset="1" stop-color="#7dd3fc" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="ig" x1="0" y1="1" x2="1" y2="0">
      <stop offset="0" stop-color="#feda75"/>
      <stop offset="0.3" stop-color="#fa7e1e"/>
      <stop offset="0.6" stop-color="#d62976"/>
      <stop offset="1" stop-color="#962fbf"/>
    </linearGradient>
    <clipPath id="clip"><path d="{shape}"/></clipPath>
    <filter id="glow" x="-20%" y="-60%" width="140%" height="220%">
      <feGaussianBlur stdDeviation="1.6" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <path d="{shape}" fill="url(#bg)"/>
  <g clip-path="url(#clip)">
    <rect x="-{sweep_w}" y="0" width="{sweep_w}" height="{H}" fill="url(#sw)" opacity="0.5">
      <animate attributeName="x" values="-{sweep_w};{W + 10};{W + 10}" keyTimes="0;0.35;1" dur="5s" begin="{delay}s" repeatCount="indefinite"/>
    </rect>
  </g>
  <path d="{shape}" fill="none" stroke="url(#edge)" stroke-width="1.5"/>
  <path d="M0.75,{c + 7} V{c} L{c},0.75 H{c + 7}" fill="none" stroke="#67e8f9" stroke-width="2.2" stroke-linecap="round"/>
  <path d="M{W - 0.75},{H - c - 7} V{H - c} L{W - c},{H - 0.75} H{W - c - 7}" fill="none" stroke="#67e8f9" stroke-width="2.2" stroke-linecap="round"/>
  <g transform="translate({padL},{iy}) scale({ic / 24})" fill="none" stroke="{ICON_COLOR[icon]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" color="{ICON_FILL.get(icon, ICON_COLOR[icon])}" filter="url(#glow)">
    {ICONS[icon]}
  </g>
  <line x1="{padL + ic + gap / 2:.1f}" y1="{H * 0.3:.1f}" x2="{padL + ic + gap / 2:.1f}" y2="{H * 0.7:.1f}" stroke="#22d3ee" stroke-opacity="0.35" stroke-width="1"/>
  <g fill="none" stroke="#e6f8ff" stroke-width="{STROKE}" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)">
      {glyphs}
    <animate attributeName="stroke" values="#e6f8ff;#e6f8ff;#9feaff;#e6f8ff" keyTimes="0;0.3;0.38;1" dur="5s" begin="{delay}s" repeatCount="indefinite"/>
  </g>
  {vsep}
  <g fill="none" stroke="#5ee7ff" stroke-width="{STROKE}" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)">
      {vgl}
  </g>
</svg>
'''
    open(os.path.join(out_dir, f"btn-{name}.svg"), "w").write(svg)
    return W



LINKS = [("linkedin", "LINKEDIN", "linkedin"),
         ("gmail", "GMAIL", "mail"),
         ("instagram", "INSTAGRAM", "instagram"),
         ("projetos", "PROJETOS", "code")]


def build_all(out_dir, visitas=None):
    for i, (n, l, ic) in enumerate(LINKS):
        button(n, l, ic, i * 0.45, out_dir)
    if visitas is not None:
        button("visitas", "VISITAS", "eye", len(LINKS) * 0.45, out_dir, value=fmt(visitas))


def fmt(n):
    """68 -> '68'; 12345 -> '12.3K'"""
    if n >= 10000:
        return f"{n / 1000:.1f}K".replace(".0K", "K")
    return str(n)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets"
    v = int(sys.argv[2]) if len(sys.argv) > 2 else None
    build_all(out, v)
