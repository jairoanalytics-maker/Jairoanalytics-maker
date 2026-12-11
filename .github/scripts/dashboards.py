"""Vitrine dos dashboards do portfólio (assets/dashboards/vitrine.svg).

Recria a seção "02 // projetos" do site jairoanalytics-maker.github.io/jaironatanael:
lista à esquerda e a prévia do painel à direita, trocando sozinha a cada poucos segundos.

As prévias são capturas do site em .github/scripts/dashboards/<arquivo>.jpg.
Para atualizar uma prévia, troque a imagem e rode:  python .github/scripts/dashboards.py
"""
import base64
import html
import os

AQUI = os.path.dirname(__file__)
OUT = os.path.join(AQUI, "..", "..", "assets", "dashboards")
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
esc = html.escape

PAINEIS = [  # (arquivo, título, código, cor, descrição em até 2 linhas)
    ("vendas", "Dashboard de Vendas", "vendas.receita", "#34d399",
     ["Faturamento contra a meta, ticket médio", "e funil por canal."]),
    ("estoque", "Dashboard de Estoque", "estoque.abc", "#f5a524",
     ["Estoque x ponto de pedido, cobertura,", "rupturas, giro e curva ABC."]),
    ("qualidade", "Dashboard de Qualidade", "qualidade.cep", "#a78bfa",
     ["Carta de controle (CEP), FPY, PPM", "e Pareto de defeitos."]),
    ("manutencao", "Dashboard de Manutenção", "manutencao.pcm", "#5b9cf0",
     ["MTBF, MTTR, disponibilidade, mapa de", "falhas e ordens de serviço ao vivo."]),
    ("marco", "Marco · projetos e paradas", "planejamento.app", "#6ea8ff",
     ["App para planejar paradas: cronograma,", "Gantt, kanban e orçamento."]),
]
SLOT = 4.5   # segundos por painel
FADE = .45


def jpg(nome):
    with open(os.path.join(AQUI, "dashboards", f"{nome}.jpg"), "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()


def moldura(W, H, modo):
    """pedaço de um painel único: 'topo' (cantos de cima arredondados), 'meio' (só laterais) ou 'base'."""
    y0 = 0 if modo == "topo" else -40
    y1 = H if modo == "base" else H + 40
    return (f'<defs><radialGradient id="gw{modo}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
            f'gradientTransform="translate(800 {H / 2:.0f}) scale(640 {max(H, 300)})"><stop offset="0" stop-color="#2f6fc0" '
            f'stop-opacity=".16"/><stop offset="1" stop-color="#2f6fc0" stop-opacity="0"/></radialGradient></defs>'
            f'<rect y="{y0}" width="{W}" height="{y1 - y0}" rx="24" fill="#04070d"/>'
            f'<rect y="{y0}" width="{W}" height="{y1 - y0}" rx="24" fill="url(#gw{modo})"/>'
            f'<rect x="1" y="{y0 + 1}" width="{W - 2}" height="{y1 - y0 - 2}" rx="23" fill="none" stroke="#7ab2ff" '
            f'stroke-opacity=".16" stroke-width="2"/>')


def cabecalho_painel():
    """topo do painel: '// projetos · Meus projetos, desenvolvidos durante minha jornada.'"""
    from paineis import cabecalho
    W, H = 1200, 176
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{SANS}" '
            f'role="img" aria-label="Meus projetos, desenvolvidos durante minha jornada.">' + moldura(W, H, "topo")
            + cabecalho("// projetos", "Meus projetos, desenvolvidos", "durante minha jornada.",
                        "Painéis de vendas, estoque, qualidade e manutenção, e um app de planejamento de paradas.")
            + '</svg>\n')


