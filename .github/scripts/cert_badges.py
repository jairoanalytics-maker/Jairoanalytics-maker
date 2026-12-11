"""Selos de certificação no perfil.

Lê certificados.yml do repositório Certificacoes (público), desenha um selo por
certificado em assets/selos/ e reescreve a seção entre os marcadores
<!-- CERTS:START --> e <!-- CERTS:END --> do README.

Uso:  python .github/scripts/cert_badges.py            (baixa o YAML do GitHub)
      CERTS_YML=/caminho/certificados.yml python ...  (usa um arquivo local)
"""
import html, os, re, textwrap, unicodedata, urllib.request

import yaml


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "selos")
REPO = "https://github.com/jairoanalytics-maker/Certificacoes"
RAW = "https://raw.githubusercontent.com/jairoanalytics-maker/Certificacoes/main/certificados.yml"
SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

# cor e nome curto por instituição (só cores, sem logotipos)
INST = [
    ("data science academy", "DSA", "#2dd4bf"),
    ("itaú", "ITAÚ · DIO", "#ff7a1a"),
    ("dio", "DIO", "#b26bff"),
    ("fm2s", "FM2S", "#f5b942"),
    ("fgv", "FGV", "#3b9eff"),
    ("wolfram", "WOLFRAM U", "#ff5a4a"),
    ("helsinki", "UNIV. HELSINKI", "#7c83ff"),
]
ESPECIAL = {"green belt": "#3fdc6a"}

# grupos (pasta do arquivo no repositório Certificacoes): rótulo, cor, ícone 24x24
GRUPOS = [
    ("ti", "TECNOLOGIA DA INFORMAÇÃO", "#22d3ee",
     '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/>'
     '<path d="M9 2.5v3M15 2.5v3M9 18.5v3M15 18.5v3M2.5 9h3M2.5 15h3M18.5 9h3M18.5 15h3"/>'),
    ("engenharia", "ENGENHARIA DE PRODUÇÃO", "#fbbf24",
     '<circle cx="12" cy="12" r="3.2"/><path d="M12 2.8v2.6M12 18.6v2.6M2.8 12h2.6M18.6 12h2.6'
     'M5.5 5.5l1.9 1.9M16.6 16.6l1.9 1.9M5.5 18.5l1.9-1.9M16.6 7.4l1.9-1.9"/>'),
    ("internacional", "INTERNACIONAIS", "#a78bfa",
     '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.6 2.4 3.8 5.2 3.8 8.5s-1.2 6.1-3.8 8.5'
     'M12 3.5C9.4 5.9 8.2 8.7 8.2 12s1.2 6.1 3.8 8.5"/>'),
]


NOME = {"ti": "Tecnologia da Informação", "engenharia": "Engenharia de Produção",
        "internacional": "Certificados Internacionais", "outros": "Outros cursos"}


def grupo_de(c):
    partes = (c.get("arquivo") or "").split("/")
    return partes[1] if len(partes) >= 3 else "outros"


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:50]


def inst_info(c):
    i = (c.get("instituicao") or "").lower()
    for key, short, color in INST:
        if key in i:
            break
    else:
        short, color = (c.get("instituicao") or "").upper()[:16], "#22d3ee"
    t = (c.get("titulo") or "").lower()
    for k, col in ESPECIAL.items():
        if k in t:
            color = col
    return short, color


