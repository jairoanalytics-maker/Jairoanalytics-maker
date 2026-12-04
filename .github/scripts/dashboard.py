"""Painel de performance do perfil, com filtros (Todos / TI / Engenharia / Internacionais).

Lê certificados.yml do repositório Certificacoes, calcula os indicadores e gera
assets/painel/painel-<filtro>.svg + os botões de filtro, e reescreve o bloco
<!-- PAINEL:START --> ... <!-- PAINEL:END --> do README.

Uso:  python .github/scripts/dashboard.py
      CERTS_YML=/caminho/certificados.yml HOJE=2026-12-03 python ...
"""
import html, math, os, re, sys, urllib.request
from datetime import date

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "painel")
RAW = "https://raw.githubusercontent.com/jairoanalytics-maker/Certificacoes/main/certificados.yml"
REPO = "https://github.com/jairoanalytics-maker/Certificacoes"
SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace"
C = dict(cyan="#22d3ee", blue="#3b9eff", green="#3fdc6a", amber="#fbbf24", violet="#a78bfa",
         red="#ff6b6b", txt="#eef9ff", sub="#8fb0c6", mute="#5f7d93", line="#1c3149")
MESES = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"]
ECTS_H = 27          # 1 ECTS ≈ 27 h (só para pesos/Pareto; o KPI de horas não soma ECTS)
RITMO = 15           # ritmo-alvo: horas por mês

# formação acadêmica (progresso calculado pela data)
FORMACAO = [("MBAs (3)", date(2025, 2, 1), date(2026, 12, 31), "fev/2025 → dez/2026", "green"),
            ("Bacharelado em IA", date(2026, 8, 1), date(2028, 12, 31), "ago/2026 → dez/2028", "cyan")]
# roadmap: (título, etiqueta, cor, subtítulo, palavra que marca como concluído se aparecer num certificado)
ROADMAP = [("Lean Seis Sigma Black Belt", "EM BREVE", "amber", "próxima etapa do Lean", "black belt"),
           ("Conclusão dos MBAs (3)", None, "green", "previsão dez/2026", None),
           ("Bacharelado em IA", "EM CURSO", "cyan", "previsão dez/2028", None),
           ("Projetos de dados em Python", "PRÓXIMO", "violet", "portfólio no GitHub", None)]

FILTROS = [("todos", "TODOS", "Todas as áreas", None, "cyan"),
           ("ti", "TI", "Tecnologia da Informação", "ti", "blue"),
           ("engenharia", "ENGENHARIA", "Engenharia de Produção", "engenharia", "amber"),
           ("internacional", "INTERNACIONAIS", "Certificados Internacionais", "internacional", "violet")]
GRUPO_NOME = {"ti": "TI", "engenharia": "Engenharia", "internacional": "Internacionais"}

AREAS = [("Lean & Qualidade", "cyan", r"\b(lean|sigma|5s|oee|smed|não conformidades|nao conformidades|belt|qualidade|kaizen)\b"),
         ("Inteligência Artificial", "amber", r"(\bIA\b|\bAI\b|chatgpt|intelig[eê]ncia artificial|agentes|machine learning|\bLLM)"),
         ("BI & Dados", "blue", r"(power bi|\bdata\b|dados|visual|dashboard|analytics|sql)"),
         ("Gestão & Comunicação", "violet", r"(gest[aã]o|comunica|lideran|projetos|processos)"),
         ("Programação", "green", r"(git|python|java|program|c\b|javascript)")]

INST = [("data science academy", "DSA", "green"), ("itaú", "DIO", "violet"), ("dio", "DIO", "violet"), ("fm2s", "FM2S", "amber"), ("fgv", "FGV", "blue"),
        ("wolfram", "WOLFRAM", "red"), ("helsinki", "HELSINKI", "cyan")]
INST_NOME = {"DIO": "DIO", "FM2S": "FM2S", "FGV": "FGV", "WOLFRAM": "Wolfram U", "HELSINKI": "Univ. Helsinki", "DSA": "DSA"}


def esc(s):
    return html.escape(str(s), quote=False)


# ------------------------------------------------------------------ dados
def parse_date(v):
    m = re.match(r"(\d{4})-(\d{1,2})(?:-(\d{1,2}))?", str(v or ""))
    return date(int(m.group(1)), int(m.group(2)), int(m.group(3) or 1)) if m else None


def area_of(c):
    if c.get("area"):
        return c["area"]
    t = c.get("titulo", "")
    for name, _, rx in AREAS:
        if re.search(rx, t, re.I):
            return name
    return "Gestão & Comunicação" if categoria(c) == "engenharia" else "Programação"


def categoria(c):
    a = c.get("arquivo", "")
    return a.split("/")[1] if a.count("/") >= 2 else c.get("categoria", "outros")


def inst_of(c):
    i = (c.get("instituicao") or "").lower()
    for k, short, col in INST:
        if k in i:
            return short, col
    return (c.get("instituicao") or "OUTRA").upper()[:12], "mute"


def ects(c):
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*ECTS", str(c.get("carga", "")), re.I)
    return float(m.group(1).replace(",", ".")) if m else 0


def horas(c):
    return int(c.get("horas") or 0)


def peso(c):
    return horas(c) or ects(c) * ECTS_H


def carga_txt(c):
    if c.get("carga"):
        return str(c["carga"])
    return f"{horas(c)}h" if horas(c) else "—"


def fmt_num(x, casas=1):
    return f"{x:.{casas}f}".replace(".", ",")