def vitrine():
    n = len(PAINEIS)
    T = SLOT * n
    W, H = 1200, 640
    lx, ly, lw, ih = 30, 46, 360, 104          # lista
    wx, wy, ww = 412, 46, 758                  # janela da prévia
    wh = round(ww * 585 / 856)
    f = FADE / T
    rep = f'dur="{T}s" repeatCount="indefinite"'

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="{SANS}" role="img" aria-label="Dashboards: Vendas, Estoque, Qualidade, Manutenção e Marco">',
         '<defs>',
         f'<clipPath id="jw"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="16"/></clipPath>',
         '</defs>', moldura(W, H, "meio")]

    # ---------- destaque que percorre a lista
    ys = [ly + i * ih for i in range(n)]
    kt, vy, vc = [], [], []
    for i in range(n):
        a = i / n
        kt += [a, a + f]
        vy += [ys[i - 1] if i else ys[-1], ys[i]]
        vc += [PAINEIS[i][3], PAINEIS[i][3]]
    kt[0], vy[0] = 0, ys[0]
    kt += [1 - f, 1]; vy += [ys[-1], ys[0]]; vc += [PAINEIS[-1][3], PAINEIS[0][3]]
    kts = ";".join(f"{k:.4f}" for k in kt)
    o.append(f'<g><rect x="{lx}" y="{ys[0]}" width="{lw}" height="{ih - 8}" rx="16" fill="#0b1422" '
             f'stroke="{PAINEIS[0][3]}" stroke-opacity=".55" stroke-width="1.5">'
             f'<animate attributeName="y" values="{";".join(map(str, vy))}" keyTimes="{kts}" {rep}/>'
             f'<animate attributeName="stroke" values="{";".join(vc)}" keyTimes="{kts}" {rep} calcMode="discrete"/></rect>'
             f'<rect x="{lx}" y="{ys[0] + 14}" width="3" height="{ih - 36}" rx="1.5" fill="{PAINEIS[0][3]}">'
             f'<animate attributeName="y" values="{";".join(str(v + 14) for v in vy)}" keyTimes="{kts}" {rep}/>'
             f'<animate attributeName="fill" values="{";".join(vc)}" keyTimes="{kts}" {rep} calcMode="discrete"/></rect></g>')

    # barra de progresso dentro do item ativo
    for i, (_, _, _, cor, _) in enumerate(PAINEIS):
        a, b = i / n, (i + 1) / n
        o.append(f'<rect x="{lx + 26}" y="{ys[i] + ih - 18}" width="0" height="2.5" rx="1.2" fill="{cor}">'
                 f'<animate attributeName="width" values="0;0;{lw - 52};0;0" keyTimes="0;{a:.4f};{b - .002:.4f};{b:.4f};1" '
                 f'{rep}/></rect>')

    # ---------- itens da lista
    for i, (_, titulo, cod, cor, _d) in enumerate(PAINEIS):
        y = ys[i]
        a, b = i / n, (i + 1) / n
        if i:
            on = (f'<animate attributeName="opacity" values=".4;.4;1;1;.4;.4" '
                  f'keyTimes="0;{a:.4f};{a + f:.4f};{b:.4f};{min(b + f, .9999):.4f};1" {rep}/>')
        else:
            on = (f'<animate attributeName="opacity" values="1;1;.4;.4;1" '
                  f'keyTimes="0;{b:.4f};{b + f:.4f};{1 - f:.4f};1" {rep}/>')
        o.append(f'<g opacity="{1 if not i else .4}">{on}'
                 f'<text x="{lx + 26}" y="{y + 32}" font-family="{MONO}" font-size="13" fill="{cor}">{i + 1:02d}</text>'
                 f'<text x="{lx + 56}" y="{y + 33}" font-size="19.5" fill="#f3f7fc">{esc(titulo)}</text>'
                 f'<text x="{lx + 56}" y="{y + 56}" font-family="{MONO}" font-size="13" fill="#7d8ea6">{esc(cod)}</text>'
                 '</g>')

    # descrição do painel ativo (abaixo da lista)
    dy = ly + n * ih + 4
    for i, (_, _, _, cor, desc) in enumerate(PAINEIS):
        a, b = i / n, (i + 1) / n
        if i:
            vis = (f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
                   f'keyTimes="0;{a:.4f};{a + f:.4f};{b - f:.4f};{b:.4f};1" {rep}/>')
        else:
            vis = (f'<animate attributeName="opacity" values="1;1;0;0;1" '
                   f'keyTimes="0;{b - f:.4f};{b:.4f};{1 - f:.4f};1" {rep}/>')
        o.append(f'<g opacity="{0 if i else 1}">{vis}'
                 + "".join(f'<text x="{lx + 6}" y="{dy + 22 + k * 22}" font-size="15.5" fill="#9fb1c8">{esc(t)}</text>'
                           for k, t in enumerate(desc))
                 + '</g>')

    # ---------- janela com as prévias
    o.append(f'<rect x="{wx - 1}" y="{wy - 1}" width="{ww + 2}" height="{wh + 2}" rx="17" fill="#0b1422"/>')
    o.append('<g clip-path="url(#jw)">')
    for i, (arq, titulo, *_r) in enumerate(PAINEIS):
        a, b = i / n, (i + 1) / n
        if i == 0:
            anim = ""
        elif i == n - 1:
            anim = (f'<animate attributeName="opacity" values="0;0;1;1;0" '
                    f'keyTimes="0;{a:.4f};{a + f:.4f};{1 - f:.4f};1" {rep}/>')
        else:
            anim = (f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
                    f'keyTimes="0;{a:.4f};{a + f:.4f};{b + f:.4f};{b + f + .001:.4f};1" {rep}/>')
        o.append(f'<image href="{jpg(arq)}" x="{wx}" y="{wy}" width="{ww}" height="{wh}" '
                 f'preserveAspectRatio="xMidYMid slice" opacity="{1 if i == 0 else 0}">{anim}</image>')
    o.append('</g>')
    o.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="16" fill="none" stroke="#9fc3f0" stroke-opacity=".18" stroke-width="1.5"/>')

    # rodapé
    fy = wy + wh + 40
    o.append(f'<text x="{wx}" y="{fy}" font-family="{MONO}" font-size="13" fill="#5d7390">'
             'projetos demonstrativos · dados de exemplo</text>')
    # botão no estilo do portfólio: pílula clara, seta num círculo escuro que "cutuca", brilho passando
    bw, bh = 252, 46
    bx, by = wx + ww - bw, fy - 31
    k = .364 * (by + bh / 2)          # compensa o deslocamento do skewX
    o.append(f'<defs><linearGradient id="bt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/>'
             f'<stop offset="1" stop-color="#cfe2ff"/></linearGradient><clipPath id="bc"><rect x="{bx}" y="{by}" '
             f'width="{bw}" height="{bh}" rx="{bh / 2}"/></clipPath></defs>'
             f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="{bh / 2}" fill="url(#bt)"/>'
             f'<g clip-path="url(#bc)"><rect x="{bx - 60 + k:.0f}" y="{by}" width="44" height="{bh}" fill="#7ab2ff" '
             f'fill-opacity=".35" transform="skewX(-20)"><animate attributeName="x" values="{bx - 60 + k:.0f};'
             f'{bx + bw + 40 + k:.0f};{bx + bw + 40 + k:.0f}" keyTimes="0;.28;1" dur="5s" repeatCount="indefinite"/></rect></g>'
             f'<text x="{bx + 24}" y="{by + 29}" font-size="16" font-weight="600" fill="#0b1422">Explorar no portfólio</text>'
             f'<circle cx="{bx + bw - 25}" cy="{by + bh / 2}" r="16" fill="#0b1422"/>'
             f'<g><path d="M{bx + bw - 30} {by + bh / 2 + 5} L{bx + bw - 20} {by + bh / 2 - 5} M{bx + bw - 28} '
             f'{by + bh / 2 - 5} H{bx + bw - 20} V{by + bh / 2 + 3}" stroke="#f3f7fc" stroke-width="2" fill="none" '
             f'stroke-linecap="round" stroke-linejoin="round"/><animateTransform attributeName="transform" '
             f'type="translate" values="0 0;2.5 -2.5;0 0;0 0" keyTimes="0;.12;.24;1" dur="3.2s" repeatCount="indefinite"/></g>')
    o.append('</svg>')
    return "\n".join(o)


