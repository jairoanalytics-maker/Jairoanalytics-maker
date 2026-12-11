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
PALETA = ["#5ee7f9", "#34d399", "#f472b6", "#a3e635", "#fb923c", "#60a5fa", "#c084fc"]

W, H = 440, 222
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


def _pill(x, y, w, h, texto, cor, modo, seta):
    fill, stroke, tc, so = {"cheio": (cor, cor, "#0b0f15", 1), "contorno": ("none", cor, cor, .55),
                            "off": ("#0c131d", "#1f2b3a", "#5d7f98", 1)}[modo]
    tw = {"Ver projeto": 92, "Código": 54, "Sem demo": 74}.get(texto, len(texto) * 8.8)
    iw = 0 if seta is None else 20
    tx, cy = x + w / 2 - (tw + iw) / 2, y + h / 2
    ix = tx + tw + 8
    s = (f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h - 2}" rx="{h / 2 - 1}" fill="{fill}" '
         f'stroke="{stroke}" stroke-opacity="{so}" stroke-width="1.6"/>'
         f'<text x="{tx:.1f}" y="{cy + 5.5:.1f}" font-size="16" font-weight="700" fill="{tc}">{esc(texto)}</text>')
    if seta == "ext":
        s += (f'<path d="M{ix + 2} {cy + 5} L{ix + 10} {cy - 3} M{ix + 4} {cy - 4} H{ix + 11} V{cy + 3}" '
              f'stroke="{tc}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    elif seta == "code":
        s += (f'<path d="M{ix + 4} {cy - 5} L{ix} {cy} L{ix + 4} {cy + 5} M{ix + 10} {cy - 5} L{ix + 14} {cy} '
              f'L{ix + 10} {cy + 5}" stroke="{tc}" stroke-width="2" fill="none" stroke-linecap="round" '
              f'stroke-linejoin="round"/>')
    return s


def card(p, metade):
    """SVG de uma metade ('esq' ou 'dir') do card do projeto p (dict vindo de projetos.listar())."""
    chave = p["repo"].lower()
    cor = _cor(chave)
    nome = _corta(_nome(p, chave), 21)
    tipo = _corta(TIPOS.get(chave) or p.get("rotulo") or "PROJETO", 26).upper()
    desc = DESCRICOES.get(chave) or re.sub(r"\s+", " ", p.get("descricao") or "Projeto em desenvolvimento.").strip()
    linhas = textwrap.wrap(desc, 44)
    if len(linhas) > 2:
        linhas = linhas[:1] + [_corta(" ".join(linhas[1:]), 44)]
    vx = 0 if metade == "esq" else W // 2
    tam = 31 if len(nome) <= 13 else 26 if len(nome) <= 17 else 22
    esq = (_pill(22, 166, 192, 36, "Ver projeto", cor, "cheio", "ext") if p.get("ao_vivo")
           else _pill(22, 166, 192, 36, "Sem demo", cor, "off", None))
    corpo = "".join(f'<text x="22" y="{120 + i * 24}" font-size="17.5" fill="#9dbbd0">{esc(t)}</text>'
                    for i, t in enumerate(linhas))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W // 2}" height="{H}" viewBox="{vx} 0 {W // 2} {H}" font-family="{SANS}" role="img" aria-label="{esc(nome)}">
<defs>
 <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1420"/><stop offset="1" stop-color="#05080e"/></linearGradient>
 <radialGradient id="gl" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(40 30) scale(420 220)">
  <stop offset="0" stop-color="{cor}" stop-opacity=".13"/><stop offset="1" stop-color="{cor}" stop-opacity="0"/></radialGradient>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="url(#bg)"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="url(#gl)" stroke="#5ee7f9" stroke-opacity=".16" stroke-width="2"/>
{_icone(chave, cor)}
<text x="98" y="45" font-size="13" font-weight="700" letter-spacing="2.4" fill="#8fb3cc">{esc(tipo)}</text>
<text x="97" y="78" font-size="{tam}" font-weight="800" fill="{cor}" letter-spacing="-.3">{esc(nome)}</text>
{corpo}
{esq}
{_pill(226, 166, 192, 36, "Código", cor, "contorno", "code")}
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
    linhas += ["</p>", "", '<p align="center"><sub>Lado esquerdo do card abre o projeto · lado direito abre o código</sub></p>',
               "<!-- PROJETOS:END -->"]
    return "\n".join(linhas)