def stats(certs, hoje):
    datas = [parse_date(c.get("data")) for c in certs if parse_date(c.get("data"))]
    ini = min(datas) if datas else hoje
    meses = []
    y, m = ini.year, ini.month
    while (y, m) <= (hoje.year, hoje.month):
        meses.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    h_mes = [sum(horas(c) for c in certs if (parse_date(c.get("data")) or date(1, 1, 1)).timetuple()[:2] == ym) for ym in meses]
    c_mes = [sum(1 for c in certs if (parse_date(c.get("data")) or date(1, 1, 1)).timetuple()[:2] == ym) for ym in meses]
    q0 = date(hoje.year, 3 * ((hoje.month - 1) // 3) + 1, 1)
    trim = [c for c in certs if (parse_date(c.get("data")) or date(1, 1, 1)) >= q0]
    insts = {}
    for c in sorted(certs, key=lambda c: parse_date(c.get("data")) or date(1, 1, 1)):
        insts.setdefault(inst_of(c)[0], parse_date(c.get("data")))
    inst_q = sum(1 for d in insts.values() if d and d >= q0)
    areas = {}
    for c in certs:
        areas[area_of(c)] = areas.get(area_of(c), 0) + horas(c)
    return dict(meses=meses, h_mes=h_mes, c_mes=c_mes, n=len(certs), h=sum(horas(c) for c in certs),
                ects=sum(ects(c) for c in certs), trim_n=len(trim), trim_h=sum(horas(c) for c in trim),
                q=(hoje.month - 1) // 3 + 1, insts=insts, inst_q=inst_q, ini=ini,
                dias=(hoje - ini).days, ativos=sum(1 for v in c_mes if v), areas=areas,
                verif=sum(1 for c in certs if c.get("link_validacao")))


def cum(v):
    s, o = 0, []
    for x in v:
        s += x
        o.append(s)
    return o


# ------------------------------------------------------------------ desenho
def monotone(pts):
    n = len(pts)
    if n == 1:
        return f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2 for i in range(1, n - 1)] + [d[-1]]
    for i in range(n - 1):
        if d[i] == 0:
            m[i] = m[i + 1] = 0
        else:
            a, b = m[i] / d[i], m[i + 1] / d[i]
            h = a * a + b * b
            if h > 9:
                k = 3 / h ** .5
                m[i], m[i + 1] = k * a * d[i], k * b * d[i]
    out = f"M{xs[0]:.1f},{ys[0]:.1f}"
    for i in range(n - 1):
        dx = (xs[i + 1] - xs[i]) / 3
        out += (f" C{xs[i] + dx:.1f},{ys[i] + m[i] * dx:.1f} {xs[i + 1] - dx:.1f},{ys[i + 1] - m[i + 1] * dx:.1f}"
                f" {xs[i + 1]:.1f},{ys[i + 1]:.1f}")
    return out


def T(x, y, t, size=12, col=None, w=400, anchor="start", ls=0, fam=None):
    f = f' font-family="{fam}"' if fam else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" fill="{col or C["txt"]}" font-size="{size}" '
            f'font-weight="{w}" letter-spacing="{ls}"{f}>{t}</text>')


def chip(x, y, text, col, anchor="end"):
    w = len(re.sub(r"<[^>]+>", "", text)) * 6.9 + 22
    x0 = x - w if anchor == "end" else x
    return (f'<rect x="{x0:.0f}" y="{y:.0f}" width="{w:.0f}" height="24" rx="12" fill="{col}" fill-opacity=".13" '
            f'stroke="{col}" stroke-opacity=".35"/>'
            + T(x0 + w / 2, y + 16.2, text, 11.5, col, 800, "middle", .6))


CICLO = 14.0   # segundos: a animação de entrada se repete a cada ciclo
SPL = 'calcMode="spline" keySplines="0 0 1 1;0.22 0.8 0.3 1;0 0 1 1"'
LOOP = f'dur="{CICLO}s" repeatCount="indefinite"'


def _kt(t, dur):
    """tempos-chave dentro do ciclo: espera t, anima por dur, segura até o fim."""
    return f"0;{t / CICLO:.4f};{min(.999, (t + dur) / CICLO):.4f};1"


def fade(t, dy=14, dur=.8):
    """abre <g> que surge subindo; feche com </g>."""
    kt = _kt(t, dur)
    return (f'<g><animate attributeName="opacity" values="0;0;1;1" keyTimes="{kt}" {LOOP} {SPL}/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 {dy};0 {dy};0 0;0 0" keyTimes="{kt}" '
            f'{LOOP} {SPL}/>')


def draw(t, dur=1.4):
    """sufixo para <path ...: desenha o traço. Use no lugar de '/>'."""
    kt = _kt(t, dur)
    return (f' pathLength="1" stroke-dasharray="1 1"><animate attributeName="stroke-dashoffset" values="1;1;0;0" '
            f'keyTimes="{kt}" {LOOP} {SPL}/></path>')


def grow(attr, final, t, dur=.9):
    return f'<animate attributeName="{attr}" values="0;0;{final};{final}" keyTimes="{_kt(t, dur)}" {LOOP} {SPL}/>'


def bar(x, y, w, h, rx, fill, t, extra=""):
    return (f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h}" rx="{rx}" fill="{fill}"{extra}>'
            + grow("width", f"{w:.0f}", t) + '</rect>')


def popin(t, dur=.5):
    return f'<animate attributeName="opacity" values="0;0;1;1" keyTimes="{_kt(t, dur)}" {LOOP}/>'


def spark(x, y, w, h, vals, col, t=0.0):
    if len(vals) < 2:
        vals = [0] + list(vals)
    m = max(vals) or 1
    pts = [(x + w * i / (len(vals) - 1), y + h - h * v / m) for i, v in enumerate(vals)]
    d = monotone(pts)
    return (f'<path d="{d} L{x + w},{y + h} L{x},{y + h} Z" fill="{col}" fill-opacity=".14"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2.4" stroke-linecap="round"' + draw(t, 1.2) +
            f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="4" fill="{col}" stroke="#0b1626" stroke-width="2">'
            + popin(t + 1.1) + '</circle>')


