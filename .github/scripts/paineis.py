"""Painéis no estilo do portfólio (jairoanalytics-maker.github.io/jaironatanael).

Gera:
  assets/stack.svg               "Do dado bruto à decisão." — pipeline de ferramentas
  assets/projetos/cabecalho.svg  cabeçalho dos projetos recentes (cards)
  assets/dashboards/cabecalho.svg  cabeçalho dos dashboards (projetos da jornada)
  assets/ferramentas.svg         faixa "Ferramentas e métodos" correndo sozinha
  assets/fechamento.svg          "o que eu entrego" — fechamento do perfil

Rodar:  python .github/scripts/paineis.py
"""
import html
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
AZUL, TEXTO, MUDO, CARTAO, BORDA = "#7ab2ff", "#f3f7fc", "#8fa6c4", "#0b1422", "#9fc3f0"
esc = html.escape

ICONES = {  # 24x24, traço
    "banco": '<ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/><path d="M4.5 5.5v13c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8v-13'
             'M4.5 12c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8"/>',
    "nuvem": '<path d="M7 18.5a4.5 4.5 0 0 1-.6-9A6 6 0 0 1 18 8.6a4.5 4.5 0 0 1-.5 9.9z"/>',
    "git": '<circle cx="6" cy="5" r="2.2"/><circle cx="6" cy="19" r="2.2"/><circle cx="18" cy="9" r="2.2"/>'
           '<path d="M6 7.2v9.6M18 11.2c0 3.5-3 4.6-9.8 5.6"/>',
    "terminal": '<rect x="2.5" y="4" width="19" height="16" rx="2.5"/><path d="M6.5 9.5l3 2.5-3 2.5M12 15h5"/>',
    "hexc": '<path d="M12 2.5l8.2 4.75v9.5L12 21.5l-8.2-4.75v-9.5z"/><path d="M14.6 9.4a3.6 3.6 0 1 0 0 5.2"/>',
    "rede": '<circle cx="5" cy="6" r="2"/><circle cx="5" cy="18" r="2"/><circle cx="19" cy="6" r="2"/>'
            '<circle cx="19" cy="18" r="2"/><circle cx="12" cy="12" r="2.4"/>'
            '<path d="M6.6 7.3l3.6 3.3M17.4 7.3l-3.6 3.3M6.6 16.7l3.6-3.3M17.4 16.7l-3.6-3.3"/>',
    "cerebro": '<path d="M9 4.5a3 3 0 0 0-3 3 3 3 0 0 0-2 5 3 3 0 0 0 2 5 3 3 0 0 0 3 3 2 2 0 0 0 2-2V6.5a2 2 0 0 0-2-2z"/>'
               '<path d="M15 4.5a3 3 0 0 1 3 3 3 3 0 0 1 2 5 3 3 0 0 1-2 5 3 3 0 0 1-3 3 2 2 0 0 1-2-2V6.5a2 2 0 0 1 2-2z"/>'
               '<path d="M7.5 10h2M14.5 10h2M7.5 14.5h2M14.5 14.5h2"/>',
    "barras": '<path d="M3 21h18"/><rect x="4.5" y="12" width="3.5" height="7" rx="1"/><rect x="10.2" y="4" width="3.5" height="15" rx="1"/>'
              '<rect x="15.9" y="8" width="3.5" height="11" rx="1"/>',
    "alvo": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5.2"/><circle cx="12" cy="12" r="1.6"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12.3l2.7 2.7 5.3-5.6"/>',
}


def glifo(nome, x, y, tam, cor, larg=1.8):
    k = tam / 24
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.3f})" fill="none" stroke="{cor}" '
            f'stroke-width="{larg / k:.2f}" stroke-linecap="round" stroke-linejoin="round">{ICONES[nome]}</g>')


def painel(W, H, extra_defs="", fundo_extra=""):
    """o fundo comum a todos os painéis: escuro, com brilho azul suave e borda fina."""
    return (f'<defs><radialGradient id="gw" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
            f'gradientTransform="translate({W * .62:.0f} {H * .45:.0f}) scale({W * .5:.0f} {H * .75:.0f})">'
            '<stop offset="0" stop-color="#1d4f8f" stop-opacity=".30"/><stop offset="1" stop-color="#1d4f8f" stop-opacity="0"/>'
            f'</radialGradient><clipPath id="pn"><rect width="{W}" height="{H}" rx="24"/></clipPath>{extra_defs}</defs>'
            f'<g clip-path="url(#pn)"><rect width="{W}" height="{H}" fill="#04070d"/><rect width="{W}" height="{H}" '
            f'fill="url(#gw)"/>{fundo_extra}</g>'
            f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="23" fill="none" stroke="{AZUL}" stroke-opacity=".16" '
            f'stroke-width="2"/>')


