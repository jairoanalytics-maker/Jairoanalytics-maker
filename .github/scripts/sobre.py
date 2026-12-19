"""'Sobre mim' no estilo do portfólio (jairoanalytics-maker.github.io/jaironatanael).

Gera:
  assets/sobre/hero.svg   apresentação com foto, ferramentas orbitando e terminal digitando
  assets/sobre/areas.svg  "Três áreas, um mesmo objetivo." com mini-animações

Rodar:  python .github/scripts/sobre.py
A foto fica em .github/scripts/sobre/foto.jpg (quadrada).
"""
import base64
import html
import os

AQUI = os.path.dirname(__file__)
OUT = os.path.join(AQUI, "..", "..", "assets", "sobre")
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
AZUL = "#7ab2ff"
esc = html.escape

# ----------------------------------------------------------------- textos
STATUS = "Disponível para novas oportunidades · Anápolis, GO"
NOME, SOBRENOME = "Jairo", "Natanael"
LEMA = ("Confiabilidade na operação. ", "Decisões com dados.")
COMANDOS = ["engenharia_de_producao", "ciencia_de_dados", "inteligencia_artificial"]
RESUMO = [
    [("Engenheiro de Produção", True), (" com experiência em supervisão de", False)],
    [("manutenção, melhoria contínua e análise de dados. Uno engenharia,", False)],
    [("Ciência de Dados e Inteligência Artificial para tornar operações", False)],
    [("mais confiáveis, eficientes e seguras.", False)],
]
SELOS = ["Lean Six Sigma Black Belt", "Engenharia de Produção", "Técnico em Segurança do Trabalho"]
KPIS = [("+15%", "OEE · Grupo Ellis"), ("−30%", "rupturas · Teuto"), ("−25%", "setup · Organize")]
FERRAMENTAS = [  # (texto, ícone, cor, x, y)
    ("Power BI", "bars", "#f2c811", 880, 70),
    ("TOTVS Protheus", "cube", "#ef4466", 640, 128),
    ("Python", "code", "#4b8bbe", 1062, 236),
    ("Machine Learning", "atom", "#a78bfa", 612, 420),
    ("SQL", "db", "#14b8a6", 1060, 452),
    ("Excel", "grid", "#21a366", 760, 520),
]

AREAS = [
    dict(cod="eng.producao", ext=".lean", cor="#fbbf24", titulo="Engenharia de Produção", arte="barras",
         texto=["Lean, PCM e melhoria contínua: OEE,", "setup, perdas, paradas programadas", "e planos de manutenção."],
         tags=["OEE", "Kaizen", "5S", "DMAIC", "PCM"]),
    dict(cod="ciencia.dados", ext=".bi", cor="#34d399", titulo="Ciência de Dados", arte="linha",
         texto=["Tratamento, análise e visualização", "de dados operacionais em", "dashboards e relatórios gerenciais."],
         tags=["Power BI", "MySQL", "Excel", "MTBF · MTTR"]),
    dict(cod="inteligencia.artificial", ext=".ml", cor="#a78bfa", titulo="Inteligência Artificial", arte="rede",
         texto=["Manutenção preditiva e previsão de", "falhas a partir dos dados dos ativos,", "hoje em formação no bacharelado em IA."],
         tags=["Machine Learning", "Preditiva", "Elements of AI"]),
]