# ícones (24x24, traço) — o selo mostra só o ícone; o nome aparece ao passar o mouse
ICONES = {
    "banco": '<ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/><path d="M4.5 5.5v13c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8v-13'
             'M4.5 12c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8"/>',
    "rede": '<circle cx="4.5" cy="7" r="2"/><circle cx="4.5" cy="17" r="2"/><circle cx="12" cy="4.5" r="2"/>'
            '<circle cx="12" cy="12" r="2"/><circle cx="12" cy="19.5" r="2"/><circle cx="19.5" cy="12" r="2.2"/>'
            '<path d="M6.3 7.8l3.9-2.6M6.3 7.8l3.8 3.4M6.3 16.2l3.8-3.4M6.3 16.2l3.9 2.6M14 4.9l3.9 5.8M14 12h3.3M14 19.1l3.9-5.8"/>',
    "barras": '<path d="M3 21h18"/><rect x="4.5" y="12" width="3.5" height="7" rx="1"/><rect x="10.2" y="4" width="3.5" height="15" rx="1"/>'
              '<rect x="15.9" y="8" width="3.5" height="11" rx="1"/>',
    "brilho": '<path d="M10 3c.8 4.6 2.4 6.2 7 7-4.6.8-6.2 2.4-7 7-.8-4.6-2.4-6.2-7-7 4.6-.8 6.2-2.4 7-7z"/>'
              '<path d="M18.5 14.5c.3 1.9 1 2.6 2.9 2.9-1.9.3-2.6 1-2.9 2.9-.3-1.9-1-2.6-2.9-2.9 1.9-.3 2.6-1 2.9-2.9z"/>',
    "painel": '<rect x="3" y="3.5" width="18" height="17" rx="2.5"/><path d="M3 8.5h18M9 8.5v12"/>'
              '<path d="M12 17l2.5-3 2 1.6 2.5-3.6"/>',
    "chat": '<path d="M4 5.5h16a1.5 1.5 0 0 1 1.5 1.5v9a1.5 1.5 0 0 1-1.5 1.5H10l-4.5 3.5V17.5H4A1.5 1.5 0 0 1 2.5 16V7A1.5 1.5 0 0 1 4 5.5z"/>'
            '<path d="M12 8.2c.4 1.9 1 2.5 2.9 2.9-1.9.4-2.5 1-2.9 2.9-.4-1.9-1-2.5-2.9-2.9 1.9-.4 2.5-1 2.9-2.9z"/>',
    "cafe": '<path d="M4 9h12v6a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/><path d="M16 10.5h1.5a2.5 2.5 0 0 1 0 5H16"/>'
            '<path d="M8 2.5c-.8 1 .8 2 0 3M12 2.5c-.8 1 .8 2 0 3"/>',
    "git": '<circle cx="6" cy="5" r="2.2"/><circle cx="6" cy="19" r="2.2"/><circle cx="18" cy="9" r="2.2"/>'
           '<path d="M6 7.2v9.6M18 11.2c0 3.5-3 4.6-9.8 5.6"/>',
    "alvo": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5.2"/><circle cx="12" cy="12" r="1.6"/>'
            '<path d="M12 12l7-7M16.5 3.8l2.7 1-.1 2.9"/>',
    "fluxo": '<rect x="2.5" y="3.5" width="6" height="5" rx="1.2"/><rect x="15.5" y="9.5" width="6" height="5" rx="1.2"/>'
             '<rect x="2.5" y="15.5" width="6" height="5" rx="1.2"/><path d="M8.5 6h3.5v6h3.5M8.5 18h3.5v-6"/>',
    "cinco": '<rect x="3" y="3" width="7.5" height="7.5" rx="1.6"/><rect x="13.5" y="3" width="7.5" height="7.5" rx="1.6"/>'
             '<rect x="3" y="13.5" width="7.5" height="7.5" rx="1.6"/><rect x="13.5" y="13.5" width="7.5" height="7.5" rx="1.6"/>'
             '<circle cx="12" cy="12" r="2.4"/>',
    "medidor": '<path d="M3.5 16a8.5 8.5 0 1 1 17 0"/><path d="M12 16l4.5-5"/><circle cx="12" cy="16" r="1.6"/>'
               '<path d="M6 16h1.5M16.5 16H18M12 7.5V9M7.8 9.8l1 1M16.2 9.8l-1 1"/>',
    "cronometro": '<circle cx="12" cy="13.5" r="7.5"/><path d="M12 13.5l3-3M10 2.5h4M12 2.5V6M18.5 6.5l1.5-1.5"/>',
    "conversa": '<path d="M3 5.5a1.5 1.5 0 0 1 1.5-1.5h9A1.5 1.5 0 0 1 15 5.5V11a1.5 1.5 0 0 1-1.5 1.5H8L4.5 15v-2.5A1.5 1.5 0 0 1 3 11z"/>'
                '<path d="M17.5 8.5h2a1.5 1.5 0 0 1 1.5 1.5v5.5a1.5 1.5 0 0 1-1.5 1.5H19V19.5L15.8 17h-4.3A1.5 1.5 0 0 1 10 15.5v-.5"/>',
    "prancheta": '<rect x="4.5" y="4" width="15" height="17.5" rx="2"/><path d="M9 4V2.8h6V4M8.5 13l2.5 2.5 4.5-5"/>',
    "orbita": '<circle cx="12" cy="12" r="2"/><ellipse cx="12" cy="12" rx="9.5" ry="3.8"/>'
              '<ellipse cx="12" cy="12" rx="9.5" ry="3.8" transform="rotate(60 12 12)"/>'
              '<ellipse cx="12" cy="12" rx="9.5" ry="3.8" transform="rotate(120 12 12)"/>',
    "dispersao": '<path d="M3.5 3.5v17h17"/><circle cx="8" cy="15" r="1.4"/><circle cx="11" cy="11.5" r="1.4"/>'
                 '<circle cx="14.5" cy="13" r="1.4"/><circle cx="17.5" cy="7.5" r="1.4"/><circle cx="9" cy="7" r="1.4"/>',
    "olho": '<path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="3.2"/>'
            '<path d="M12 10.3v1.7h1.7"/>',
    "medalha": '<circle cx="12" cy="14.5" r="6"/><path d="M8.5 9.6L6 2.5h4l2 4.5 2-4.5h4l-2.5 7.1"/>'
               '<path d="M12 11.8l.9 1.8 2 .3-1.5 1.4.4 2-1.8-1-1.8 1 .4-2-1.5-1.4 2-.3z"/>',
    "chip": '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/>'
            '<path d="M9 2.5v3M15 2.5v3M9 18.5v3M15 18.5v3M2.5 9h3M2.5 15h3M18.5 9h3M18.5 15h3"/>',
    "engrenagem": '<circle cx="12" cy="12" r="3.2"/><path d="M12 2.8v2.6M12 18.6v2.6M2.8 12h2.6M18.6 12h2.6'
                  'M5.5 5.5l1.9 1.9M16.6 16.6l1.9 1.9M5.5 18.5l1.9-1.9M16.6 7.4l1.9-1.9"/>',
    "globo": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.6 2.4 3.8 5.2 3.8 8.5s-1.2 6.1-3.8 8.5'
             'M12 3.5C9.4 5.9 8.2 8.7 8.2 12s1.2 6.1 3.8 8.5"/>',
}
# palavra no título → ícone (a primeira que bater vale)
REGRAS = [
    ("black belt", "medalha"), ("green belt", "alvo"), ("seis sigma", "alvo"), ("six sigma", "alvo"),
    ("engenharia de dados", "banco"), ("sql", "banco"), ("power bi", "barras"),
    ("ia moderna", "brilho"), ("dashboard", "painel"), ("chatgpt", "chat"), ("generativa", "chat"), ("java", "cafe"),
    ("git", "git"), ("data science e", "rede"), ("machine learning", "rede"),
    ("elements of ai", "orbita"), ("visual explorations", "dispersao"), ("visual exploration", "olho"),
    ("processos", "fluxo"), ("5s", "cinco"), ("oee", "medidor"), ("smed", "cronometro"), ("setup", "cronometro"),
    ("comunica", "conversa"), ("conformidade", "prancheta"), ("intelig", "brilho"), ("dados", "dispersao"),
]
PADRAO = {"ti": "chip", "engenharia": "engrenagem", "internacional": "globo", "outros": "brilho"}


