"""Cards compactos de 'Projetos em destaque' (3 por linha, ícone próprio por projeto).

Cada card é salvo em DUAS metades (assets/projetos/<arquivo>-esq.svg e -dir.svg) porque o GitHub
não permite dois links numa imagem só: a metade esquerda abre o site, a direita abre o código.
Lado a lado no README, as metades formam um card único.

Para personalizar um projeto, edite os dicionários abaixo usando o nome do repositório em minúsculas.
Ícones ficam em .github/scripts/icones/<repo-em-minusculas>.svg (viewBox 0 0 120 120).
Projeto novo sem ícone ganha um ícone automático com as iniciais.
"""
import hashlib
import html
import os
import re
import textwrap

ICONES = os.path.join(os.path.dirname(__file__), "icones")
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, Arial, sans-serif"
POR_LINHA = 3

NOMES = {
    "dashboard_porsche_sale": "Porsche Sales",
    "painel-trafego": "Painel de Tráfego",
    "guia-ia": "Jairo.AI",
    "optimizar": "OPTIMIZAR",
    "jaironatanael": "Portfólio",
}
TIPOS = {
    "dashboard_porsche_sale": "DASHBOARD · VENDAS",
    "painel-trafego": "VISÃO COMPUTACIONAL",
    "guia-ia": "GUIA DE IA",
    "optimizar": "SITE INSTITUCIONAL",
    "jaironatanael": "PORTFÓLIO",
}
DESCRICOES = {
    "dashboard_porsche_sale": "Painel de vendas em D3.js criado com agentes de IA.",
    "painel-trafego": "Contagem e velocidade de veículos por visão computacional.",
    "guia-ia": "Mais de 1000 ferramentas de IA organizadas por categoria.",
    "optimizar": "Site bilíngue de consultoria estratégica e de conselho.",
    "jaironatanael": "Currículo, carta de apresentação e projetos com dashboards.",
}
CORES = {
    "dashboard_porsche_sale": "#ff6b6b",
    "painel-trafego": "#ffb547",
    "guia-ia": "#b48cff",
    "optimizar": "#e6c26a",
    "jaironatanael": "#6ea8ff",
}
CODIGOS = {  # rótulo em fonte de terminal no alto do card, como no site (eng.producao .lean)
    "dashboard_porsche_sale": ("analytics.vendas", ".d3"),
    "painel-trafego": ("visao.computacional", ".cv"),
    "guia-ia": ("guia.ia", ".tools"),
    "optimizar": ("site.institucional", ".web"),
    "jaironatanael": ("portfolio.cv", ".web"),
}
ETIQUETAS = {
    "dashboard_porsche_sale": ["D3.js", "JavaScript", "Agentes IA"],
    "painel-trafego": ["Visão comp.", "Rastreio", "JavaScript"],
    "guia-ia": ["1000+ IAs", "Curadoria", "HTML"],
    "optimizar": ["PT · EN", "Estratégia", "HTML"],
    "jaironatanael": ["Dashboards", "Carta", "HTML"],
}
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
PALETA = ["#7ab2ff", "#34d399", "#f472b6", "#a3e635", "#fb923c", "#60a5fa", "#c084fc"]

W, H = 440, 268
esc = html.escape


def _cor(chave):
    return CORES.get(chave) or PALETA[int(hashlib.md5(chave.encode()).hexdigest(), 16) % len(PALETA)]


def _nome(p, chave):
    if chave in NOMES:
        return NOMES[chave]
    n = re.sub(r"[_\-]+", " ", p["repo"]).strip()
    return n if any(c.isupper() for c in n[1:]) else n.title()


def _corta(txt, n):
    return txt if len(txt) <= n else txt[: n - 1].rstrip() + "…"


def _icone_padrao(chave, cor):
    ini = "".join(w[0] for w in re.split(r"[_\-\s]+", chave) if w)[:2].upper() or "?"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">
