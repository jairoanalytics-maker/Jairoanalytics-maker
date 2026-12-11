"""Selos de certificação no perfil.

Lê certificados.yml do repositório Certificacoes (público), desenha um selo por
certificado em assets/selos/ e reescreve a seção entre os marcadores
<!-- CERTS:START --> e <!-- CERTS:END --> do README.

Uso:  python .github/scripts/cert_badges.py            (baixa o YAML do GitHub)
      CERTS_YML=/caminho/certificados.yml python ...  (usa um arquivo local)
"""
import html, os, re, sys, textwrap, unicodedata, urllib.request

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hud_font import hud, hud_w  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "selos")
REPO = "https://github.com/jairoanalytics-maker/Certificacoes"
RAW = "https://raw.githubusercontent.com/jairoanalytics-maker/Certificacoes/main/certificados.yml"
SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
PER_ROW = 9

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


def grupo_svg(label, color, icone, count, delay):
    """faixa de subtítulo de cada grupo de selos."""
    W, H = 900, 50
    lp, lw = hud(label, 54, 17, 14, 0.5)
    chip = f"{count} CERTIFICADO" + ("S" if count != 1 else "")
    cw = hud_w(chip, 9, 0.6) + 26
    cx = W - cw - 4
    cp, _ = hud(chip, cx + 13, 19.5, 9, 0.6)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(label)}: {count}">
<defs>
  <linearGradient id="l" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{color}" stop-opacity=".9"/><stop offset=".7" stop-color="{color}" stop-opacity=".15"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>
  <radialGradient id="b" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{color}" stop-opacity=".35"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>
  <filter id="soft" x="-10%" y="-60%" width="120%" height="220%"><feGaussianBlur stdDeviation="1.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" dur="0.8s" fill="freeze"/>