def cabecalho(etiqueta, titulo, destaque, sub, y=34):
    """etiqueta '// x', título com o fim em itálico azul e subtítulo — como as seções do site."""
    pw = len(etiqueta) * 7.9 + 50
    return (f'<rect x="40" y="{y}" width="{pw:.0f}" height="30" rx="15" fill="none" stroke="{BORDA}" stroke-opacity=".3"/>'
            f'<path d="M58 {y + 10} l5 5 l-5 5 l-5 -5 Z" fill="{AZUL}"/>'
            f'<text x="72" y="{y + 20}" font-family="{MONO}" font-size="13" fill="{BORDA}">{esc(etiqueta)}</text>'
            f'<text x="38" y="{y + 82}" font-size="40" font-weight="300" letter-spacing="-1" fill="{TEXTO}">{esc(titulo)} '
            f'<tspan fill="{AZUL}" font-style="italic" font-weight="500">{esc(destaque)}</tspan></text>'
            f'<text x="40" y="{y + 114}" font-size="16" fill="{MUDO}">{esc(sub)}</text>')


def svg(W, H, rotulo, corpo):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'font-family="{SANS}" role="img" aria-label="{esc(rotulo)}">{corpo}</svg>\n')


# ------------------------------------------------------------------ stack
ETAPAS = ["dados", "processamento", "agente de IA", "insight", "decisão"]
NOS = {  # id: (coluna, linha, título, subtítulo, ícone, cor)
    "sql": (0, 0, "SQL", "dados", "banco", "#2dd4bf"),
    "cloud": (0, 1, "Cloud", "infra", "nuvem", "#7ab2ff"),
    "git": (0, 2, "Git", "versionamento", "git", "#fb923c"),
    "py": (1, 0, "Python", "automação", "terminal", "#fbbf24"),
    "c": (1, 1, "Linguagem C", "performance", "hexc", "#a78bfa"),
    "ds": (1, 2, "Data Science", "modelagem", "rede", "#34d399"),
    "an": (3, .5, "Analytics", "insights", "barras", "#60a5fa"),
    "bb": (3, 1.5, "Black Belt", "Lean Seis Sigma", "alvo", "#f472b6"),
}
LIGACOES = [("sql", "py"), ("sql", "ds"), ("cloud", "py"), ("cloud", "c"), ("git", "c"), ("git", "ds"),
            ("py", "ia"), ("c", "ia"), ("ds", "ia"), ("ia", "an"), ("ia", "bb"), ("an", "ok"), ("bb", "ok")]