# ------------------------------------------------------------------ botões de cada dashboard
SITE = "https://jairoanalytics-maker.github.io/jaironatanael/"
CODIGO = "https://github.com/jairoanalytics-maker/jaironatanael/blob/main/index.html"
ACOES = [  # (arquivo, nome curto, cor, link para abrir em tela cheia, trecho do código no site)
    ("vendas", "Vendas", "#34d399", SITE + "#vendas", CODIGO + "#L504-L511"),
    ("estoque", "Estoque", "#f5a524", SITE + "#estoque", CODIGO + "#L512-L518"),
    ("qualidade", "Qualidade", "#a78bfa", SITE + "#qualidade", CODIGO + "#L519-L526"),
    ("manutencao", "Manutenção", "#22d3ee", SITE + "#manutencao", CODIGO + "#L527-L533"),
    ("marco", "Marco", "#6ea8ff", SITE + "#marco", CODIGO + "#L1428"),
]
AW, AH = 1200, 128          # faixa inteira; cortada em 10 peças de 120 (2 por dashboard)


def _faixa_fundo():
    p = AW // 10
    grade = "".join(f"M{k * p} 0V{AH}" for k in range(1, 10))
    return moldura(AW, AH, "base") + f'<path d="{grade}" stroke="#9fc3f0" stroke-opacity=".05"/>'


def _janela(i, on="1", off="0"):
    """mesmo ciclo da vitrine: o bloco i acende enquanto o dashboard i está na tela."""
    n, f = len(PAINEIS), FADE / (SLOT * len(PAINEIS))
    a, b = i / n, (i + 1) / n
    rep = f'dur="{SLOT * n}s" repeatCount="indefinite"'
    if i == 0:
        return f'<animate attributeName="opacity" values="{on};{on};{off};{off};{on}" keyTimes="0;{b - f:.4f};{b:.4f};{1 - f:.4f};1" {rep}/>'
    return (f'<animate attributeName="opacity" values="{off};{off};{on};{on};{off};{off}" '
            f'keyTimes="0;{a:.4f};{a + f:.4f};{b - f:.4f};{b:.4f};1" {rep}/>')