def icone_de(c):
    t = f'{c.get("titulo", "")} {c.get("curto", "")}'.lower()
    for chave, ic in REGRAS:
        if chave in t:
            return ic
    return PADRAO.get(grupo_de(c) if grupo_de(c) in PADRAO else "outros", "brilho")


def carga(c):
    if c.get("carga"):
        return str(c["carga"])
    return f'{c["horas"]} HORAS' if c.get("horas") and int(c["horas"]) > 1 else (f'{c["horas"]} HORA' if c.get("horas") else "")


MESES = ["jan.", "fev.", "mar.", "abr.", "mai.", "jun.", "jul.", "ago.", "set.", "out.", "nov.", "dez."]
CURTO_GRUPO = {"ti": "TI", "engenharia": "Engenharia", "internacional": "Internacional", "outros": "Outros"}
SLOT, FADE = 3.2, .35


def quando(c):
    d = str(c.get("data") or "")
    m = re.match(r"(\d{4})-(\d{2})", d)
    return f"{MESES[int(m.group(2)) - 1]} {m.group(1)}" if m else (d or "—")


def horas_txt(c):
    return carga(c).lower().replace("horas", "h").replace("hora", "h") or "—"


def janela(i, n, T, f):
    """opacidade 1 só no slot i (com transição f)."""
    a, b = i / n, (i + 1) / n
    rep = f'dur="{T}s" repeatCount="indefinite"'
    if i == 0:
        return f'<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;{b - f:.4f};{b:.4f};{1 - f:.4f};1" {rep}/>'
    return (f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="0;{a - f:.4f};{a:.4f};{b - f:.4f};{b:.4f};1" {rep}/>')


def glifo(c, x, y, tam, cor, uid, larg=1.6):
    k = tam / 24
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.3f})" fill="none" stroke="url(#g{uid})" '
            f'stroke-width="{larg}" stroke-linecap="round" stroke-linejoin="round">{ICONES[icone_de(c)]}</g>')