# ----------------------------------------------------------------- ícones das ferramentas
def glifo(tipo, x, y, c):
    if tipo == "bars":
        return "".join(f'<rect x="{x + i * 5}" y="{y + 10 - h}" width="3" height="{h}" rx="1" fill="{c}"/>'
                       for i, h in enumerate((5, 8, 11)))
    if tipo == "cube":
        return (f'<path d="M{x + 7} {y - 1} L{x + 14} {y + 3} V{y + 11} L{x + 7} {y + 15} L{x} {y + 11} V{y + 3} Z '
                f'M{x} {y + 3} L{x + 7} {y + 7} L{x + 14} {y + 3} M{x + 7} {y + 7} V{y + 15}" fill="none" '
                f'stroke="{c}" stroke-width="1.8" stroke-linejoin="round"/>')
    if tipo == "code":
        return (f'<path d="M{x + 4} {y + 2} L{x} {y + 7} L{x + 4} {y + 12} M{x + 10} {y + 2} L{x + 14} {y + 7} '
                f'L{x + 10} {y + 12}" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" '
                f'stroke-linejoin="round"/>')
    if tipo == "atom":
        cx, cy = x + 7, y + 7
        return (f'<g fill="none" stroke="{c}" stroke-width="1.5">'
                + "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="8" ry="3.2" transform="rotate({a} {cx} {cy})"/>'
                          for a in (0, 60, 120))
                + f'</g><circle cx="{cx}" cy="{cy}" r="1.8" fill="{c}"/>')
    if tipo == "db":
        return (f'<g fill="none" stroke="{c}" stroke-width="1.8"><ellipse cx="{x + 7}" cy="{y + 2}" rx="6" ry="2.4"/>'
                f'<path d="M{x + 1} {y + 2} V{y + 12} C{x + 1} {y + 15} {x + 13} {y + 15} {x + 13} {y + 12} V{y + 2} '
                f'M{x + 1} {y + 7} C{x + 1} {y + 10} {x + 13} {y + 10} {x + 13} {y + 7}"/></g>')
    if tipo == "grid":
        return (f'<rect x="{x}" y="{y}" width="14" height="13" rx="2" fill="none" stroke="{c}" stroke-width="1.8"/>'
                f'<path d="M{x} {y + 4.5} H{x + 14} M{x} {y + 8.5} H{x + 14} M{x + 5} {y} V{y + 13}" '
                f'stroke="{c}" stroke-width="1.5"/>')
    return ""


def chip(i, texto, tipo, cor, x, y):
    w = len(texto) * 8.6 + 52
    ital = ' font-style="italic"' if tipo in ("atom", "cube") else ""
    dur, dl = 5 + (i % 3), i * .7
    return (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" '
            f'dur="{dur}s" begin="-{dl}s" repeatCount="indefinite" calcMode="spline" '
            f'keySplines=".45 0 .55 1;.45 0 .55 1"/>'
            f'<rect x="{x + 2}" y="{y + 5}" width="{w:.0f}" height="38" rx="11" fill="#000" fill-opacity=".35"/>'
            f'<rect x="{x}" y="{y}" width="{w:.0f}" height="38" rx="11" fill="#eef4fb"/>'
            f'{glifo(tipo, x + 16, y + 12, cor)}'
            f'<text x="{x + 40}" y="{y + 24.5}" font-size="15" font-weight="600" fill="#162338"{ital}>{esc(texto)}</text>'
            f'</g>')