def stack():
    W, H = 1200, 590
    cols = [40, 300, 640, 790, 1020]
    y0, passo, nw, nh = 270, 104, 200, 70
    ia = (cols[2], y0 + passo)
    ok = (cols[4] + 65, y0 + passo)
    pos = {}
    for k, (c, l, *_r) in NOS.items():
        pos[k] = (cols[c], y0 + l * passo)          # canto esquerdo, centro vertical
    o = [painel(W, H), cabecalho("// stack", "Do dado bruto à", "decisão.",
                                  "As ferramentas que uso em cada etapa, da coleta à decisão.")]
    # etapas
    xs = [cols[0] + nw / 2, cols[1] + nw / 2, ia[0], cols[3] + nw / 2, ok[0]]
    o.append(f'<path d="M{xs[0]} 206 H{xs[-1]}" stroke="{BORDA}" stroke-opacity=".18" stroke-dasharray="2 6"/>')
    for i, (x, t) in enumerate(zip(xs, ETAPAS)):
        o.append(f'<circle cx="{x}" cy="206" r="3.5" fill="{AZUL}"/>'
                 f'<text x="{x}" y="190" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="1.6" '
                 f'fill="{MUDO}"><tspan fill="{AZUL}">{i + 1:02d}</tspan> {esc(t)}</text>')

    def saida(k):
        if k == "ia":
            return ia[0] + 92, ia[1]
        x, y = pos[k]
        return x + nw, y

    def entrada(k):
        if k == "ia":
            return ia[0] - 92, ia[1]
        if k == "ok":
            return ok[0] - 75, ok[1]
        return pos[k]

    # ligações com luzes correndo
    for i, (a, b) in enumerate(LIGACOES):
        x1, y1 = saida(a)
        x2, y2 = entrada(b)
        mx = (x1 + x2) / 2
        d = f"M{x1:.0f} {y1:.0f} C{mx:.0f} {y1:.0f} {mx:.0f} {y2:.0f} {x2:.0f} {y2:.0f}"
        o.append(f'<path d="{d}" fill="none" stroke="{BORDA}" stroke-opacity=".22" stroke-width="1.4" stroke-dasharray="3 5"/>'
                 f'<circle r="3" fill="{AZUL}"><animateMotion path="{d}" dur="3.2s" begin="{i * .37:.2f}s" '
                 f'repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.15;.85;1" '
                 f'dur="3.2s" begin="{i * .37:.2f}s" repeatCount="indefinite"/></circle>'
                 f'<circle cx="{x1:.0f}" cy="{y1:.0f}" r="3.5" fill="#04070d" stroke="{BORDA}" stroke-opacity=".6"/>'
                 f'<circle cx="{x2:.0f}" cy="{y2:.0f}" r="3.5" fill="#04070d" stroke="{BORDA}" stroke-opacity=".6"/>')
    # nós (cartões do site)
    for k, (c, l, t, sub, ic, cor) in NOS.items():
        x, yc = pos[k]
        y = yc - nh / 2
        o.append(f'<rect x="{x}" y="{y}" width="{nw}" height="{nh}" rx="16" fill="{CARTAO}" stroke="{BORDA}" '
                 f'stroke-opacity=".16" stroke-width="1.4"/>'
                 f'<rect x="{x + 14}" y="{y + 14}" width="42" height="42" rx="12" fill="{cor}" fill-opacity=".12" '
                 f'stroke="{cor}" stroke-opacity=".4"/>' + glifo(ic, x + 24, y + 24, 22, cor) +
                 f'<text x="{x + 70}" y="{y + 32}" font-size="17" font-weight="600" fill="{TEXTO}">{esc(t)}</text>'
                 f'<text x="{x + 70}" y="{y + 52}" font-family="{MONO}" font-size="12" fill="{MUDO}">{esc(sub)}</text>'
                 f'<circle cx="{x + nw - 16}" cy="{y + 16}" r="3.5" fill="#4ade80"><animate attributeName="opacity" '
                 f'values="1;.3;1" dur="2.4s" begin="{(c + l) * .3:.1f}s" repeatCount="indefinite"/></circle>')
    # IA no centro
    cx, cy = ia
    o.append(f'<defs><radialGradient id="nucleo" cx=".5" cy=".4" r=".7"><stop offset="0" stop-color="#1e4a7e"/>'
             f'<stop offset="1" stop-color="#060d19"/></radialGradient><filter id="gl" x="-50%" y="-50%" width="200%" '
             f'height="200%"><feGaussianBlur stdDeviation="14"/></filter></defs>'
             f'<circle cx="{cx}" cy="{cy}" r="96" fill="#2f6fc0" opacity=".35" filter="url(#gl)">'
             f'<animate attributeName="opacity" values=".25;.5;.25" dur="4s" repeatCount="indefinite"/></circle>'
             f'<g><animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};360 {cx} {cy}" '
             f'dur="40s" repeatCount="indefinite"/><circle cx="{cx}" cy="{cy}" r="104" fill="none" stroke="{BORDA}" '
             f'stroke-opacity=".28" stroke-dasharray="26 14 4 14"/></g>'
             f'<g><animateTransform attributeName="transform" type="rotate" values="360 {cx} {cy};0 {cx} {cy}" '
             f'dur="25s" repeatCount="indefinite"/><circle cx="{cx}" cy="{cy}" r="80" fill="none" stroke="{AZUL}" '
             f'stroke-opacity=".35" stroke-dasharray="2 7"/><circle cx="{cx + 80}" cy="{cy}" r="4" fill="{AZUL}"/></g>'
             f'<circle cx="{cx}" cy="{cy}" r="70" fill="url(#nucleo)" stroke="{AZUL}" stroke-width="2"/>'
             + glifo("cerebro", cx - 20, cy - 42, 40, "#dbeafe", 1.6) +
             f'<text x="{cx}" y="{cy + 22}" text-anchor="middle" font-size="24" font-weight="700" fill="{TEXTO}">IA</text>'
             f'<text x="{cx}" y="{cy + 39}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{MUDO}">'
             f'machine learning</text>')
    # decisão
    dx, dy = ok
    o.append(f'<rect x="{dx - 75}" y="{dy - 50}" width="150" height="100" rx="18" fill="{CARTAO}" stroke="#4ade80" '
             f'stroke-opacity=".7" stroke-width="1.6"><animate attributeName="stroke-opacity" values=".35;.9;.35" '
             f'dur="2.6s" repeatCount="indefinite"/></rect>' + glifo("check", dx - 16, dy - 36, 32, "#4ade80") +
             f'<text x="{dx}" y="{dy + 30}" text-anchor="middle" font-size="18" font-weight="600" fill="{TEXTO}">Decisão</text>')
    o.append(f'<text x="{W / 2}" y="{H - 30}" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="2" '
             f'fill="#5d7390">do dado bruto à decisão · pipeline inteligente</text>')
    return svg(W, H, "Stack: SQL, Cloud e Git → Python, Linguagem C e Data Science → IA → Analytics e Black Belt → Decisão",
               "".join(o))