def vitrine_svg(certs):
    """todos os certificados numa grade; um acende por vez e o card ao lado mostra os detalhes."""
    e = html.escape
    n = len(certs)
    T = SLOT * n
    f = FADE / T
    cols, tile, gap = 6, 78, 14
    rows = -(-n // cols)
    gw, gh = cols * tile + (cols - 1) * gap, rows * tile + (rows - 1) * gap
    W = 1200
    kh = 356
    H = max(kh + 120, gh + 200)
    gx, gy = 70, (H - gh) / 2 + 20
    kx, ky, kw = 680, (H - kh) / 2 + 20, 480
    total_h = sum(int(c.get("horas") or 0) for c in certs)
    maxh = max([peso(c) for c in certs] or [1]) or 1
    cores = [inst_info(c)[1] for c in certs]
    rep = f'dur="{T}s" repeatCount="indefinite"'

    d = ['<defs>',
         '<radialGradient id="fundo" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
         f'gradientTransform="translate({gx + gw / 2} {gy + gh / 2}) scale(460 330)"><stop offset="0" stop-color="#1d4f8f" '
         'stop-opacity=".30"/><stop offset="1" stop-color="#1d4f8f" stop-opacity="0"/></radialGradient>',
         '<linearGradient id="tile" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#18283e"/>'
         '<stop offset="1" stop-color="#070d18"/></linearGradient>',
         '<filter id="bl" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="9"/></filter>',
         f'<clipPath id="pn"><rect width="{W}" height="{H}" rx="24"/></clipPath>']
    for i, cor in enumerate(cores):
        d.append(f'<linearGradient id="g{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff"/>'
                 f'<stop offset=".5" stop-color="{cor}"/><stop offset="1" stop-color="{cor}"/></linearGradient>')
    d.append('</defs>')

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="{SANS}" role="img" aria-label="{n} certificações, {total_h} horas">'] + d
    o.append(f'<g clip-path="url(#pn)"><rect width="{W}" height="{H}" fill="#04070d"/>'
             f'<rect width="{W}" height="{H}" fill="url(#fundo)"/></g>'
             f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="23" fill="none" stroke="#5ee7f9" '
             f'stroke-opacity=".16" stroke-width="2"/>')
    # cabeçalho
    o.append(f'<text x="{gx - 10}" y="64" font-size="30" font-weight="300" fill="#f3f7fc" letter-spacing="-.5">'
             f'{n} certificações, <tspan fill="#7ab2ff" font-style="italic" font-weight="500">{total_h} horas de estudo.</tspan></text>')

    # moldura em movimento em volta da grade
    mx, my, mw, mh = gx - 28, gy - 28, gw + 56, gh + 56
    borda = (f"M{mx + 26} {my} H{mx + mw - 26} A26 26 0 0 1 {mx + mw} {my + 26} V{my + mh - 26} "
             f"A26 26 0 0 1 {mx + mw - 26} {my + mh} H{mx + 26} A26 26 0 0 1 {mx} {my + mh - 26} V{my + 26} "
             f"A26 26 0 0 1 {mx + 26} {my} Z")
    o.append(f'<path d="{borda}" fill="none" stroke="#9fc3f0" stroke-opacity=".16" stroke-width="5" stroke-dasharray="3 20">'
             f'<animate attributeName="stroke-dashoffset" values="0;-230" dur="12s" repeatCount="indefinite"/></path>')
    for k, cor in enumerate(("#7ab2ff", "#5ee7f9")):
        o.append(f'<circle r="{4.5 - k}" fill="{cor}"><animateMotion path="{borda}" dur="{14 + k * 5}s" '
                 f'begin="-{k * 7}s" repeatCount="indefinite"/></circle>')

    # grade de ícones
    centros = []
    for i, c in enumerate(certs):
        cor = cores[i]
        x = gx + (i % cols) * (tile + gap)
        y = gy + (i // cols) * (tile + gap)
        cx, cy = x + tile / 2, y + tile / 2
        centros.append((cx, cy))
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{tile * .62}" fill="{cor}" fill-opacity=".5" filter="url(#bl)" '
                 f'opacity="{1 if i == 0 else 0}">{janela(i, n, T, f)}</circle>')
        o.append(f'<rect x="{x}" y="{y}" width="{tile}" height="{tile}" rx="20" fill="url(#tile)" '
                 f'stroke="{cor}" stroke-opacity=".35" stroke-width="1.3"/>')
        o.append(f'<rect x="{x - 3}" y="{y - 3}" width="{tile + 6}" height="{tile + 6}" rx="22" fill="none" '
                 f'stroke="{cor}" stroke-width="2.5" opacity="{1 if i == 0 else 0}">{janela(i, n, T, f)}</rect>')
        o.append(glifo(c, x + tile * .21, y + tile * .21, tile * .58, cor, i))
    # brilho que salta de um ícone para o próximo
    kt = ";".join(f"{k / n:.4f}" for k in range(n)) + ";1"
    xs = ";".join(f"{cx:.0f}" for cx, _ in centros) + f";{centros[0][0]:.0f}"
    ys = ";".join(f"{cy:.0f}" for _, cy in centros) + f";{centros[0][1]:.0f}"
    o.append(f'<circle r="3.5" fill="#fff" opacity=".9"><animate attributeName="cx" values="{xs}" keyTimes="{kt}" {rep} '
             f'calcMode="spline" keySplines="{";".join([".6 0 .2 1"] * n)}"/><animate attributeName="cy" values="{ys}" '
             f'keyTimes="{kt}" {rep} calcMode="spline" keySplines="{";".join([".6 0 .2 1"] * n)}"/></circle>')

    # card de informações
    o.append(f'<rect x="{kx}" y="{ky}" width="{kw}" height="{kh}" rx="22" fill="#070d18" stroke="#9fc3f0" '
             f'stroke-opacity=".16" stroke-width="1.5"/>')
    px = kx + 32
    for i, c in enumerate(certs):
        cor = cores[i]
        gid = grupo_de(c) if grupo_de(c) in CURTO_GRUPO else "outros"
        g = [f'<g opacity="{1 if i == 0 else 0}">{janela(i, n, T, f)}',
             f'<rect x="{kx + 50}" y="{ky}" width="{kw - 100}" height="2" fill="{cor}"/>',
             f'<text x="{px}" y="{ky + 44}" font-family="{MONO}" font-size="13" fill="#7d8ea6">{i + 1:02d} / {n:02d}</text>']
        chip = CURTO_GRUPO[gid]
        cw = len(chip) * 7.9 + 26
        g.append(f'<rect x="{kx + kw - 32 - cw:.0f}" y="{ky + 26}" width="{cw:.0f}" height="26" rx="13" fill="{cor}" '
                 f'fill-opacity=".12"/><text x="{kx + kw - 32 - cw / 2:.0f}" y="{ky + 44}" text-anchor="middle" '
                 f'font-family="{MONO}" font-size="13" fill="{cor}">{e(chip)}</text>')
        g.append(f'<rect x="{px}" y="{ky + 72}" width="58" height="58" rx="15" fill="{cor}" fill-opacity=".10" '
                 f'stroke="{cor}" stroke-opacity=".45"/>' + glifo(c, px + 13, ky + 85, 32, cor, i, 1.5))
        tl = textwrap.wrap(c.get("titulo", ""), 30)
        if len(tl) > 3:
            tl = tl[:3]
            tl[-1] = tl[-1][:28] + "…"
        y = ky + 96 - (len(tl) - 1) * 12
        for t in tl:
            g.append(f'<text x="{px + 76}" y="{y}" font-size="21" fill="#f3f7fc" letter-spacing="-.3">{e(t)}</text>')
            y += 26
        g.append(f'<text x="{px + 76}" y="{y - 2}" font-size="14" fill="#8fa6c4">{e(c.get("instituicao") or "")}</text>')
        y = max(y + 26, ky + 168)
        caixas = [("CARGA", horas_txt(c)), ("CONCLUSÃO", quando(c)),
                  ("VALIDAÇÃO", "online ✓" if c.get("link_validacao") else "PDF")]
        bw = (kw - 64 - 20) / 3
        for k, (rot, val) in enumerate(caixas):
            bx = px + k * (bw + 10)
            g.append(f'<rect x="{bx:.0f}" y="{y}" width="{bw:.0f}" height="70" rx="12" fill="#0b1422" '
                     f'stroke="#9fc3f0" stroke-opacity=".12"/>'
                     f'<text x="{bx + 14:.0f}" y="{y + 26}" font-family="{MONO}" font-size="11" letter-spacing="1.5" '
                     f'fill="#7d8ea6">{rot}</text><text x="{bx + 14:.0f}" y="{y + 54}" font-size="20" font-weight="600" '
                     f'fill="{cor if k == 0 else "#eef4fb"}">{e(val)}</text>')
        y += 100
        frac = max(.03, peso(c) / maxh)
        bwid = kw - 64
        g.append(f'<text x="{px}" y="{y}" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="#7d8ea6">'
                 f'PESO NA FORMAÇÃO</text><rect x="{px}" y="{y + 12}" width="{bwid}" height="6" rx="3" fill="#fff" '
                 f'fill-opacity=".06"/><rect x="{px}" y="{y + 12}" width="{bwid * frac:.0f}" height="6" rx="3" fill="{cor}"/>')
        g.append('</g>')
        o.append("".join(g))
    # pontos de navegação
    ny = ky + kh - 40
    passo = min(14, (kw - 64 - 20) / max(n, 1))
    for i in range(n):
        o.append(f'<circle cx="{px + 4 + i * passo:.1f}" cy="{ny}" r="3" fill="#33445c"/>')
    for i, cor in enumerate(cores):
        o.append(f'<rect x="{px + i * passo - 2:.1f}" y="{ny - 4}" width="20" height="8" rx="4" fill="{cor}" '
                 f'opacity="{1 if i == 0 else 0}">{janela(i, n, T, f)}</rect>')
    o.append('</svg>')
    return "\n".join(o)


def peso(c):
    if c.get("horas"):
        return int(c["horas"])
    m = re.search(r"(\d+)\s*ECTS", str(c.get("carga", "")), re.I)
    return int(m.group(1)) * 27 if m else 0


def main():
    src = os.environ.get("CERTS_YML")
    text = open(src, encoding="utf-8").read() if src else urllib.request.urlopen(RAW, timeout=30).read().decode()
    certs = yaml.safe_load(text) or []
    certs.sort(key=lambda c: (-peso(c), str(c.get("data", ""))))
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        os.remove(os.path.join(OUT, f))
    n = len(certs)
    conhecidos = {g[0] for g in GRUPOS}
    grupos = list(GRUPOS) + [("outros", "OUTROS CURSOS", "#94a3b8",
                              '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>')]
    ordem = {g[0]: k for k, g in enumerate(grupos)}
    certs.sort(key=lambda c: ordem.get(grupo_de(c) if grupo_de(c) in conhecidos else "outros", 99))
    open(os.path.join(OUT, "vitrine.svg"), "w", encoding="utf-8").write(vitrine_svg(certs))
    links = []
    for gid, label, color, icone in grupos:
        items = [c for c in certs if (grupo_de(c) if grupo_de(c) in conhecidos else "outros") == gid]
        if not items:
            continue
        links.append(f"<b>{NOME[gid]}</b><br/>")
        for c in items:
            pdf = f'{REPO}/blob/main/{c["arquivo"]}'.replace(" ", "%20")
            extra = f' · <a href="{html.escape(c["link_validacao"])}">validar</a>' if c.get("link_validacao") else ""
            links.append(f'<sub><a href="{pdf}">{html.escape(c.get("titulo", ""))}</a> — '
                         f'{html.escape(c.get("instituicao") or "")}{extra}</sub><br/>')
        links.append("<br/>")
    block = ("<!-- CERTS:START -->\n<a name=\"certificacoes\"><img src=\"./assets/titulos/certificacoes.svg\" width=\"100%\" alt=\"Certificações\"/></a>\n\n<div align=\"center\">\n\n"
             f'<a href="{REPO}"><img src="./assets/selos/vitrine.svg" width="100%" alt="{n} certificações: '
             + html.escape(", ".join(c.get("curto") or c.get("titulo", "") for c in certs)) + '"/></a>\n\n'
             "<details>\n<summary><b>📂 Abrir um certificado</b></summary>\n<br/>\n\n"
             + "\n".join(links) +
             "\n</details>\n\n</div>\n<!-- CERTS:END -->")
    readme = os.path.join(ROOT, "README.md")
    md = open(readme, encoding="utf-8").read()
    md = re.sub(r"<!-- CERTS:START -->.*?<!-- CERTS:END -->", lambda m: block, md, flags=re.S)
    open(readme, "w", encoding="utf-8").write(md)
    print(n, "selos")


if __name__ == "__main__":
    main()