def foto_uri(nome="foto.jpg"):
    with open(os.path.join(AQUI, "sobre", nome), "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()


def fumaca(W, H):
    """a fumaça do site: textura de fumaça (sobre/fumaca.jpg, gerada por gerar_fumaca.py) em duas camadas
    que derivam devagar em sentidos opostos, com véu escuro atrás do texto e granulado por cima."""
    with open(os.path.join(AQUI, "sobre", "fumaca.jpg"), "rb") as f:
        uri = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()
    fw, fh = W + 420, H + 300
    return (
        '<filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2"/>'
        '<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .9 0"/></filter>'
        '<radialGradient id="veu" cx=".28" cy=".5" r=".55"><stop offset="0" stop-color="#02040A" stop-opacity=".42"/>'
        '<stop offset="1" stop-color="#02040A" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="base" x1="0" y1="0" x2="0" y2="1"><stop offset=".7" stop-color="#02040A" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#02040A" stop-opacity=".7"/></linearGradient>'
        f'<defs><image id="fum" href="{uri}" width="{fw}" height="{fh}" preserveAspectRatio="none"/></defs>'
        '<use href="#fum" x="-300" y="-220">'
        '<animateTransform attributeName="transform" type="translate" values="0 0;190 110;70 190;0 0" '
        'dur="40s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1;.45 0 .55 1"/></use>'
        '<g opacity=".85"><animate attributeName="opacity" values=".85;.45;.85" dur="17s" repeatCount="indefinite"/>'
        f'<g transform="scale(-1 1)"><use href="#fum" x="-{fw - 300}" y="-120">'
        '<animateTransform attributeName="transform" type="translate" values="0 0;-140 -70;-40 -140;0 0" '
        'dur="61s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1;.45 0 .55 1"/>'
        '</use></g></g>'
        f'<rect width="{W}" height="{H}" fill="url(#veu)"/><rect width="{W}" height="{H}" fill="url(#base)"/>'
        f'<rect width="{W}" height="{H}" filter="url(#gr)" opacity=".05"/>')


def nome_escrito(x, base, T=12):
    """'Jairo Natanael' como no site (Natanael em degradê azul), aparecendo como se fosse escrito:
    o texto é revelado da esquerda para a direita com um cursor brilhante na frente; a cada T s recomeça."""
    larg = 470
    esc_t = 1.8 / T
    rep = f'dur="{T}s" repeatCount="indefinite"'
    curva = 'calcMode="spline" keySplines=".45 .05 .3 1;0 0 1 1"'
    return (
        '<defs><linearGradient id="grad" gradientUnits="userSpaceOnUse" x1="{0}" y1="0" x2="{1}" y2="0">'.format(x + 150, x + larg)
        + '<stop offset="0" stop-color="#63A4E0"/><stop offset=".45" stop-color="#9DC9F0"/>'
        '<stop offset=".55" stop-color="#DAEDFC"/><stop offset="1" stop-color="#63A4E0"/>'
        '<animateTransform attributeName="gradientTransform" type="translate" values="-260 0;260 0;260 0" '
        'keyTimes="0;.45;1" dur="5s" repeatCount="indefinite"/></linearGradient>'
        f'<clipPath id="escrita"><rect x="{x - 6}" y="{base - 70}" width="0" height="96">'
        f'<animate attributeName="width" values="0;{larg + 20};{larg + 20}" keyTimes="0;{esc_t:.3f};1" {rep} {curva}/>'
        '</rect></clipPath></defs>'
        f'<g><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.9;.96;1" {rep}/>'
        f'<text x="{x}" y="{base}" font-size="68" font-weight="300" letter-spacing="-1.5" fill="#f3f7fc" '
        f'clip-path="url(#escrita)">Jairo <tspan fill="url(#grad)" font-weight="400">Natanael</tspan></text>'
        f'<rect x="{x - 4}" y="{base - 56}" width="4" height="64" rx="2" fill="#DAEDFC">'
        f'<animate attributeName="x" values="{x - 4};{x + larg + 8};{x + larg + 8}" keyTimes="0;{esc_t:.3f};1" {rep} {curva}/>'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{esc_t:.3f};{esc_t + .03:.3f};1" {rep}/></rect>'
        '</g>')


# ----------------------------------------------------------------- hero
def hero():
    W, H = 1200, 640
    cx, cy, r = 870, 310, 142
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="{SANS}" role="img" aria-label="Jairo Natanael — Confiabilidade na operação. Decisões com dados.">',
         '<defs>',
         '<linearGradient id="bg" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="#0f2140"/>'
         '<stop offset=".6" stop-color="#091629"/><stop offset="1" stop-color="#050a14"/></linearGradient>',
         f'<radialGradient id="glow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
         f'gradientTransform="translate({cx} {cy + 120}) scale(520 360)"><stop offset="0" stop-color="#2f6fc0" '
         'stop-opacity=".42"/><stop offset="1" stop-color="#2f6fc0" stop-opacity="0"/></radialGradient>',
         f'<radialGradient id="halo" cx="{cx}" cy="{cy}" r="{r + 40}" gradientUnits="userSpaceOnUse">'
         f'<stop offset=".78" stop-color="{AZUL}" stop-opacity="0"/><stop offset=".9" stop-color="{AZUL}" '
         'stop-opacity=".28"/><stop offset="1" stop-color="#7ab2ff" stop-opacity="0"/></radialGradient>',
         f'<clipPath id="fc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>',
         f'<clipPath id="card"><rect width="{W}" height="{H}" rx="24"/></clipPath>',
         '</defs>',
         '<g clip-path="url(#card)">',
         f'<rect width="{W}" height="{H}" fill="url(#bg)"/>{fumaca(W, H)}<rect width="{W}" height="{H}" fill="url(#glow)"/>',
         '</g>',
         f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="23" fill="none" stroke="#7ab2ff" stroke-opacity=".16" stroke-width="2"/>']

    # ---- lado esquerdo
    x = 56
    sw = len(STATUS) * 8.5 + 56
    o.append(f'<rect x="{x}" y="46" width="{sw:.0f}" height="38" rx="19" fill="#0a1424" fill-opacity=".7" '
             f'stroke="#9fc3f0" stroke-opacity=".25"/>'
             f'<circle cx="{x + 22}" cy="65" r="5" fill="#4ade80"><animate attributeName="opacity" values="1;.3;1" '
             f'dur="1.8s" repeatCount="indefinite"/></circle>'
             f'<text x="{x + 38}" y="70" font-family="{MONO}" font-size="14.5" fill="#cfe0f5">{esc(STATUS)}</text>')
    o.append(f'<path d="M{x} 126 H{x + 34}" stroke="#8fb3e8" stroke-width="1.5"/>'
             f'<text x="{x + 46}" y="131" font-family="{MONO}" font-size="14" letter-spacing="3" fill="#8fb3e8">OLÁ, EU SOU</text>')
    o.append(nome_escrito(x - 3, 200))
    o.append(f'<text x="{x}" y="246" font-size="24" font-weight="300" fill="#dfe8f5">{esc(LEMA[0])}'
             f'<tspan fill="{AZUL}">{esc(LEMA[1])}</tspan></text>')

    # terminal com comandos que se alternam (digitação)
    ty, slot = 272, 3.2
    ciclo = slot * len(COMANDOS)
    o.append(f'<rect x="{x}" y="{ty}" width="380" height="44" rx="9" fill="#e9f1fb"/>'
             f'<text x="{x + 16}" y="{ty + 28}" font-family="{MONO}" font-size="16" fill="#173a6e">jairo@ops:~$</text>')
    px = x + 16 + 13 * 9.6
    for i, cmd in enumerate(COMANDOS):
        a, b = i * slot / ciclo, (i + 1) * slot / ciclo
        tw = len(cmd) * 9.6
        typ = min(b, a + 1.1 / ciclo)
        o.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" '
                 f'keyTimes="0;{a:.4f};{b - .001:.4f};{b:.4f};1" dur="{ciclo}s" repeatCount="indefinite" calcMode="discrete"/>'
                 f'<clipPath id="t{i}"><rect x="{px}" y="{ty}" width="0" height="44">'
                 f'<animate attributeName="width" values="0;0;{tw + 2:.0f};{tw + 2:.0f}" keyTimes="0;{a:.4f};{typ:.4f};1" '
                 f'dur="{ciclo}s" repeatCount="indefinite"/></rect></clipPath>'
                 f'<text x="{px}" y="{ty + 28}" font-family="{MONO}" font-size="16" fill="#0c1a2e" '
                 f'clip-path="url(#t{i})">{esc(cmd)}</text>'
                 f'<rect y="{ty + 12}" width="9" height="20" fill="#2f6fc0">'
                 f'<animate attributeName="x" values="{px};{px};{px + tw + 3:.0f};{px + tw + 3:.0f}" '
                 f'keyTimes="0;{a:.4f};{typ:.4f};1" dur="{ciclo}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite" calcMode="discrete"/>'
                 f'</rect></g>')

    # resumo
    for i, partes in enumerate(RESUMO):
        spans = "".join(f'<tspan fill="#f3f7fc" font-weight="600">{esc(t)}</tspan>' if b else esc(t) for t, b in partes)
        o.append(f'<text x="{x}" y="{360 + i * 27}" font-size="17.5" fill="#aebdd1">{spans}</text>')

    # selos
    sx, sy = x, 474
    for s in SELOS:
        if sx + len(s) * 7.6 > 600:
            sx, sy = x, sy + 24
        o.append(f'<path d="M{sx + 4} {sy} l4 4 l-4 4 l-4 -4 Z" fill="{AZUL}" fill-opacity=".8"/>'
                 f'<text x="{sx + 14}" y="{sy + 9}" font-family="{MONO}" font-size="12.5" fill="#8fa6c4">{esc(s)}</text>')
        sx += len(s) * 7.6 + 34

    # mini KPIs
    for i, (v, rot) in enumerate(KPIS):
        kx = x + i * 172
        o.append(f'<rect x="{kx}" y="530" width="160" height="66" rx="14" fill="#0a1424" fill-opacity=".75" '
                 f'stroke="#9fc3f0" stroke-opacity=".18"/>'
                 f'<text x="{kx + 16}" y="562" font-size="25" font-weight="700" fill="{AZUL}">{esc(v)}</text>'
                 f'<text x="{kx + 16}" y="583" font-family="{MONO}" font-size="11.5" fill="#8fa6c4">{esc(rot)}</text>')

    # ---- lado direito: foto + órbitas
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r + 95}" fill="none" stroke="#9fc3f0" stroke-opacity=".10"/>')
    o.append(f'<g><animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};360 {cx} {cy}" '
             f'dur="60s" repeatCount="indefinite"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r + 55}" fill="none" stroke="#9fc3f0" stroke-opacity=".22" '
             f'stroke-dasharray="2 7"/><circle cx="{cx + r + 55}" cy="{cy}" r="4" fill="{AZUL}"/>'
             f'<circle cx="{cx - r - 55}" cy="{cy}" r="2.5" fill="#7ab2ff"/></g>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r + 40}" fill="url(#halo)">'
             f'<animate attributeName="opacity" values=".6;1;.6" dur="4s" repeatCount="indefinite"/></circle>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r + 14}" fill="#0b1a30" stroke="#9fc3f0" stroke-opacity=".16"/>')
    # olho de IA no círculo, com um brilho atravessando em diagonal de tempos em tempos
    o.append(f'<image href="{foto_uri("olho.jpg")}" x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" '
             f'clip-path="url(#fc)" preserveAspectRatio="xMidYMid slice"/>'
             f'<defs><linearGradient id="br" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
             f'<stop offset=".5" stop-color="#eaf4ff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
             f'</linearGradient></defs><g clip-path="url(#fc)"><g transform="rotate(-30 {cx} {cy})">'
             f'<rect x="{cx - 2 * r}" y="{cy - 2 * r}" width="70" height="{4 * r}" fill="url(#br)">'
             f'<animate attributeName="x" values="{cx - 2 * r};{cx + 2 * r};{cx + 2 * r}" keyTimes="0;.35;1" dur="5s" '
             f'repeatCount="indefinite" calcMode="spline" keySplines=".4 0 .2 1;0 0 1 1"/></rect></g></g>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{AZUL}" stroke-width="4"/>')
    o.append(f'<rect x="{cx - 62}" y="{cy + r - 4}" width="124" height="34" rx="17" fill="#0b1626" '
             f'stroke="#9fc3f0" stroke-opacity=".3"/><circle cx="{cx - 42}" cy="{cy + r + 13}" r="4.5" fill="#4ade80">'
             f'<animate attributeName="opacity" values="1;.3;1" dur="1.8s" repeatCount="indefinite"/></circle>'
             f'<text x="{cx - 30}" y="{cy + r + 18}" font-family="{MONO}" font-size="14" font-weight="700" '
             f'fill="#e6f0fb">Disponível</text>')
    for i, f in enumerate(FERRAMENTAS):
        o.append(chip(i, *f))
    o.append('</svg>')
    return "\n".join(o)


