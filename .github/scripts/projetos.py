"""Cartões de 'Projetos em destaque' com KPIs reais de cada projeto (assets/projetos/*.svg)."""
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from collections import OrderedDict

sys.path.insert(0, os.path.dirname(__file__))
from hud_font import hud  # noqa: E402

OWNER = "jairoanalytics-maker"
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "projetos")
SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
CICLO = 14.0
LOOP = f'dur="{CICLO}s" repeatCount="indefinite"'
SPL = 'calcMode="spline" keySplines="0 0 1 1;.22 .8 .3 1;0 0 1 1"'
LANG_COR = ["#5ee7f9", "#3b9eff", "#a78bfa", "#fbbf24"]


def get(url, js=True):
    h = {"User-Agent": "projetos-svg"}
    if os.environ.get("GITHUB_TOKEN") and "api.github.com" in url:
        h["Authorization"] = f"bearer {os.environ['GITHUB_TOKEN']}"
    data = urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30).read().decode()
    return json.loads(data) if js else data


def kt(t, d):
    return f"0;{t / CICLO:.4f};{min(.999, (t + d) / CICLO):.4f};1"


# ------------------------------------------------------------------ dados do projeto Porsche
def porsche():
    repo = "dashboard_porsche_sale"
    src = os.environ.get("PORSCHE_DADOS")
    txt = open(src).read() if src else get(f"https://raw.githubusercontent.com/{OWNER}/{repo}/main/js/dados.js", js=False)
    vendas = json.loads(re.search(r"window\.VENDAS\s*=\s*(\[.*\])\s*;?", txt, re.S).group(1))
    for v in vendas:
        v["cancelado"] = v["grupo_status"] == "Cancelado"
        v["receita"] = float(v["receita_valida_usd"] or 0)
    val = [v for v in vendas if not v["cancelado"]]
    receita = sum(v["receita"] for v in val)
    tri = OrderedDict()
    for v in sorted(vendas, key=lambda r: r["trimestre"]):
        tri.setdefault(v["trimestre"], []).append(v)
    s_rec, s_ped, s_tic, s_can = [], [], [], []
    for k, vs in tri.items():
        ok = [v for v in vs if not v["cancelado"]]
        r = sum(v["receita"] for v in ok)
        s_rec.append(r)
        s_ped.append(len(vs))
        s_tic.append(r / len(ok) if ok else 0)
        s_can.append((len(vs) - len(ok)) / len(vs))
    try:
        meta = get(f"https://api.github.com/repos/{OWNER}/{repo}")
        langs = get(f"https://api.github.com/repos/{OWNER}/{repo}/languages")
        atual = meta["pushed_at"][:10]
    except Exception as e:  # noqa: BLE001
        print(f"API indisponível: {e}", file=sys.stderr)
        langs, atual = {"JavaScript": 81401, "HTML": 74275, "CSS": 40447}, "2026-12-02"
    familias = {}
    for v in val:
        familias[v["familia"]] = familias.get(v["familia"], 0) + v["receita"]
    lider = max(familias, key=familias.get)
    return {
        "arquivo": "porsche",
        "nome": "DASHBOARD PORSCHE SALE",
        "rotulo": "PROJETO 01 · ANALYTICS COMERCIAL",
        "descricao": f"Painel de vendas interativo com D3.js, criado com agentes de IA. "
                     f"{len(vendas)} pedidos analisados · linha {lider} lidera a receita.",
        "kpis": [
            ("RECEITA REALIZADA", money(receita), s_rec),
            ("PEDIDOS", f"{len(vendas)}", s_ped),
            ("TICKET MÉDIO", money(receita / len(val)), s_tic),
            ("CANCELAMENTO", f"{(len(vendas) - len(val)) / len(vendas) * 100:.1f}%".replace(".", ","), s_can),
        ],
        "langs": langs,
        "techs": ["D3.js", "JavaScript", "HTML · CSS", "Agentes de IA", "GitHub Pages"],
        "atualizado": dt.date.fromisoformat(atual).strftime("%d/%m/%Y"),
    }


def money(v):
    if v >= 1e6:
        return f"US$ {v / 1e6:.1f} mi".replace(".", ",")
    return f"US$ {v / 1e3:.0f} mil"