def _acao(i, arq, nome, cor):
    """bloco de um dashboard: nome no alto e os botões Expandir (claro) e Código (escuro)."""
    x0 = i * 240
    cx = x0 + 120
    ic_exp = (f'<path d="M{x0 + 24} 90 v-6 h6 M{x0 + 24} 84 l6 6 M{x0 + 34} 98 h6 v-6 M{x0 + 40} 98 l-6 -6" '
              f'stroke="#0b1422" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    ic_cod = (f'<path d="M{x0 + 146} 86 l-5 5 5 5 M{x0 + 156} 86 l5 5 -5 5" stroke="{cor}" stroke-width="2" '
              f'fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    return (f'<circle cx="{x0 + 26}" cy="38" r="5" fill="{cor}"><animate attributeName="opacity" values="1;.35;1" '
            f'dur="2.4s" begin="{i * .3:.1f}s" repeatCount="indefinite"/></circle>'
            f'<text x="{x0 + 40}" y="43" font-size="16" font-weight="600" fill="#f3f7fc">{esc(nome)}</text>'
            f'<text x="{x0 + 220}" y="43" text-anchor="end" font-family="{MONO}" font-size="11" fill="#5d7390">'
            f'{i + 1:02d}</text>'
            # Expandir (metade esquerda)
            f'<rect x="{x0 + 10}" y="72" width="104" height="38" rx="19" fill="url(#claro)"/>{ic_exp}'
            f'<text x="{x0 + 48}" y="96" font-size="13" font-weight="600" fill="#0b1422">Expandir</text>'
            # Código (metade direita)
            f'<rect x="{x0 + 126.7}" y="72.7" width="102.6" height="36.6" rx="18.3" fill="#0b1422" stroke="#9fc3f0" '
            f'stroke-opacity=".28" stroke-width="1.4"/>{ic_cod}'
            f'<text x="{x0 + 166}" y="96" font-size="13" font-weight="600" fill="#e6eef8">Código</text>'
            f'<rect x="{x0 + 4}" y="0" width="232" height="{AH - 4}" rx="16" fill="{cor}" fill-opacity=".09" '
            f'stroke="{cor}" stroke-opacity=".45" opacity="{1 if i == 0 else 0}">{_janela(i)}</rect>'
            f'<rect x="{cx - 60}" y="0" width="120" height="3" rx="1.5" fill="{cor}" opacity=".25"/>'
            f'<rect x="{cx - 90}" y="0" width="180" height="3" rx="1.5" fill="{cor}" opacity="{1 if i == 0 else 0}">'
            f'{_janela(i)}</rect>')


def acoes():
    """gera assets/dashboards/acao-<arquivo>-esq|dir.svg e devolve o HTML da faixa para o README."""
    corpo = ('<defs><linearGradient id="claro" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/>'
             '<stop offset="1" stop-color="#cfe2ff"/></linearGradient></defs>' + _faixa_fundo()
             + "".join(_acao(i, *a[:3]) for i, a in enumerate(ACOES)))
    html_ = []
    for i, (arq, nome, cor, abrir, cod) in enumerate(ACOES):
        for k, (lado, link, rot) in enumerate((("esq", abrir, f"Expandir o dashboard de {nome}"),
                                               ("dir", cod, f"Código do dashboard de {nome}"))):
            x = i * 240 + k * 120
            with open(os.path.join(OUT, f"acao-{arq}-{lado}.svg"), "w") as fh:
                fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="{AH}" viewBox="{x} 0 120 {AH}" '
                         f'font-family="{SANS}" role="img" aria-label="{esc(rot)}">{corpo}</svg>\n')
            html_.append(f'<a href="{link}"><img src="./assets/dashboards/acao-{arq}-{lado}.svg" width="9.99%" '
                         f'align="top" alt="{esc(rot)}"/></a>')
    return "".join(html_)


def main():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "vitrine.svg"), "w") as fh:
        fh.write(vitrine())
    with open(os.path.join(OUT, "cabecalho.svg"), "w") as fh:
        fh.write(cabecalho_painel())
    trecho = acoes()
    print("OK: cabecalho, vitrine e botões. Trecho do README:")
    print(bloco_readme(trecho))


def bloco_readme(trecho):
    """cabeçalho + vitrine + faixa em linha, coladas e alinhadas ao topo: um painel só."""
    return ('<a name="dashboards"></a>\n<p align="center">'
            '<img src="./assets/dashboards/cabecalho.svg" width="99.9%" align="top" alt="Meus projetos, desenvolvidos durante minha jornada."/><br/>'
            f'<a href="{SITE}#projetos"><img src="./assets/dashboards/vitrine.svg" width="99.9%" align="top" '
            'alt="Dashboards de Vendas, Estoque, Qualidade e Manutenção e o app Marco"/></a><br/>' + trecho + '</p>')


if __name__ == "__main__":
    main()