<ellipse cx="22" cy="24" rx="30" ry="22" fill="url(#b)"/>
<rect x="5" y="7" width="34" height="34" rx="10" fill="#0a1626" stroke="{color}" stroke-opacity=".7"/>
<g transform="translate(12 14) scale(.8333)" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{icone}</g>
<g fill="none" stroke="#eef9ff" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" filter="url(#soft)">{"".join(lp)}</g>
<rect x="{cx}" y="11" width="{cw}" height="26" rx="13" fill="{color}" fill-opacity=".12" stroke="{color}" stroke-opacity=".6"/>
<g fill="none" stroke="{color}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">{"".join(cp)}</g>
<rect x="54" y="{H - 4}" width="{W - 58}" height="1.5" fill="url(#l)"/>
</g>
</svg>
'''
  # cor própria para alguns títulos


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


def quando(c):
    d = str(c.get("data") or "")
    m = re.match(r"(\d{4})-(\d{2})", d)
    return f"{MESES[int(m.group(2)) - 1]} {m.group(1)}" if m else d


def glifo_svg(c, x, y, tam, color, gid):
    """bloco de vidro com o ícone (versão pequena do selo)."""
    k = tam / 24 * .66
    off = tam * .17
    return (f'<rect x="{x}" y="{y}" width="{tam}" height="{tam}" rx="{tam * .27:.1f}" fill="url(#tile{gid})" '
            f'stroke="{color}" stroke-opacity=".55" stroke-width="1.2"/>'
            f'<circle cx="{x + tam / 2}" cy="{y + tam * .55}" r="{tam * .45}" fill="url(#aura{gid})"/>'
            f'<g transform="translate({x + off:.1f} {y + off:.1f}) scale({k:.3f})" fill="none" stroke="url(#gl{gid})" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONES[icone_de(c)]}</g>')


def defs(gid, color):
    return (f'<linearGradient id="tile{gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1a2c44"/>'
            f'<stop offset="1" stop-color="#070d18"/></linearGradient>'
            f'<radialGradient id="aura{gid}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{color}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="gl{gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff"/>'
            f'<stop offset=".5" stop-color="{color}"/><stop offset="1" stop-color="{color}"/></linearGradient>')


def linha_svg(c, i):
    """a linha clicável: ícone, nome, instituição e seta."""
    W, H = 880, 64
    short, color = inst_info(c)
    nome = html.escape(c.get("curto") or c.get("titulo", ""))
    hrs = carga(c).lower().replace("horas", "h").replace("hora", "h")
    cw = len(short) * 7.4 + 22
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{SANS}" role="img" aria-label="{nome}">
<defs>{defs("", color)}
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0f1a2a"/><stop offset="1" stop-color="#0a111d"/></linearGradient>
  <linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <clipPath id="c"><rect x="1" y="4" width="{W - 2}" height="{H - 8}" rx="16"/></clipPath>
</defs>
<rect x="1" y="4" width="{W - 2}" height="{H - 8}" rx="16" fill="url(#bg)" stroke="#9fc3f0" stroke-opacity=".14"/>
<g clip-path="url(#c)"><rect x="1" y="4" width="4" height="{H - 8}" fill="{color}" fill-opacity=".85"/>
  <rect x="-200" y="0" width="160" height="{H}" fill="url(#sh)" transform="skewX(-20)">
    <animate attributeName="x" values="-200;1100;1100" keyTimes="0;.18;1" dur="12s" begin="{1 + i * .35:.2f}s" repeatCount="indefinite"/></rect></g>
{glifo_svg(c, 22, 13, 38, color, "")}
<text x="76" y="38" font-size="17" font-weight="600" fill="#eef4fb">{nome}</text>
<rect x="{W - 150 - cw:.0f}" y="20" width="{cw:.0f}" height="24" rx="12" fill="{color}" fill-opacity=".12" stroke="{color}" stroke-opacity=".35"/>
<text x="{W - 150 - cw / 2:.0f}" y="36" text-anchor="middle" font-size="11" font-weight="700" letter-spacing="1.2" fill="{color}">{html.escape(short)}</text>
<text x="{W - 64}" y="37" text-anchor="end" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="13" fill="#7d8ea6">{html.escape(hrs)}</text>
<circle cx="{W - 34}" cy="32" r="13" fill="#ffffff" fill-opacity=".05" stroke="#9fc3f0" stroke-opacity=".2"/>
<path d="M{W - 37} 26.5 L{W - 31} 32 L{W - 37} 37.5" fill="none" stroke="#cfe0f5" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
'''


def detalhe_svg(c, maxh):
    """a caixinha que desce: título completo, instituição, data e barra de horas."""
    W = 880
    short, color = inst_info(c)
    titulo = c.get("titulo", "")
    linhas = textwrap.wrap(titulo, 70)[:2]
    h = peso(c)
    frac = max(.03, min(1, h / maxh)) if maxh else 0
    hrs = carga(c).lower().replace("horas", "h").replace("hora", "h") or "—"
    tl = "".join(f'<text x="34" y="{34 + k * 22}" font-size="16" font-weight="600" fill="#eef4fb">{html.escape(t)}</text>'
                 for k, t in enumerate(linhas))
    y = 34 + len(linhas) * 22
    bw = W - 68
    H = y + 46
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{SANS}" role="img" aria-label="{html.escape(titulo)}">
<rect x="14" y="0" width="{W - 28}" height="{H - 6}" rx="14" fill="#070d18" stroke="{color}" stroke-opacity=".35"/>
{tl}
<text x="34" y="{y + 4}" font-size="13" fill="#8fa6c4">{html.escape(c.get("instituicao") or "")}  ·  {html.escape(quando(c))}</text>
<rect x="34" y="{y + 20}" width="{bw}" height="6" rx="3" fill="#ffffff" fill-opacity=".06"/>
<rect x="34" y="{y + 20}" width="0" height="6" rx="3" fill="{color}">
  <animate attributeName="width" values="0;{bw * frac:.0f}" dur="1.2s" begin=".2s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".22 .8 .3 1"/></rect>
<text x="{W - 34}" y="{y + 4}" text-anchor="end" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="13" fill="{color}">{html.escape(hrs)}</text>
</svg>
'''


def item_html(c, s):
    """linha que abre e fecha (details): a linha desenhada; dentro, o detalhe e os links."""
    e = html.escape
    nome = e(c.get("curto") or c.get("titulo", ""))
    pdf = f'{REPO}/blob/main/{c["arquivo"]}'.replace(" ", "%20")
    links = [f'📄 <a href="{pdf}">Abrir certificado</a>']
    if c.get("link_validacao"):
        links.append(f'✅ <a href="{e(c["link_validacao"])}">Validar</a>')
    return (f'<details>\n<summary><img src="./assets/selos/linha-{s}.svg" width="94%" align="center" alt="{nome}"/></summary>\n'
            f'<img src="./assets/selos/detalhe-{s}.svg" width="94%" alt="{e(c.get("titulo", ""))}"/><br/>\n'
            f'<sub>{" &nbsp;·&nbsp; ".join(links)}</sub>\n</details>')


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
    partes, t = [], 0.1
    for gid, label, color, icone in grupos:
        items = [c for c in certs if (grupo_de(c) if grupo_de(c) in conhecidos else "outros") == gid]
        if not items:
            continue
        open(os.path.join(OUT, f"grupo-{gid}.svg"), "w", encoding="utf-8").write(grupo_svg(label, color, icone, len(items), t))
        itens = []
        maxh = max([peso(x) for x in certs] or [1])
        for i, c in enumerate(items):
            s = slug(c.get("curto") or c.get("titulo", "")) or f"cert-{gid}-{i}"
            open(os.path.join(OUT, f"linha-{s}.svg"), "w", encoding="utf-8").write(linha_svg(c, i))
            open(os.path.join(OUT, f"detalhe-{s}.svg"), "w", encoding="utf-8").write(detalhe_svg(c, maxh))
            itens.append(item_html(c, s))
        partes.append(f'<img src="./assets/selos/grupo-{gid}.svg" width="100%" alt="{NOME[gid]}"/>\n\n'
                      + "\n".join(itens))
        t += 0.45
    block = ("<!-- CERTS:START -->\n<a name=\"certificacoes\"><img src=\"./assets/titulos/certificacoes.svg\" width=\"100%\" alt=\"Certificações\"/></a>\n\n<div align=\"center\">\n\n"
             + "\n\n<br/>\n\n".join(partes) +
             f'\n\n<b>🗂️ <a href="{REPO}">Ver todas as {n} certificações</a></b><br/>\n'
             "<sub>Clique em um certificado para abrir os detalhes · clique de novo para fechar.</sub>\n\n</div>\n<!-- CERTS:END -->")
    readme = os.path.join(ROOT, "README.md")
    md = open(readme, encoding="utf-8").read()
    md = re.sub(r"<!-- CERTS:START -->.*?<!-- CERTS:END -->", lambda m: block, md, flags=re.S)
    open(readme, "w", encoding="utf-8").write(md)
    print(n, "selos")


if __name__ == "__main__":
    main()