<defs><linearGradient id="d-{chave}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#14243a"/><stop offset="1" stop-color="#05080e"/></linearGradient></defs>
<rect width="120" height="120" rx="28" fill="url(#d-{chave})"/>
<rect x="1" y="1" width="118" height="118" rx="27" fill="none" stroke="{cor}" stroke-opacity=".4" stroke-width="2"/>
<text x="60" y="74" text-anchor="middle" font-family="{SANS}" font-size="42" font-weight="800" fill="{cor}">{esc(ini)}</text>
<circle cx="94" cy="26" r="4" fill="{cor}"/>
</svg>'''


def _icone(chave, cor):
    path = os.path.join(ICONES, f"{chave}.svg")
    src = open(path).read() if os.path.exists(path) else _icone_padrao(chave, cor)
    src = src[src.index("<svg"):]
    return src.replace("<svg", '<svg x="22" y="22" width="60" height="60"', 1)


def _primario(x, y, w, h, texto, cor):
    """pílula clara com a seta num círculo escuro que 'cutuca', e um brilho passando (botão do site)."""
    r = h / 2
    cx = x + w - r
    k = .364 * (y + r)
    return (f'<clipPath id="bp"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#claro)"/>'
            # skewX empurra a faixa para a esquerda conforme a altura: compensa com k
            f'<g clip-path="url(#bp)"><rect x="{x - 60 + k:.0f}" y="{y}" width="40" height="{h}" fill="{cor}" fill-opacity=".35" transform="skewX(-20)">'
            f'<animate attributeName="x" values="{x - 60 + k:.0f};{x + w + 40 + k:.0f};{x + w + 40 + k:.0f}" '
            f'keyTimes="0;.3;1" dur="5s" repeatCount="indefinite"/></rect></g>'
            f'<text x="{x + 20}" y="{y + h / 2 + 5.5}" font-size="15.5" font-weight="600" fill="#0b1422">{esc(texto)}</text>'
            f'<circle cx="{cx - 2}" cy="{y + r}" r="{r - 5}" fill="#0b1422"/>'
            f'<g><path d="M{cx - 6} {y + r + 4} L{cx + 2} {y + r - 4} M{cx - 4} {y + r - 4} H{cx + 2} V{y + r + 2}" '
            f'stroke="#f3f7fc" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;2 -2;0 0;0 0" '
            f'keyTimes="0;.12;.24;1" dur="3.2s" repeatCount="indefinite"/></g>')


def _secundario(x, y, w, h, texto, cor, ativo=True):
    """pílula escura com borda fina; ícone de código na cor do projeto."""
    r = h / 2
    tc = "#e6eef8" if ativo else "#5d7390"
    tw = len(texto) * 8.6
    tx = x + w / 2 - (tw + 22) / 2
    ic = (f'<path d="M{tx + 4} {y + r - 5} L{tx} {y + r} L{tx + 4} {y + r + 5} M{tx + 10} {y + r - 5} L{tx + 14} '
          f'{y + r} L{tx + 10} {y + r + 5}" stroke="{cor if ativo else tc}" stroke-width="2" fill="none" '
          f'stroke-linecap="round" stroke-linejoin="round"/>')
    return (f'<rect x="{x + .7}" y="{y + .7}" width="{w - 1.4}" height="{h - 1.4}" rx="{r}" fill="#0b1422" '
            f'stroke="#9fc3f0" stroke-opacity=".28" stroke-width="1.4"/>{ic}'
            f'<text x="{tx + 22}" y="{y + r + 5.5}" font-size="15.5" font-weight="600" fill="{tc}">{esc(texto)}</text>')


def card(p, metade):
    """SVG de uma metade ('esq' ou 'dir') do card do projeto p (dict vindo de projetos.listar())."""
    chave = p["repo"].lower()
    cor = _cor(chave)
    nome = _corta(_nome(p, chave), 22)
    tipo = _corta(TIPOS.get(chave) or p.get("rotulo") or "PROJETO", 30).upper()
    cod, ext = CODIGOS.get(chave) or (re.sub(r"[^a-z0-9]+", ".", chave).strip("."),
                                      "." + ((p.get("techs") or ["dev"])[0].lower().split()[0][:6]))
    tags = ETIQUETAS.get(chave) or [str(t)[:12] for t in (p.get("techs") or [])[:3]]
    desc = DESCRICOES.get(chave) or re.sub(r"\s+", " ", p.get("descricao") or "Projeto em desenvolvimento.").strip()
    linhas = textwrap.wrap(desc, 46)
    if len(linhas) > 2:
        linhas = linhas[:1] + [_corta(" ".join(linhas[1:]), 46)]
    vx = 0 if metade == "esq" else W // 2
    tam = 24 if len(nome) <= 15 else 20
    corpo = "".join(f'<text x="24" y="{142 + i * 22}" font-size="15" fill="#9fb1c8">{esc(t)}</text>'
                    for i, t in enumerate(linhas))
    tx, chips = 24, ""
    for t in tags:
        tw = len(t) * 7.3 + 18
        chips += (f'<rect x="{tx:.0f}" y="186" width="{tw:.0f}" height="24" rx="7" fill="none" stroke="{cor}" '
                  f'stroke-opacity=".35"/><text x="{tx + tw / 2:.0f}" y="202" text-anchor="middle" font-family="{MONO}" '
                  f'font-size="12" fill="#d4deea">{esc(t)}</text>')
        tx += tw + 7
    esq = (_primario(24, 222, 190, 34, "Ver projeto", cor) if p.get("ao_vivo")
           else _secundario(24, 222, 190, 34, "Sem demo", cor, ativo=False))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W // 2}" height="{H}" viewBox="{vx} 0 {W // 2} {H}" font-family="{SANS}" role="img" aria-label="{esc(nome)}">
<defs>
 <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1626"/><stop offset="1" stop-color="#060c16"/></linearGradient>
 <radialGradient id="gl" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(60 70) scale(380 220)">
  <stop offset="0" stop-color="{cor}" stop-opacity=".10"/><stop offset="1" stop-color="{cor}" stop-opacity="0"/></radialGradient>
 <linearGradient id="claro" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#cfe2ff"/></linearGradient>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="url(#bg)"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="url(#gl)" stroke="#9fc3f0" stroke-opacity=".14" stroke-width="1.5"/>
<rect x="60" y="1" width="{W - 120}" height="2" fill="{cor}" opacity=".8"/>
<text x="24" y="36" font-family="{MONO}" font-size="13" font-weight="700" fill="{cor}">{esc(cod)}</text>
<text x="{W - 24}" y="36" text-anchor="end" font-family="{MONO}" font-size="13" fill="#5d7390">{esc(ext)}</text>
<g transform="translate(-0 30)">{_icone(chave, cor)}</g>
<text x="98" y="78" font-family="{MONO}" font-size="11" letter-spacing="2" fill="#7d8ea6">{esc(tipo)}</text>
<text x="97" y="106" font-size="{tam}" font-weight="400" fill="#f3f7fc" letter-spacing="-.4">{esc(nome)}</text>
{corpo}
{chips}
{esq}
{_secundario(226, 222, 190, 34, "Código", cor)}
</svg>
'''


def salvar(projetos, pasta):
    for p in projetos:
        for m in ("esq", "dir"):
            with open(os.path.join(pasta, f"{p['arquivo']}-{m}.svg"), "w") as fh:
                fh.write(card(p, m))


def bloco(projetos, owner):
    linhas = ["<!-- PROJETOS:START -->", '<p align="center">']
    for i in range(0, len(projetos), POR_LINHA):
        if i:
            linhas.append("<br/>")
        cards = []
        for p in projetos[i:i + POR_LINHA]:
            nome = esc(_nome(p, p["repo"].lower()))
            codigo = f"https://github.com/{owner}/{p['repo']}"
            site = p["link"] if p.get("ao_vivo") else codigo
            cards.append(
                f'<a href="{site}"><img src="./assets/projetos/{p["arquivo"]}-esq.svg" width="16%" '
                f'alt="{nome} — ver projeto"/></a>'
                f'<a href="{codigo}"><img src="./assets/projetos/{p["arquivo"]}-dir.svg" width="16%" '
                f'alt="{nome} — código"/></a>')
        linhas.append("\n&nbsp;\n".join(cards))
    linhas += ["</p>",
               "<!-- PROJETOS:END -->"]
    return "\n".join(linhas)
