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
    "blackblet": "Black Belt",
}
TIPOS = {
    "dashboard_porsche_sale": "DASHBOARD · VENDAS",
    "painel-trafego": "VISÃO COMPUTACIONAL",
    "guia-ia": "GUIA DE IA",
    "optimizar": "SITE INSTITUCIONAL",
    "jaironatanael": "PORTFÓLIO",
    "blackblet": "LEAN SIX SIGMA · DMAIC",
}
DESCRICOES = {
    "dashboard_porsche_sale": "Painel de vendas em D3.js criado com agentes de IA.",
    "painel-trafego": "Contagem e velocidade de veículos por visão computacional.",
    "guia-ia": "Mais de 1000 ferramentas de IA organizadas por categoria.",
    "optimizar": "Site bilíngue de consultoria estratégica e de conselho.",
    "jaironatanael": "Currículo, carta de apresentação e projetos com dashboards.",
    "blackblet": "Manutenção de 35 empilhadeiras: disponibilidade de 96,1% para 98% com DMAIC.",
}
CORES = {
    "dashboard_porsche_sale": "#ff6b6b",
    "painel-trafego": "#ffb547",
    "guia-ia": "#b48cff",
    "optimizar": "#e6c26a",
    "jaironatanael": "#6ea8ff",
    "blackblet": "#34d399",
}
CODIGOS = {  # rótulo em fonte de terminal no alto do card, como no site (eng.producao .lean)
    "dashboard_porsche_sale": ("analytics.vendas", ".d3"),
    "painel-trafego": ("visao.computacional", ".cv"),
    "guia-ia": ("guia.ia", ".tools"),
    "optimizar": ("site.institucional", ".web"),
    "jaironatanael": ("portfolio.cv", ".web"),
    "blackblet": ("black.belt", ".dmaic"),
}
ETIQUETAS = {
    "dashboard_porsche_sale": ["D3.js", "JavaScript", "Agentes IA"],
    "painel-trafego": ["Visão comp.", "Rastreio", "JavaScript"],
    "guia-ia": ["1000+ IAs", "Curadoria", "HTML"],
    "optimizar": ["PT · EN", "Estratégia", "HTML"],
    "jaironatanael": ["Dashboards", "Carta", "HTML"],
    "blackblet": ["DMAIC", "Power BI", "HTML"],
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


# ------------------------------------------------------------------ mural
# Os cards e o cabeçalho formam UM painel só (o "mural"). O desenho é feito inteiro em coordenadas do mural
# e cortado em peças (viewBox) de 1/6 da largura; no README as peças flutuam lado a lado (align="left"),
# sem espaço entre elas, então o fundo fica contínuo e cada metade de card continua com o seu link.
MW, CAB, LIN, ROD, GUT = 1410, 196, 298, 28, 15      # largura, cabeçalho, linha de cards, rodapé, margem
PECA = MW // 6                                        # 235 = meia célula (metade de um card + margem)


def _corpo_card(p, uid):
    """conteúdo do card (sem o <svg> de fora), com ids próprios para conviver com os outros no mural."""
    s = card(p, "esq")
    s = s[s.index(">", s.index("<svg")) + 1:s.rindex("</svg>")]
    for i in ("bg", "gl", "claro", "bp"):
        s = s.replace(f'id="{i}"', f'id="{uid}{i}"').replace(f"url(#{i})", f"url(#{uid}{i})")
    return s


def _fundo(alt):
    """fundo contínuo do mural, em coordenadas do mural (cada peça mostra só o seu pedaço)."""
    return (f'<defs><radialGradient id="mg" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
            f'gradientTransform="translate({MW * .55:.0f} {alt * .35:.0f}) scale({MW * .55:.0f} {alt * .7:.0f})">'
            '<stop offset="0" stop-color="#1d4f8f" stop-opacity=".30"/><stop offset="1" stop-color="#1d4f8f" '
            f'stop-opacity="0"/></radialGradient></defs>'
            f'<rect width="{MW}" height="{alt}" rx="24" fill="#04070d"/>'
            f'<rect width="{MW}" height="{alt}" rx="24" fill="url(#mg)"/>'
            + _grade(alt) +
            f'<rect x="1" y="1" width="{MW - 2}" height="{alt - 2}" rx="23" fill="none" stroke="#7ab2ff" '
            f'stroke-opacity=".16" stroke-width="2"/>')


def _grade(alt):
    """grade fina como a do site, alinhada com as emendas das peças (assim as emendas somem no desenho)."""
    xs = [k * PECA / 2 for k in range(1, 12)]
    ys = [CAB] + [CAB + k * LIN / 2 for k in range(1, 2 * ((alt - CAB - ROD) // LIN) + 1)]
    d = "".join(f"M{x:.1f} 0V{alt}" for x in xs) + "".join(f"M0 {y:.1f}H{MW}" for y in ys)
    return f'<path d="{d}" stroke="#9fc3f0" stroke-opacity=".06" stroke-width="1"/>'


def _peca(x, y, w, h, alt, conteudo="", rotulo=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x} {y} {w} {h}" '
            f'font-family="{SANS}" role="img" aria-label="{esc(rotulo)}">{_fundo(alt)}{conteudo}</svg>\n')


def _linhas(projetos):
    """[(linha, [(projeto ou None, peça)])]: cada card ocupa 2 peças; sobras viram peças vazias nas bordas."""
    out = []
    for r in range(0, len(projetos), 3):
        grupo = projetos[r:r + 3]
        vazio = 3 - len(grupo)
        pecas = [None] * vazio + [q for q in grupo for _ in (0, 1)] + [None] * vazio
        out.append((r // 3, pecas))
    return out


def salvar(projetos, pasta):
    from paineis import cabecalho                      # mesmo cabeçalho dos outros painéis
    linhas = _linhas(projetos)
    alt = CAB + len(linhas) * LIN + ROD
    for f in os.listdir(pasta):                       # tira peças/metades antigas
        if f.startswith("mural-") or f.endswith(("-esq.svg", "-dir.svg")):
            os.remove(os.path.join(pasta, f))
    cab = cabecalho("// projetos recentes", "Feitos agora,", "no ar e evoluindo.",
                    "Lado esquerdo do card abre o projeto · lado direito abre o código.", y=40)
    with open(os.path.join(pasta, "mural-cabecalho.svg"), "w") as fh:
        fh.write(_peca(0, 0, MW, CAB, alt, cab, "Projetos recentes: feitos agora, no ar e evoluindo."))
    for r, pecas in linhas:
        y = CAB + r * LIN
        vistos = {}
        for c, q in enumerate(pecas):
            x = c * PECA
            conteudo, rot = "", ""
            if q is not None:
                k = q["repo"]
                if k not in vistos:
                    vistos[k] = x                     # x da primeira metade
                x0 = vistos[k]
                uid = re.sub(r"[^a-z0-9]", "", k.lower())[:12]
                conteudo = f'<g transform="translate({x0 + GUT} {y + GUT})">{_corpo_card(q, uid)}</g>'
                rot = _nome(q, k.lower())
            with open(os.path.join(pasta, f"mural-{r}-{c}.svg"), "w") as fh:
                fh.write(_peca(x, y, PECA, LIN, alt, conteudo, rot))
    with open(os.path.join(pasta, "mural-rodape.svg"), "w") as fh:
        fh.write(_peca(0, alt - ROD, MW, ROD, alt))


def bloco(projetos, owner):
    """README: as peças ficam em linha, coladas (sem espaços entre as tags) e alinhadas ao topo (align="top"),
    o que tira o vão que a linha de texto deixa embaixo de cada imagem. Não usar align="left": o GitHub põe
    20px de espaço à direita dessas imagens e o mural se desmonta. Cada metade de card tem o seu link."""
    pct = "16.66%"
    img = lambda src, w, alt: f'<img src="{src}" width="{w}" align="top" alt="{alt}"/>'
    partes = [img("./assets/projetos/mural-cabecalho.svg", "99.96%",
                  "Projetos recentes: feitos agora, no ar e evoluindo."), "<br/>"]
    for r, pecas in _linhas(projetos):
        vistos = set()
        for c, q in enumerate(pecas):
            src = f"./assets/projetos/mural-{r}-{c}.svg"
            if q is None:
                partes.append(img(src, pct, ""))
                continue
            nome = esc(_nome(q, q["repo"].lower()))
            codigo = f"https://github.com/{owner}/{q['repo']}"
            if q["repo"] not in vistos:
                vistos.add(q["repo"])
                href, alt = (q["link"] if q.get("ao_vivo") else codigo), f"{nome} — ver projeto"
            else:
                href, alt = codigo, f"{nome} — código"
            partes.append(f'<a href="{href}">{img(src, pct, alt)}</a>')
        partes.append("<br/>")
    partes.append(img("./assets/projetos/mural-rodape.svg", "99.96%", ""))
    # tudo numa linha só: quebras de linha viram espaços e afastam as peças
    return "\n".join(["<!-- PROJETOS:START -->", '<p align="center">', "".join(partes), "</p>", "<!-- PROJETOS:END -->"])