# ----------------------------------------------------------------- três áreas
def arte(tipo, x, y, w, h, c):
    if tipo == "barras":
        alt = [(56, 62), (66, 72), (56, 68), (72, 58), (72, 80)]
        bw, gap = 30, 16
        bx = x + (w - (5 * bw + 4 * gap)) / 2
        s = ""
        for i, (a, b) in enumerate(alt):
            base = y + h - 16
            op = ".55" if i < 3 else "1"
            s += (f'<rect x="{bx + i * (bw + gap):.0f}" y="{base - a}" width="{bw}" height="{a}" rx="3" fill="{c}" fill-opacity="{op}">'
                  f'<animate attributeName="height" values="{a};{b};{a}" dur="{3 + i * .4}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="y" values="{base - a};{base - b};{base - a}" dur="{3 + i * .4}s" '
                  f'repeatCount="indefinite"/></rect>')
        return s
    if tipo == "linha":
        pts = [(0, .78), (.12, .7), (.25, .74), (.38, .55), (.5, .6), (.62, .42), (.75, .46), (.88, .28), (1, .22)]
        xs = [(x + 18 + p * (w - 36), y + 12 + q * (h - 24)) for p, q in pts]
        d = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in xs)
        grid = "".join(f'<path d="M{x + 18} {y + h * k:.0f} H{x + w - 18}" stroke="#ffffff" stroke-opacity=".07"/>'
                       for k in (.3, .55, .8))
        return (grid + f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2.5" stroke-linejoin="round" '
                f'stroke-dasharray="600" stroke-dashoffset="600"><animate attributeName="stroke-dashoffset" '
                f'values="600;0;0;600" keyTimes="0;.45;.85;1" dur="5s" repeatCount="indefinite"/></path>'
                f'<circle r="5" fill="{c}"><animateMotion path="{d}" keyPoints="0;1;1;0" keyTimes="0;.45;.85;1" '
                f'calcMode="linear" dur="5s" repeatCount="indefinite"/></circle>')
    if tipo == "rede":
        camadas = [[.35, .7], [.18, .5, .82], [.3, .7], [.5]]
        nos = []
        for i, cam in enumerate(camadas):
            nx = x + 46 + i * (w - 92) / (len(camadas) - 1)
            nos.append([(nx, y + v * h) for v in cam])
        s, k = "", 0
        for a, b in zip(nos, nos[1:]):
            for p in a:
                for q in b:
                    s += f'<path d="M{p[0]:.0f} {p[1]:.0f} L{q[0]:.0f} {q[1]:.0f}" stroke="{c}" stroke-opacity=".28"/>'
        rota = [nos[0][0], nos[1][1], nos[2][1], nos[3][0]]
        dpath = "M" + " L".join(f"{p[0]:.0f} {p[1]:.0f}" for p in rota)
        s += (f'<circle r="3.5" fill="#fff"><animateMotion path="{dpath}" dur="2.4s" repeatCount="indefinite"/></circle>')
        for i, cam in enumerate(nos):
            for p in cam:
                last = i == len(nos) - 1
                k += 1
                s += (f'<circle cx="{p[0]:.0f}" cy="{p[1]:.0f}" r="{7 if last else 6}" '
                      f'fill="{"#f3f7fc" if last else c}" fill-opacity="{1 if last else .75}">'
                      f'<animate attributeName="fill-opacity" values=".45;1;.45" dur="2.4s" begin="{k * .2:.1f}s" '
                      f'repeatCount="indefinite"/></circle>')
        return s
    return ""