# ------------------------------------------------------------------ desenho
def area(xs, ys):
    """curva suave (Catmull-Rom → Bézier)."""
    pts = list(zip(xs, ys))
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def kpi_card(i, x, y, w, h, rot, val, serie):
    t = 1.0 + i * .22
    o = [f'<clipPath id="k{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/></clipPath>',
         f'<g opacity="1"><animate attributeName="opacity" values="0;0;1;1" keyTimes="{kt(t, .6)}" {SPL} {LOOP}/>'
         f'<animateTransform attributeName="transform" type="translate" values="-18 0;-18 0;0 0;0 0" '
         f'keyTimes="{kt(t, .6)}" {SPL} {LOOP}/>',
         f'<g clip-path="url(#k{i})">',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#card)"/>',
         f'<path d="M{x + w - 46},{y} L{x + w},{y} L{x + w},{y + 46} Z" fill="url(#tri)"/>']
    # área
    top, base = y + h * .56, y + h
    serie = [sum(serie[max(0, k - 1):k + 2]) / len(serie[max(0, k - 1):k + 2]) for k in range(len(serie))]
    mx, mn = max(serie), min(serie)
    rng = (mx - mn) or 1
    xs = [x + k * w / (len(serie) - 1) for k in range(len(serie))]
    ys = [base - 14 - (v - mn) / rng * (base - top - 14) for v in serie]
    d = area(xs, ys)
    ta = t + .4
    o.append(f'<clipPath id="a{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}">'
             f'<animate attributeName="y" values="{base};{base};{y};{y}" keyTimes="{kt(ta, 1.2)}" {SPL} {LOOP}/>'
             f'</rect></clipPath>')
    o.append(f'<g clip-path="url(#a{i})"><path d="{d} L{x + w},{base} L{x},{base} Z" fill="url(#area)"/>'
             f'<path d="{d}" fill="none" stroke="#5ee7f9" stroke-width="1.8" stroke-opacity=".9"/></g>')
    o.append('</g>')
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="#5ee7f9" '
             f'stroke-opacity=".18"/>')
    cx = x + w / 2
    o.append(f'<text x="{cx}" y="{y + 40}" text-anchor="middle" fill="#8fb3cc" font-size="10.5" '
             f'letter-spacing="2.2">{rot}</text>')
    o.append(f'<text x="{cx}" y="{y + 82}" text-anchor="middle" fill="#f2fbff" font-size="27" '
             f'font-weight="700" letter-spacing=".5">{val}</text>')
    o.append('</g>')
    return o