def defs():
    g = "".join(f'<linearGradient id="g{c[1:]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c}" stop-opacity=".18"/>'
                f'<stop offset=".6" stop-color="{c}" stop-opacity="0"/></linearGradient>' for c in C.values())
    return f'''<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#05080e"/><stop offset="1" stop-color="#020408"/></linearGradient>
<radialGradient id="blobc"><stop offset="0" stop-color="#22d3ee" stop-opacity=".30"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>
<radialGradient id="blobb"><stop offset="0" stop-color="#3b9eff" stop-opacity=".26"/><stop offset="1" stop-color="#3b9eff" stop-opacity="0"/></radialGradient>
<radialGradient id="blobv"><stop offset="0" stop-color="#a78bfa" stop-opacity=".20"/><stop offset="1" stop-color="#a78bfa" stop-opacity="0"/></radialGradient>
<radialGradient id="bloba"><stop offset="0" stop-color="#fbbf24" stop-opacity=".12"/><stop offset="1" stop-color="#fbbf24" stop-opacity="0"/></radialGradient>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1.1" fill="#5ee7f9" fill-opacity=".16"/></pattern>
<radialGradient id="aura" cx=".1" cy="0" r=".8"><stop offset="0" stop-color="#22d3ee" stop-opacity=".09"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>
<linearGradient id="card" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#16304f" stop-opacity=".50"/><stop offset="1" stop-color="#0a1626" stop-opacity=".38"/></linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".07"/><stop offset=".35" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity=".34"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></linearGradient>
<linearGradient id="pc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#3b9eff"/></linearGradient>
<linearGradient id="arc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3b9eff"/><stop offset="1" stop-color="#22d3ee"/></linearGradient>
<linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#a5f3fc" stop-opacity="0"/><stop offset=".5" stop-color="#e0fbff" stop-opacity=".07"/><stop offset="1" stop-color="#a5f3fc" stop-opacity="0"/></linearGradient>
<filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="3.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="shadow" x="-10%" y="-10%" width="120%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#000" flood-opacity=".5"/></filter>
{g}</defs>'''


def panel(x, y, w, h, tag, title, right=None):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="url(#card)"/>'
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="url(#sheen)"/>'
         f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="16" fill="none" stroke="#5ee7f9" stroke-opacity=".14"/>')
    L = 16
    for cx, cy, dx, dy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        s += (f'<path d="M{cx + dx * 6},{cy + dy * (6 + L)} V{cy + dy * 6} H{cx + dx * (6 + L)}" fill="none" '
              f'stroke="#22d3ee" stroke-width="2" stroke-linecap="round" opacity=".8"/>')
    s += (T(x + 26, y + 38, f'<tspan fill="{C["mute"]}">({tag})</tspan> {esc(title)}', 13.5, C["cyan"], 800, ls=1.8)
          + f'<line x1="{x + 26}" y1="{y + 54}" x2="{x + w - 26}" y2="{y + 54}" stroke="{C["line"]}"/>')
    if right:
        s += T(x + w - 26, y + 38, right, 11.5, C["sub"], 700, "end", 1)
    return s


ICON = {"medal": '<circle cx="12" cy="14" r="6.5"/><path d="M8.5 3h3l1.5 5M15.5 3h-3"/>'}


def nice_max(v):
    for step in (10, 20, 25, 40, 50, 60, 80, 100, 125, 150, 200, 250, 300, 400, 500):
        if v <= step * 4:
            return step * 4, step
    return v * 1.2, v * .3


def short(nm, n=16):
    return nm if len(nm) <= n else " ".join(nm.split()[-2:])