def areas():
    W, H = 1200, 626
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="{SANS}" role="img" aria-label="Três áreas, um mesmo objetivo: Engenharia de Produção, '
         f'Ciência de Dados e Inteligência Artificial">',
         '<defs><linearGradient id="cd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1626"/>'
         '<stop offset="1" stop-color="#060c16"/></linearGradient>'
         '<radialGradient id="gw" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(260 0) scale(700 380)">'
         '<stop offset="0" stop-color="#2f6fc0" stop-opacity=".16"/><stop offset="1" stop-color="#2f6fc0" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1422"/>'
         '<stop offset="1" stop-color="#0d1a2b"/></linearGradient></defs>',
         f'<clipPath id="pn"><rect width="{W}" height="{H}" rx="24"/></clipPath>'
         f'<g clip-path="url(#pn)"><rect width="{W}" height="{H}" fill="#050a14"/>'
         f'<rect width="{W}" height="{H}" fill="url(#gw)"/></g>'
         f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="23" fill="none" stroke="#7ab2ff" stroke-opacity=".16" stroke-width="2"/>'
         f'<text x="40" y="74" font-size="44" font-weight="300" letter-spacing="-1" fill="#f3f7fc">Três áreas, '
         f'<tspan fill="{AZUL}">um mesmo objetivo.</tspan></text>',
         '<text x="40" y="114" font-size="18" fill="#8fa6c4">A engenharia mostra onde está a perda, os dados mostram '
         'o porquê e a inteligência artificial</text>',
         '<text x="40" y="140" font-size="18" fill="#8fa6c4">antecipa a próxima falha.</text>']
    cw, gap, y0, ch = 360, 20, 172, 416
    for i, a in enumerate(AREAS):
        x = 40 + i * (cw + gap)
        c = a["cor"]
        o.append(f'<rect x="{x}" y="{y0}" width="{cw}" height="{ch}" rx="20" fill="url(#cd)" '
                 f'stroke="#9fc3f0" stroke-opacity=".14" stroke-width="1.5"/>')
        o.append(f'<text x="{x + 26}" y="{y0 + 40}" font-family="{MONO}" font-size="13.5" font-weight="700" '
                 f'fill="{c}">{esc(a["cod"])}</text><text x="{x + cw - 26}" y="{y0 + 40}" text-anchor="end" '
                 f'font-family="{MONO}" font-size="13.5" fill="#5d7390">{esc(a["ext"])}</text>')
        ax, ay, aw, ah = x + 26, y0 + 60, cw - 52, 120
        o.append(f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="12" fill="url(#ar)" '
                 f'stroke="#9fc3f0" stroke-opacity=".12"/>')
        o.append(f'<clipPath id="ab{i}"><rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="12"/></clipPath>'
                 f'<ellipse cx="{ax + aw / 2}" cy="{ay + ah}" rx="{aw / 2 - 10}" ry="30" fill="{c}" fill-opacity=".09" '
                 f'clip-path="url(#ab{i})"/>')
        o.append(arte(a["arte"], ax, ay, aw, ah, c))
        o.append(f'<text x="{x + 26}" y="{y0 + 228}" font-size="22" fill="#f3f7fc">{esc(a["titulo"])}</text>')
        for k, ln in enumerate(a["texto"]):
            o.append(f'<text x="{x + 26}" y="{y0 + 266 + k * 25}" font-size="16" fill="#9fb1c8">{esc(ln)}</text>')
        tx, tyy = x + 26, y0 + 340
        for t in a["tags"]:
            tw = len(t) * 7.9 + 22
            if tx + tw > x + cw - 20:
                tx, tyy = x + 26, tyy + 34
            o.append(f'<rect x="{tx:.0f}" y="{tyy}" width="{tw:.0f}" height="26" rx="7" fill="none" stroke="{c}" '
                     f'stroke-opacity=".35"/><text x="{tx + tw / 2:.0f}" y="{tyy + 17.5}" text-anchor="middle" '
                     f'font-family="{MONO}" font-size="12.5" fill="#d4deea">{esc(t)}</text>')
            tx += tw + 8
    o.append('</svg>')
    return "\n".join(o)


def main():
    os.makedirs(OUT, exist_ok=True)
    for nome, fn in (("hero.svg", hero), ("areas.svg", areas)):
        with open(os.path.join(OUT, nome), "w") as f:
            f.write(fn())
        print("OK:", nome)


if __name__ == "__main__":
    main()