# ------------------------------------------------------------------ projetos (cabeçalho)
def cab_projetos():
    """cabeçalho dos projetos recentes (os cards)."""
    W, H = 1200, 200
    o = [painel(W, H), cabecalho("// projetos recentes", "Feitos agora,", "no ar e evoluindo.",
                                  "Lado esquerdo do card abre o projeto · lado direito abre o código.")]
    return svg(W, H, "Projetos recentes: feitos agora, no ar e evoluindo.", "".join(o))


def cab_dashboards():
    """cabeçalho dos dashboards — os projetos da jornada, como no site."""
    W, H = 1200, 200
    o = [painel(W, H), cabecalho("// projetos", "Meus projetos, desenvolvidos", "durante minha jornada.",
                                  "Painéis de vendas, estoque, qualidade e manutenção, e um app de planejamento de paradas.")]
    return svg(W, H, "Meus projetos, desenvolvidos durante minha jornada.", "".join(o))


# ------------------------------------------------------------------ faixa de ferramentas
FERRAMENTAS = [  # (nome, destaque em itálico azul?) — mesma ordem do site
    ("Python", False), ("SQL", True), ("Power BI", False), ("FMEA", True), ("TOTVS Protheus", False),
    ("Árvore de Falhas", False), ("DMAIC", True), ("MTBF · MTTR", False), ("Excel avançado", False),
    ("Kaizen", True), ("MySQL", False), ("Curva ABC", False), ("5S", True), ("NR-11 · NR-12 · NR-35", False),
    ("Bizagi · BPM", False), ("S&OP", True), ("ISO 9001", False), ("Machine Learning", False),
]
SERIF = "Georgia, 'Times New Roman', serif"


def largura_serif(t, tam):
    """largura aproximada em serifada itálica (maiúsculas são bem mais largas)."""
    return sum(tam * (.7 if c.isupper() else .75 if c == "&" else .5 if c.isdigit() else .46) for c in t)