def render(certs_all, certs, filtro, hoje):
    key, label, desc, _, fcol = filtro
    s = stats(certs, hoje)
    W, H = 1200, 1480
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{SANS}" '
         f'role="img" aria-label="Painel de performance — {esc(desc)}">', defs(),
         f'<rect width="{W}" height="{H}" rx="20" fill="url(#bg)"/>'
         f'<clipPath id="bgc"><rect width="{W}" height="{H}" rx="20"/></clipPath><g clip-path="url(#bgc)">'
         f'<rect width="{W}" height="{H}" fill="url(#dots)"/>'
         f'<ellipse cx="260" cy="420" rx="420" ry="300" fill="url(#blobc)"/>'
         f'<ellipse cx="960" cy="380" rx="460" ry="280" fill="url(#blobb)"/>'
         f'<ellipse cx="300" cy="900" rx="380" ry="260" fill="url(#blobv)"/>'
         f'<ellipse cx="920" cy="1000" rx="420" ry="280" fill="url(#bloba)"/>'
         f'<ellipse cx="600" cy="1280" rx="520" ry="220" fill="url(#blobc)"/></g>'
         f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="#5ee7f9" stroke-opacity=".16"/>']

    # cabeçalho
    o.append('<path d="M40 24 l14 8 v16 l-14 8 l-14 -8 v-16z" fill="#22d3ee" fill-opacity=".12" stroke="#22d3ee" stroke-width="1.6"/>'
             '<path d="M34 45 V40 M40 45 V35 M46 45 V38" stroke="#22d3ee" stroke-width="2.6" stroke-linecap="round"/>')
    o.append(T(68, 38, "JAIRO ANALYTICS", 17, w=800, ls=1.2) + T(68, 56, "LEARNING PERFORMANCE CONSOLE", 10.5, C["cyan"], 800, ls=2.2))
    o.append(T(352, 47, f"— {esc(desc)}", 13, C["sub"]))
    per = f"{MESES[s['meses'][0][1] - 1]}/{s['meses'][0][0] % 100:02d}–{MESES[hoje.month - 1]}/{hoje.year % 100:02d}"
    o.append(chip(W - 236, 28, f"FILTRO: {label}", C[fcol]))
    o.append(chip(W - 26, 28, f"PERÍODO: {per}", C["cyan"]))
    o.append(f'<line x1="0" y1="76" x2="{W}" y2="76" stroke="{C["line"]}"/>')

    # KPIs
    cats = {}
    for c in certs:
        cats[categoria(c)] = cats.get(categoria(c), 0) + 1
    split = " · ".join(f"{v} {GRUPO_NOME.get(k, k)}" for k, v in sorted(cats.items(), key=lambda kv: -kv[1]))
    media = s["h"] / max(1, len(s["meses"]))
    pct_v = round(100 * s["verif"] / max(1, s["n"]))
    vser = cum([sum(1 for c in certs if c.get("link_validacao") and (parse_date(c.get("data")) or date(1, 1, 1)).timetuple()[:2] == ym) for ym in s["meses"]])
    kp = [("CERTIFICAÇÕES", str(s["n"]), "", f"▲ +{s['trim_n']} no T{s['q']}" if s["trim_n"] else f"T{s['q']}: 0", split, C["cyan"], cum(s["c_mes"])),
          ("HORAS DE ESTUDO", str(s["h"]), "h", f"▲ +{s['trim_h']}h no T{s['q']}" if s["trim_h"] else f"T{s['q']}: 0h",
           (f"+ {s['ects']:g} ECTS · " if s["ects"] else "") + f"média {fmt_num(media)}h/mês", C["blue"], cum(s["h_mes"])),
          ("VERIFICÁVEIS", str(s["verif"]), f"/{s['n']}", f"{pct_v}%", "Link oficial de validação", C["green"], vser),
          ("DIAS DE ESTUDO", str(s["dias"]), "", f"DESDE {MESES[s['ini'].month - 1]}",
           f"Constância: {s['ativos']} de {len(s['meses'])} meses ativos", C["amber"], list(range(len(s["meses"]))))]
    ky, kh, kw, kg = 94, 118, 276, 13
    for i, (lab, v, u, ch, foot, col, ser) in enumerate(kp):
        x = 26 + i * (kw + kg)
        o.append(fade(.15 + i * .15))
        o.append(f'<rect x="{x}" y="{ky}" width="{kw}" height="{kh}" rx="12" fill="url(#card)"/>'
                 f'<rect x="{x}" y="{ky}" width="{kw}" height="{kh}" rx="12" fill="url(#g{col[1:]})"/>'
                 f'<rect x="{x}" y="{ky + 10}" width="3.5" height="{kh - 20}" rx="1.75" fill="{col}" filter="url(#glow)"/>'
                 f'<rect x="{x + .5}" y="{ky + .5}" width="{kw - 1}" height="{kh - 1}" rx="12" fill="none" stroke="{col}" stroke-opacity=".22"/>')
        o.append(T(x + 22, ky + 30, lab, 11, C["sub"], 800, ls=1.8) + T(x + kw - 18, ky + 31, ch, 11.5, col, 800, "end", .6))
        o.append(f'<text x="{x + 22}" y="{ky + 76}" fill="{C["txt"]}" font-size="40" font-weight="800" letter-spacing="-1">{v}'
                 f'<tspan fill="{col}" font-size="19" dx="3">{u}</tspan></text>')
        o.append(T(x + 22, ky + 101, esc(foot), 11.5, C["mute"]) + spark(x + kw - 108, ky + 46, 88, 30, ser, col, .5 + i * .15) + "</g>")

    # (a) rosca
    x, y, w, h = 26, 232, 384, 410
    o.append(("</g>" if 'a' != "a" else "") + fade(0.7))
    o.append(panel(x, y, w, h, "a", "HORAS POR ÁREA"))
    areas = [(n, s["areas"].get(n, 0), C[col]) for n, col, _ in AREAS if s["areas"].get(n, 0) > 0]
    areas.sort(key=lambda t: -t[1])
    tot = sum(v for _, v, _ in areas) or 1
    cx, cy, R = x + 108, y + 196, 72
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#08111e" stroke-width="22"/>')
    a = -90
    tseg = 1.2
    for n, v, col in areas:
        span = 360 * v / tot
        if span >= 359.9:
            o.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{col}" stroke-width="18"/>')
        elif span > 3:
            a0, a1 = a + 3, a + span - 3
            p0 = (cx + R * math.cos(math.radians(a0)), cy + R * math.sin(math.radians(a0)))
            p1 = (cx + R * math.cos(math.radians(a1)), cy + R * math.sin(math.radians(a1)))
            o.append(f'<path d="M{p0[0]:.1f},{p0[1]:.1f} A{R},{R} 0 {1 if a1 - a0 > 180 else 0} 1 {p1[0]:.1f},{p1[1]:.1f}" '
                     f'fill="none" stroke="{col}" stroke-width="18" stroke-linecap="{"round" if span > 20 else "butt"}"' + draw(tseg, max(.35, .9 * span / 360)))
            tseg += max(.35, .9 * span / 360) * .85
        a += span
    o.append(T(cx, cy + 4, f"{s['h']}h", 30, w=800, anchor="middle") + T(cx, cy + 24, "TOTAL", 10, C["sub"], 800, "middle", 1.6))
    lx, maxv = x + 212, max(v for _, v, _ in areas) if areas else 1
    curto = {"Inteligência Artificial": "IA"}
    for i, (n, v, col) in enumerate(areas[:5]):
        yy = y + 100 + i * 52
        bw = w - 26 - (lx - x) - 16
        o.append(f'<rect x="{lx}" y="{yy - 9}" width="10" height="10" rx="3" fill="{col}"/>'
                 + T(lx + 16, yy, esc(curto.get(n, n.split(" & ")[0])), 12, w=700)
                 + T(x + w - 26, yy, f"{100 * v / tot:.0f}%", 12, col, 800, "end")
                 + f'<rect x="{lx + 16}" y="{yy + 9}" width="{bw}" height="5" rx="2.5" fill="#08111e"/>'
                 + bar(lx + 16, yy + 9, max(3, bw * v / maxv), 5, 2.5, col, 1.4 + i * .12))
    if len(areas) >= 3:
        top2 = 100 * (areas[0][1] + areas[1][1]) / tot
        msg = f'<tspan fill="#22d3ee" font-weight="800">{esc(curto.get(areas[0][0], areas[0][0].split(" & ")[0]))} + {esc(curto.get(areas[1][0], areas[1][0].split(" & ")[0]))} = {top2:.0f}%</tspan> das horas'
    else:
        msg = (f'<tspan fill="#22d3ee" font-weight="800">{esc(curto.get(areas[0][0], areas[0][0].split(" & ")[0]))} = {100 * areas[0][1] / tot:.0f}%</tspan> das horas' if areas else "—")
    o.append(f'<rect x="{x + 26}" y="{y + h - 60}" width="{w - 52}" height="36" rx="10" fill="#22d3ee" fill-opacity=".06" stroke="#22d3ee" stroke-opacity=".18"/>'
             f'<circle cx="{x + 46}" cy="{y + h - 42}" r="4" fill="#22d3ee" filter="url(#glow)"/>' + T(x + 60, y + h - 37.5, msg, 12, C["sub"]))

    # (b) evolução vs ritmo
    x, y, w, h = 424, 232, 750, 410
    o.append(("</g>" if 'b' != "a" else "") + fade(0.85))
    o.append(panel(x, y, w, h, "b", "EVOLUÇÃO ACUMULADA VS RITMO-ALVO" if key == "todos" else "EVOLUÇÃO ACUMULADA DE HORAS"))
    meta = key == "todos"
    if meta: o.append(f'<line x1="{x + w - 330}" y1="{y + 34}" x2="{x + w - 306}" y2="{y + 34}" stroke="#22d3ee" stroke-width="3" stroke-linecap="round"/>'
             + T(x + w - 298, y + 38.5, "Horas acumuladas", 11.5, w=700)
             + f'<line x1="{x + w - 168}" y1="{y + 34}" x2="{x + w - 144}" y2="{y + 34}" stroke="{C["sub"]}" stroke-width="2" stroke-dasharray="4 4"/>'
             + T(x + w - 136, y + 38.5, f"Ritmo {RITMO}h/mês", 11.5, C["sub"], 700))
    if not meta:
        o.append(f'<line x1="{x + w - 168}" y1="{y + 34}" x2="{x + w - 144}" y2="{y + 34}" stroke="#22d3ee" stroke-width="3" stroke-linecap="round"/>'
                 + T(x + w - 136, y + 38.5, "Horas acumuladas", 11.5, w=700))
    cu = cum(s["h_mes"])
    n = len(cu)
    alvo_v = [RITMO * (i + 1) for i in range(n)] if meta else [0]
    top, stp = nice_max(max(cu + alvo_v + [1]) * 1.08)
    gx0, gx1, gy0, gy1 = x + 62, x + w - 34, y + 330, y + 84
    for k in range(5):
        yy = gy0 - (gy0 - gy1) * k / 4
        o.append(f'<line x1="{gx0}" y1="{yy:.0f}" x2="{gx1}" y2="{yy:.0f}" stroke="{C["line"]}" stroke-dasharray="{"0" if k == 0 else "2 6"}"/>'
                 + T(gx0 - 12, yy + 4, f"{int(top * k / 4)}h", 11, C["mute"], anchor="end"))
    step = (gx1 - gx0) / max(1, n - 1)
    for i, (yy_, mm) in enumerate(s["meses"]):
        xx = gx0 + step * i
        o.append(f'<line x1="{xx:.0f}" y1="{gy1}" x2="{xx:.0f}" y2="{gy0}" stroke="{C["line"]}" stroke-opacity=".45"/>'
                 + T(xx, gy0 + 22, MESES[mm - 1], 11, C["sub"], 700, "middle"))
    Y = lambda v: gy0 - (gy0 - gy1) * v / top
    alvo = [(gx0 + step * i, Y(v)) for i, v in enumerate(alvo_v)]
    if meta: o.append('<polyline points="' + " ".join(f"{a_:.1f},{b_:.1f}" for a_, b_ in alvo) + f'" fill="none" stroke="{C["sub"]}" stroke-width="1.8" stroke-dasharray="5 5" opacity=".8"/>')
    pts = [(gx0 + step * i, Y(v)) for i, v in enumerate(cu)]
    d = monotone(pts)
    o.append(f'<path d="{d} L{pts[-1][0]:.1f},{gy0} L{pts[0][0]:.1f},{gy0} Z" fill="url(#area)">' + popin(1.9, 1.0) + '</path>'
             f'<path d="{d}" fill="none" stroke="#22d3ee" stroke-width="3.2" stroke-linecap="round" filter="url(#glow)"' + draw(1.2, 1.8))
    for i, (px, py) in enumerate(pts):
        last = i == n - 1
        o.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{6 if last else 4}" fill="{"#22d3ee" if last else "#0a1424"}" stroke="#22d3ee" stroke-width="2.2">'
                 + popin(1.2 + 1.8 * i / max(1, n - 1)) + '</circle>')
        if last:  # pulso contínuo no ponto atual
            o.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="none" stroke="#22d3ee" stroke-width="2">'
                     '<animate attributeName="r" values="6;18" dur="2s" begin="3s" repeatCount="indefinite"/>'
                     '<animate attributeName="opacity" values="0;0.9;0" keyTimes="0;0.05;1" dur="2s" begin="3s" repeatCount="indefinite"/></circle>')
    ex, ey = pts[-1]
    o.append('<g opacity="1">' + popin(3.0, .6))
    o.append(f'<line x1="{ex:.0f}" y1="{ey:.0f}" x2="{ex - 40:.0f}" y2="{ey + 24:.0f}" stroke="#22d3ee" stroke-dasharray="2 3"/>'
             f'<g filter="url(#shadow)"><rect x="{ex - 158:.0f}" y="{ey + 22:.0f}" width="118" height="30" rx="8" fill="#0c1d31" stroke="#22d3ee"/></g>'
             + T(ex - 99, ey + 42, f"{hoje.year}: {s['h']}h ▲", 12.5, "#22d3ee", 800, "middle") + "</g>")
    pk = max(range(n), key=lambda i: s["h_mes"][i])
    if s["h_mes"][pk] and pk != n - 1:
        sx, sy = pts[pk]
        nomes = [c for c in certs if (parse_date(c.get("data")) or date(1, 1, 1)).timetuple()[:2] == s["meses"][pk]]
        big = max(nomes, key=peso)
        nm = big.get("curto") or big.get("titulo", "")
        if len(nm) > 16:
            nm = " ".join(nm.split()[-2:])
        sub = nm + (f" + {len(nomes) - 1} cursos" if len(nomes) > 1 else "")
        o.append('<g>' + popin(2.6, .6))
        o.append(f'<g filter="url(#shadow)"><rect x="{sx - 186:.0f}" y="{sy - 18:.0f}" width="168" height="40" rx="10" fill="#0c1d31" stroke="#5ee7f9" stroke-opacity=".4"/></g>'
                 + T(sx - 102, sy - 1, f"{MESES[s['meses'][pk][1] - 1].capitalize()} · +{s['h_mes'][pk]}h", 12, w=800, anchor="middle")
                 + T(sx - 102, sy + 14, esc(sub), 10.5, C["sub"], anchor="middle") + "</g>")
    fy = y + h - 22
    diff = s["h"] - alvo_v[-1]
    o.append(f'<rect x="{x + 20}" y="{fy - 20}" width="{w - 40}" height="30" rx="8" fill="#03060c" fill-opacity=".55"/>')
    met = [("PICO MENSAL", f"{s['h_mes'][pk]}h ({MESES[s['meses'][pk][1] - 1]})", C["txt"]), ("MÉDIA", f"{fmt_num(media)}h/mês", C["txt"]),
           (("VS RITMO-ALVO", f"{'+' if diff >= 0 else ''}{diff}h {'ACIMA' if diff >= 0 else 'ABAIXO'}", C["green"] if diff >= 0 else C["red"])
            if meta else ("MESES ATIVOS", f"{s['ativos']} de {n}", C["green"])),
           ("CERTS/MÊS", fmt_num(s["n"] / max(1, n)), C["cyan"])]
    for i, (k_, v_, c_) in enumerate(met):
        o.append(T(x + 38 + [0, 190, 360, 580][i], fy, f'{k_}: <tspan fill="{c_}" font-weight="800">{v_}</tspan>', 11, C["mute"], 700, ls=.6))

    # (c) mix por instituição
    x, y, w, h = 26, 660, 560, 410
    o.append(("</g>" if 'c' != "a" else "") + fade(1.0))
    o.append(panel(x, y, w, h, "c", "MIX POR INSTITUIÇÃO"))
    cnt = {}
    for c in certs:
        k_, col = inst_of(c)
        cnt.setdefault(k_, [0, col])[0] += 1
    inst = sorted(cnt.items(), key=lambda kv: -kv[1][0])
    bx, bw, by = x + 26, w - 52, y + 96
    cx_ = bx
    small = []
    for k_, (v, col) in inst:
        sw = bw * v / max(1, s["n"]) - 4
        o.append(bar(cx_, by, max(sw, 6), 44, 10, C.get(col, C["mute"]), 1.3, ' fill-opacity=".85"')
                 + (T(cx_ + sw / 2, by + 27, str(v), 14, "#071220", 800, "middle") if sw > 18 else ""))
        if sw > 60:
            o.append(T(cx_ + 2, by - 10, k_, 10.5, C["sub"], 800, ls=1.2))
        else:
            small.append(f"{INST_NOME.get(k_, k_.title())} {v}")
        cx_ += sw + 4
    o.append(T(x + 26, by + 64, esc("Certificados por instituição" + (" · " + " · ".join(small) if small else "") + f" · {s['n']} no total"), 11.5, C["mute"]))
    maior = max(certs, key=lambda c: (horas(c), peso(c))) if certs else {}
    if key == "todos":
        mini = [("TI · ENG · INTER", " · ".join(str(cats.get(k, 0)) for k in ("ti", "engenharia", "internacional")), "por grupo", C["cyan"]),
                ("INSTITUIÇÕES", str(len(cnt)), "diferentes", C["violet"])]
    else:
        mini = [("CERTIFICADOS", str(s["n"]), "nesta área", C[fcol]), ("INSTITUIÇÕES", str(len(cnt)), "diferentes", C["violet"])]
    com_h = [c for c in certs if horas(c)]
    mini += [("MÉDIA POR CURSO", f"{fmt_num(sum(horas(c) for c in com_h) / max(1, len(com_h)))}h", "carga horária", C["blue"]),
             ("MAIOR CURSO", carga_txt(maior).replace(" ", "") if maior else "—", short(maior.get("curto") or maior.get("titulo", ""), 18) if maior else "", C["green"])]
    mw, mh = (w - 52 - 14) / 2, 92
    for i, (k_, v_, s_, col) in enumerate(mini):
        mx = x + 26 + (i % 2) * (mw + 14)
        my = y + 196 + (i // 2) * (mh + 14)
        o.append(f'<rect x="{mx:.0f}" y="{my}" width="{mw:.0f}" height="{mh}" rx="12" fill="#03060c" fill-opacity=".45" stroke="#5ee7f9" stroke-opacity=".12"/>'
                 + T(mx + 18, my + 26, k_, 10.5, C["sub"], 800, ls=1.6) + T(mx + 18, my + 66, esc(v_), 30, w=800)
                 + T(mx + mw - 18, my + 66, esc(s_.upper()), 10.5, col, 800, "end", .8))

    # (d) credibilidade & roadmap
    x, y, w, h = 600, 660, 574, 410
    o.append(("</g>" if 'd' != "a" else "") + fade(1.15))
    o.append(panel(x, y, w, h, "d", "CREDIBILIDADE & ROADMAP"))
    gcx, gcy, gr = x + 140, y + 200, 92
    L = math.pi * gr
    o.append(f'<path d="M{gcx - gr},{gcy} A{gr},{gr} 0 0 1 {gcx + gr},{gcy}" fill="none" stroke="#08111e" stroke-width="18" stroke-linecap="round"/>'
             f'<path d="M{gcx - gr},{gcy} A{gr},{gr} 0 0 1 {gcx + gr},{gcy}" fill="none" stroke="url(#arc)" stroke-width="18" stroke-linecap="round" '
             f'stroke-dasharray="{max(.1, L * pct_v / 100):.1f} {L:.1f}" filter="url(#glow)">'
             f'<animate attributeName="stroke-dasharray" values="0 {L:.1f};0 {L:.1f};{max(.1, L * pct_v / 100):.1f} {L:.1f};{max(.1, L * pct_v / 100):.1f} {L:.1f}" '
             f'keyTimes="{_kt(1.5, 1.5)}" {LOOP} {SPL}/></path>')
    o.append(T(gcx, gcy - 14, str(pct_v), 46, w=800, anchor="middle") + T(gcx, gcy + 12, "ÍNDICE DE VERIFICAÇÃO", 10, C["sub"], 800, "middle", 1.4)
             + T(gcx, gcy + 32, f"{s['verif']} de {s['n']} com validação oficial", 11.5, C["mute"], anchor="middle"))
    barras = []
    for cat, nome, col in (("engenharia", "Engenharia", C["green"]), ("ti", "TI", C["cyan"]), ("internacional", "Internacionais", C["violet"])):
        cc = [c for c in certs_all if categoria(c) == cat]
        if cc:
            barras.append((nome, sum(1 for c in cc if c.get("link_validacao")) / len(cc), col))
    for i, (lab, val, col) in enumerate(barras):
        yy = y + 268 + i * 44
        o.append(T(x + 34, yy, lab, 12, w=700) + T(x + 246, yy, f"{val * 100:.0f}%", 12, col, 800, "end")
                 + f'<rect x="{x + 34}" y="{yy + 10}" width="212" height="6" rx="3" fill="#08111e"/>'
                 + bar(x + 34, yy + 10, max(2, 212 * val), 6, 3, col, 1.8 + i * .15))
    o.append(f'<line x1="{x + 276}" y1="{y + 76}" x2="{x + 276}" y2="{y + h - 26}" stroke="{C["line"]}"/>'
             + T(x + 298, y + 86, "ROADMAP", 10.5, C["sub"], 800, ls=1.6))
    titulos = " ".join(c.get("titulo", "").lower() for c in certs_all)
    for i, (t_, tag, col, sub, done_kw) in enumerate(ROADMAP):
        ry = y + 128 + i * 66
        if done_kw and done_kw in titulos:
            tag, col, sub = "CONCLUÍDO", "green", "certificado publicado"
        if tag is None:
            ini, fim = FORMACAO[0][1], FORMACAO[0][2]
            tag = f"{min(100, max(0, round(100 * (hoje - ini).days / (fim - ini).days)))}%"
        o.append(f'<circle cx="{x + 304}" cy="{ry - 4}" r="4.5" fill="{C[col]}" filter="url(#glow)"/>'
                 + (f'<line x1="{x + 304}" y1="{ry + 6}" x2="{x + 304}" y2="{ry + 54}" stroke="{C["line"]}" stroke-dasharray="2 4"/>' if i < len(ROADMAP) - 1 else "")
                 + T(x + 320, ry, esc(t_), 12.5, w=800) + T(x + 320, ry + 18, esc(sub), 11, C["mute"]) + chip(x + w - 26, ry + 4, tag, C[col]))

    # (e) tabela
    x, y, w, h = 26, 1088, 1148, 336
    o.append(("</g>" if 'e' != "a" else "") + fade(1.3))
    o.append(panel(x, y, w, h, "e", "TOP CERTIFICAÇÕES & ATRIBUIÇÃO", f"VER TODAS AS {len(certs_all)} →"))
    cols = [x + 40, x + 330, x + 480, x + 610, x + 700, x + 880, x + w - 30]
    o.append(f'<rect x="{x + 20}" y="{y + 70}" width="{w - 40}" height="30" rx="8" fill="#03060c" fill-opacity=".55"/>')
    for cxp, t_ in zip(cols, ["CERTIFICAÇÃO", "INSTITUIÇÃO", "ÁREA", "CARGA", "% DAS HORAS", "CONCLUSÃO", "STATUS"]):
        o.append(T(cxp, y + 89, t_, 10.5, C["mute"], 800, "end" if t_ == "STATUS" else "start", 1.4))
    top5 = sorted(certs, key=lambda c: (-peso(c), str(c.get("data", ""))))[:5]
    hmax = max([horas(c) for c in top5] + [1])
    for i, c in enumerate(top5):
        ry = y + 136 + i * 40
        acol = next((C[col] for n_, col, _ in AREAS if n_ == area_of(c)), C["cyan"])
        dt = parse_date(c.get("data"))
        nome = c.get("titulo", "")
        nome = nome if len(nome) <= 34 else (c.get("curto") or nome[:33] + "…")
        o.append(f'<circle cx="{x + 28}" cy="{ry - 4}" r="3.5" fill="{acol}"/>' + T(cols[0], ry, esc(nome), 13, w=800)
                 + T(cols[1], ry, esc(INST_NOME.get(inst_of(c)[0], (c.get("instituicao") or "")[:16])), 12.5, C["cyan"], 700)
                 + T(cols[2], ry, esc(curto.get(area_of(c), area_of(c).split(" & ")[0])), 12.5, C["sub"])
                 + T(cols[3], ry, esc(carga_txt(c)), 12.5, w=800))
        if horas(c):
            o.append(f'<rect x="{cols[4]}" y="{ry - 9}" width="90" height="7" rx="3.5" fill="#08111e"/>'
                     + bar(cols[4], ry - 9, max(3, 90 * horas(c) / hmax), 7, 3.5, acol, 1.8 + i * .12)
                     + T(cols[4] + 98, ry, f"{100 * horas(c) / max(1, s['h']):.0f}%", 11.5, C["sub"], 700))
        else:
            o.append(T(cols[4], ry, "—", 12.5, C["mute"]))
        o.append(T(cols[5], ry, f"{MESES[dt.month - 1].lower()}/{dt.year}" if dt else "—", 12.5, C["sub"])
                 + (chip(cols[6], ry - 17, "✓ VERIFICADO", C["green"]) if c.get("link_validacao") else chip(cols[6], ry - 17, "PDF", C["blue"])))
        if i < len(top5) - 1:
            o.append(f'<line x1="{x + 20}" y1="{ry + 16}" x2="{x + w - 20}" y2="{ry + 16}" stroke="{C["line"]}" stroke-opacity=".6"/>')

    o.append("</g>")
    o.append(f'<line x1="0" y1="{H - 36}" x2="{W}" y2="{H - 36}" stroke="{C["line"]}"/>'
             f'<circle cx="32" cy="{H - 18}" r="4" fill="{C["green"]}" filter="url(#glow)"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
             + T(44, H - 14, f'ENGINE ATIVO   <tspan fill="#22d3ee">FONTE: REPO CERTIFICACOES</tspan>   ÚLTIMA SYNC: {hoje:%d/%m/%Y}', 10.5, C["mute"], 700, ls=1, fam=MONO)
             + T(W - 28, H - 14, "JAIRO ANALYTICS OS v1.0", 10.5, C["mute"], 700, "end", 1, MONO))
    o.append(f'<clipPath id="all"><rect width="{W}" height="{H}" rx="20"/></clipPath>'
             f'<g clip-path="url(#all)" style="mix-blend-mode:screen"><rect x="-300" y="0" width="220" height="{H}" fill="url(#sweep)" transform="skewX(-12)">'
             f'<animate attributeName="x" values="-300;{W + 300};{W + 300}" keyTimes="0;.35;1" dur="9s" begin="3.5s" repeatCount="indefinite"/></rect></g>')
    o.append("</svg>")
    return "\n".join(o)


def botao(label, sub, col):
    W, H = 300, 64
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{SANS}" role="img" aria-label="Filtro {label}">
<defs><linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#132741"/><stop offset="1" stop-color="#0a1424"/></linearGradient>
<filter id="gl" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<rect x="4" y="4" width="{W - 8}" height="{H - 8}" rx="14" fill="url(#b)" stroke="{col}" stroke-opacity=".55" stroke-width="1.4"/>
<rect x="4" y="4" width="{W - 8}" height="{H - 8}" rx="14" fill="{col}" fill-opacity=".06"/>
<path d="M24 24 h22 l-8 9 v8 l-6 3 v-11z" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round" filter="url(#gl)"/>
<text x="60" y="30" fill="#eef9ff" font-size="15" font-weight="800" letter-spacing="1.6">{label}</text>
<text x="60" y="47" fill="#8fb0c6" font-size="11.5">{sub}</text>
<text x="{W - 22}" y="38" text-anchor="end" fill="{col}" font-size="13" font-weight="800">▾</text>
</svg>
'''


def main():
    src = os.environ.get("CERTS_YML")
    text = open(src, encoding="utf-8").read() if src else urllib.request.urlopen(RAW, timeout=30).read().decode()
    certs = yaml.safe_load(text) or []
    hoje = parse_date(os.environ.get("HOJE")) or date.today()
    os.makedirs(OUT, exist_ok=True)
    blocos = []
    for f in FILTROS:
        key, label, desc, cat, col = f
        sub = [c for c in certs if cat is None or categoria(c) == cat]
        if not sub:
            continue
        open(os.path.join(OUT, f"painel-{key}.svg"), "w", encoding="utf-8").write(render(certs, sub, f, hoje))
        n, hh = len(sub), sum(horas(c) for c in sub)
        alt = f"Painel de performance — {esc(desc)}: {n} certificações, {hh} horas"
        if key == "todos":
            blocos.append(f'<a href="{REPO}"><img src="./assets/painel/painel-todos.svg" width="100%" alt="{alt}"/></a>')
            blocos.append("<br/>\n\n<sub>🔎 FILTRAR POR ÁREA · clique para abrir</sub>")
            continue
        open(os.path.join(OUT, f"filtro-{key}.svg"), "w", encoding="utf-8").write(
            botao(label, f"{n} certificações · {hh}h", C[col]))
        # <a name> sem href: o GitHub não transforma a imagem em link, então o clique abre o filtro
        blocos.append(
            f'<details>\n<summary><a name="filtro-{key}"><img src="./assets/painel/filtro-{key}.svg" height="44" '
            f'alt="Filtro: {esc(desc)}"/></a></summary>\n<br/>\n'
            f'<a href="{REPO}"><img src="./assets/painel/painel-{key}.svg" width="100%" alt="{alt}"/></a>\n</details>')
    block = ("<!-- PAINEL:START -->\n<a name=\"painel\"><img src=\"./assets/titulos/painel.svg\" width=\"100%\" alt=\"Painel de Performance\"/></a>\n\n<div align=\"center\">\n\n"
             + "\n\n".join(blocos) + "\n\n</div>\n<!-- PAINEL:END -->")
    readme = os.path.join(ROOT, "README.md")
    md = open(readme, encoding="utf-8").read()
    md = re.sub(r"<!-- PAINEL:START -->.*?<!-- PAINEL:END -->", lambda m: block, md, flags=re.S)
    open(readme, "w", encoding="utf-8").write(md)
    print(len(FILTROS), "painéis gerados")


if __name__ == "__main__":
    main()