def svg(p):
    W, H = 960, 482
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="{SANS}" role="img" aria-label="{p["nome"].title()}">',
         '<defs>',
         '<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05080e"/>'
         '<stop offset="1" stop-color="#020408"/></linearGradient>',
         '<linearGradient id="card" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#10223a" stop-opacity=".62"/>'
         '<stop offset="1" stop-color="#07101b" stop-opacity=".45"/></linearGradient>',
         '<linearGradient id="tri" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5ee7f9"/>'
         '<stop offset="1" stop-color="#1e6fd9"/></linearGradient>',
         '<linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity=".55"/>'
         '<stop offset="1" stop-color="#0b3d66" stop-opacity=".85"/></linearGradient>',
         '<radialGradient id="blobc"><stop offset="0" stop-color="#22d3ee" stop-opacity=".22"/>'
         '<stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>',
         '<radialGradient id="blobb"><stop offset="0" stop-color="#3b9eff" stop-opacity=".22"/>'
         '<stop offset="1" stop-color="#3b9eff" stop-opacity="0"/></radialGradient>',
         '<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1.1" '
         'fill="#5ee7f9" fill-opacity=".12"/></pattern>',
         '<filter id="glow" x="-20%" y="-80%" width="140%" height="260%"><feGaussianBlur stdDeviation="1.6" result="b"/>'
         '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
         f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="18"/></clipPath>',
         '</defs>',
         f'<g clip-path="url(#clip)"><rect width="{W}" height="{H}" fill="url(#bg)"/>',
         '<ellipse cx="160" cy="80" rx="360" ry="200" fill="url(#blobc)"/>',
         '<ellipse cx="840" cy="420" rx="380" ry="220" fill="url(#blobb)"/>',
         f'<rect width="{W}" height="{H}" fill="url(#dots)"/>',
         f'<rect x="12" y="12" width="{W - 24}" height="{H - 24}" rx="16" fill="none" stroke="#5ee7f9" stroke-opacity=".16"/>']

    # cabeçalho
    o.append(f'<text x="36" y="48" fill="#5ee7f9" font-size="10.5" letter-spacing="2.4">{p["rotulo"]}</text>')
    paths, _ = hud(p["nome"], 36, 62, 22, 0.42, nse=False)
    o.append('<g fill="none" stroke="#eef9ff" stroke-width="0.09" stroke-linecap="round" stroke-linejoin="round" '
             f'filter="url(#glow)">{"".join(paths)}</g>')
    o.append(f'<text x="36" y="118" fill="#9dbbd0" font-size="13">{p["descricao"]}</text>')
    # selo "ao vivo"
    o.append(f'<rect x="{W - 196}" y="34" width="160" height="30" rx="15" fill="#22d3ee" fill-opacity=".10" '
             f'stroke="#5ee7f9" stroke-opacity=".5"/>'
             f'<circle cx="{W - 178}" cy="49" r="4" fill="#34d399"><animate attributeName="opacity" values="1;.25;1" '
             f'dur="1.6s" repeatCount="indefinite"/></circle>'
             f'<text x="{W - 166}" y="53.5" fill="#d9f6ff" font-size="11" letter-spacing="1.6">AO VIVO · PAGES</text>')

    # cartões de KPI
    n = len(p["kpis"])
    gap, x0, y0, h = 16, 36, 146, 210
    w = (W - 2 * x0 - gap * (n - 1)) / n
    for i, (rot, val, serie) in enumerate(p["kpis"]):
        o += kpi_card(i, x0 + i * (w + gap), y0, w, h, rot, val, serie)

    # rodapé: linguagens + tecnologias
    yb = y0 + h + 34
    tot = sum(p["langs"].values()) or 1
    o.append(f'<text x="36" y="{yb}" fill="#5d7f98" font-size="10" letter-spacing="1.6">LINGUAGENS</text>')
    bx, bw = 36, 400
    for k, (lg, b) in enumerate(sorted(p["langs"].items(), key=lambda x: -x[1])[:4]):
        sw = b / tot * bw
        o.append(f'<rect x="{bx:.1f}" y="{yb + 12}" width="{max(sw - 3, 1):.1f}" height="8" rx="4" '
                 f'fill="{LANG_COR[k]}"/>')
        o.append(f'<circle cx="{36 + k * 130 + 5}" cy="{yb + 40}" r="4" fill="{LANG_COR[k]}"/>'
                 f'<text x="{36 + k * 130 + 15}" y="{yb + 44}" fill="#cfe6f5" font-size="11.5">{lg} '
                 f'<tspan fill="#6f93ad">{b / tot * 100:.0f}%</tspan></text>')
        bx += sw
    o.append(f'<text x="496" y="{yb}" fill="#5d7f98" font-size="10" letter-spacing="1.6">TECNOLOGIAS</text>')
    cx = 496
    for t in p["techs"]:
        cw = len(t) * 6.6 + 22
        if cx + cw > W - 36:
            break
        o.append(f'<rect x="{cx:.1f}" y="{yb + 10}" width="{cw:.1f}" height="24" rx="12" fill="#5ee7f9" '
                 f'fill-opacity=".08" stroke="#5ee7f9" stroke-opacity=".35"/>'
                 f'<text x="{cx + cw / 2:.1f}" y="{yb + 26}" text-anchor="middle" fill="#d9f6ff" font-size="11">{t}</text>')
        cx += cw + 8
    o.append(f'<text x="{W - 36}" y="{yb + 60}" text-anchor="end" fill="#5d7f98" font-size="10.5" '
             f'letter-spacing="1">ATUALIZADO EM {p["atualizado"]} · CLIQUE PARA ABRIR O PAINEL ↗</text>')
    o.append('</g></svg>')
    return "\n".join(o)


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in (porsche,):
        p = f()
        with open(os.path.join(OUT, f"{p['arquivo']}.svg"), "w") as fh:
            fh.write(svg(p))
        print("OK:", p["arquivo"])


if __name__ == "__main__":
    main()