def ferramentas():
    """a faixa 'Ferramentas e métodos' do site: nomes correndo sem parar, losangos entre eles e bordas esmaecidas."""
    W, H, cy, tam = 1200, 78, 39, 19
    itens, x = [], 0.0
    for nome, em in FERRAMENTAS:
        w = largura_serif(nome, tam + 2) if em else len(nome) * tam * .6
        if em:
            itens.append(f'<text x="{x:.1f}" y="{cy + 7}" font-family="{SERIF}" font-style="italic" font-size="{tam + 2}" '
                         f'fill="#9DC9F0">{esc(nome)}</text>')
        else:
            itens.append(f'<text x="{x:.1f}" y="{cy + 6.5}" font-family="{MONO}" font-size="{tam}" fill="#C9D7E6">'
                         f'{esc(nome)}</text>')
        x += w + 24
        itens.append(f'<rect x="{x:.1f}" y="{cy - 3}" width="6" height="6" fill="#63A4E0" '
                     f'transform="rotate(45 {x + 3:.1f} {cy})"/>')
        x += 6 + 24
    L = x
    seq = "".join(itens)
    dur = L / 46                      # mesma velocidade de leitura do site
    return svg(W, H, "Ferramentas e métodos: " + ", ".join(n for n, _ in FERRAMENTAS), (
        '<defs><linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".12" stop-color="#fff"/><stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#fff" '
        f'stop-opacity="0"/></linearGradient><mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>'
        f'<clipPath id="pn"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>'
        f'<g clip-path="url(#pn)"><rect width="{W}" height="{H}" fill="#04070d"/></g>'
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" fill="none" stroke="{AZUL}" stroke-opacity=".16" '
        f'stroke-width="2"/>'
        f'<g mask="url(#m)"><g><animateTransform attributeName="transform" type="translate" values="0 0;{-L:.1f} 0" '
        f'dur="{dur:.1f}s" repeatCount="indefinite"/>'
        f'<g transform="translate(40 0)">{seq}</g><g transform="translate({40 + L:.1f} 0)">{seq}</g>'
        f'<g transform="translate({40 + 2 * L:.1f} 0)">{seq}</g></g></g>'))


# ------------------------------------------------------------------ fechamento
def fechamento():
    W, H = 1200, 380
    chips = ["Redução de custos", "Otimização de recursos", "Confiabilidade operacional", "Decisões estratégicas"]
    o = [painel(W, H, fundo_extra=f'<rect width="{W}" height="{H}" fill="url(#grade)"/>',
                extra_defs='<pattern id="grade" width="40" height="40" patternUnits="userSpaceOnUse">'
                           '<path d="M40 0H0V40" fill="none" stroke="#9fc3f0" stroke-opacity=".05"/></pattern>')]
    o.append(f'<text x="{W / 2}" y="72" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{MUDO}">'
             f'// o que eu entrego</text>')
    linhas = [("Transformar dados em ", "inteligência", ","), ("processos em ", "eficiência", ""),
              ("e tecnologia em ", "resultados", ".")]
    for i, (a, b, c) in enumerate(linhas):
        o.append(f'<text x="{W / 2}" y="{132 + i * 50}" text-anchor="middle" font-size="44" font-weight="300" '
                 f'letter-spacing="-1" fill="{TEXTO}">{esc(a)}<tspan fill="{AZUL}" font-style="italic" font-weight="500">'
                 f'{esc(b)}</tspan>{esc(c)}<animate attributeName="opacity" values="0;1" dur=".9s" begin="{.2 + i * .25:.2f}s" '
                 f'fill="freeze"/></text>')
    ws = [len(t) * 8.6 + 58 for t in chips]
    x = W / 2 - (sum(ws) + 12 * (len(ws) - 1)) / 2
    for t, w in zip(chips, ws):
        o.append(f'<rect x="{x:.0f}" y="270" width="{w:.0f}" height="38" rx="19" fill="{CARTAO}" stroke="{BORDA}" '
                 f'stroke-opacity=".22"/><path d="M{x + 18:.0f} 289 l4 4 l8 -8" fill="none" stroke="#4ade80" '
                 f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<text x="{x + 38:.0f}" y="294" font-size="15" fill="#dfe8f5">{esc(t)}</text>')
        x += w + 12
    o.append(f'<text x="{W / 2}" y="344" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="1" '
             f'fill="#5d7390">Engenharia, dados e inteligência artificial a serviço da inovação, da excelência '
             f'operacional e do crescimento sustentável.</text>')
    return svg(W, H, "Transformar dados em inteligência, processos em eficiência e tecnologia em resultados.", "".join(o))


def main():
    for rel, fn in (("assets/stack.svg", stack), ("assets/projetos/cabecalho.svg", cab_projetos),
                    ("assets/dashboards/cabecalho.svg", cab_dashboards), ("assets/ferramentas.svg", ferramentas),
                    ("assets/fechamento.svg", fechamento)):
        with open(os.path.join(ROOT, rel), "w") as f:
            f.write(fn())
        print("OK:", rel)


if __name__ == "__main__":
    main()
