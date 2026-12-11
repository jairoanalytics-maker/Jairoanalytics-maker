"""Topo do perfil: "Formação multidisciplinar, um só objetivo." (assets/formacao/hexagono.svg)

Recria a seção 06 // formação do portfólio: foto no centro, seis áreas em hexágono
e o card de detalhes ao lado. A cada poucos segundos a próxima área acende e o card troca.

Rodar:  python .github/scripts/formacao_hex.py
Foto: .github/scripts/sobre/foto.jpg (a mesma do "Sobre mim").
"""
import base64
import html
import math
import os
import textwrap

AQUI = os.path.dirname(__file__)
OUT = os.path.join(AQUI, "..", "..", "assets", "formacao")
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
AZUL = "#7ab2ff"
esc = html.escape

# (rótulo no nó, ícone, cor, status, título, subtítulo, frase, tópicos, etiquetas)
AREAS = [
    ("Eng. de|Produção", "fabrica", "#fbbf24", "Concluído", "Engenharia de Produção",
     "Bacharelado · Universidade Salgado de Oliveira · 2015 – 2020",
     "A base: enxergar a empresa como um sistema de processos, custos e indicadores.",
     ["Gestão de processos, planejamento estratégico e produtividade.",
      "Gestão de custos, qualidade, logística e indicadores de desempenho.",
      "Pesquisa operacional e otimização de recursos."],
     ["Processos", "Custos", "Qualidade", "Logística", "Pesquisa operacional"]),
    ("Ciência de|Dados", "barras", "#34d399", "Conclusão dez. 2026", "Ciência de Dados",
     "MBA · FM2S Educação e Consultoria · 2026",
     "Transformar o histórico da operação em análise, previsão e decisão.",
     ["Python, SQL, Power BI e análise estatística.",
      "Manipulação, modelagem e visualização de dados.",
      "Machine Learning e análise preditiva."],
     ["Python", "SQL", "Power BI", "Estatística", "Machine Learning"]),
    ("Lean Seis|Sigma", "relogio", "#a78bfa", "Conclusão dez. 2026", "Lean Seis Sigma e Excelência Operacional",
     "MBA · FM2S Educação e Consultoria · certificação Black Belt (CSSC) · 2026",
     "Método para atacar a causa raiz, eliminar desperdícios e sustentar o ganho.",
     ["DMAIC, PDCA, Kaizen, 5S, SIPOC e VSM.",
      "Green Belt e Black Belt.",
      "Análise de causa raiz, redução de desperdícios e melhoria contínua."],
     ["DMAIC", "PDCA", "Kaizen", "5S", "SIPOC", "VSM", "Black Belt"]),
    ("Gestão da|Manutenção", "chave", "#22d3ee", "Concluído", "Gestão da Manutenção",
     "MBA · FM2S Educação e Consultoria · 2026",
     "Confiabilidade e disponibilidade dos ativos, todos os dias.",
     ["Planejamento e Controle da Manutenção (PCM).",
      "TPM, OEE, FMEA e MASP.",
      "Manutenção preditiva, confiabilidade e gestão de ativos."],
     ["PCM", "TPM", "OEE", "FMEA", "MASP", "Preditiva"]),
    ("Segurança do|Trabalho", "escudo", "#f87185", "Concluído", "Segurança do Trabalho",
     "Técnico · SENAI Cora Coralina · 2016",
     "Segurança como condição para qualquer resultado.",
     ["Gestão de riscos ocupacionais e prevenção de acidentes.",
      "Segurança operacional, análise de riscos e medidas preventivas.",
      "Saúde e segurança no ambiente de trabalho."],
     ["Gestão de riscos", "APR", "NR-11", "NR-12", "NR-35"]),
    ("Inteligência|Artificial", "sol", "#fb923c", "Em andamento", "Inteligência Artificial",
     "Bacharelado · Faculdade Metropolitana de Anápolis (FAMA) · 2026 – 2028",
     "O próximo passo: soluções inteligentes que antecipam falhas e automatizam decisões.",
     ["Programação, algoritmos e estruturas de dados.",
      "Machine Learning e Deep Learning.",
      "Mineração de dados e PLN.",
      "Automação e desenvolvimento de soluções inteligentes."],
     ["Algoritmos", "Machine Learning", "Deep Learning", "PLN", "Automação"]),
]
SLOT, FADE = 4.5, .5


def icone(tipo, cx, cy, c, s=1.0):
    k = f'fill="none" stroke="{c}" stroke-width="{2 / s:.2f}" stroke-linecap="round" stroke-linejoin="round"'
    g = {
        "fabrica": '<path d="M-9 8 V-2 L-4 1 V-2 L1 1 V-8 H5 V8 Z M-9 8 H9"/>',
        "barras": '<path d="M-9 8 H9 M-6 8 V-1 M-2 8 V-8 M2 8 V2 M6 8 V-4"/>',
        "relogio": '<circle r="9"/><path d="M0 -5 V0 L3.5 3"/>',
        "chave": '<path d="M5 -8 a5 5 0 1 0 3 6 l-1 -1 -3 0 0 -3 -1 -1 Z M2 -2 L-8 8"/>',
        "escudo": '<path d="M0 -9 L8 -6 V0 C8 5 4 8 0 10 C-4 8 -8 5 -8 0 V-6 Z M-3.5 0 L-1 2.5 L4 -2.5"/>',
        "sol": '<circle r="4"/>' + "".join(
            f'<path d="M{6 * math.cos(a):.1f} {6 * math.sin(a):.1f} L{9 * math.cos(a):.1f} {9 * math.sin(a):.1f}"/>'
            for a in [i * math.pi / 4 for i in range(8)]),
    }[tipo]
    return f'<g transform="translate({cx} {cy}) scale({s})" {k}>{g}</g>'


def foto():
    with open(os.path.join(AQUI, "sobre", "foto.jpg"), "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()


def janela(i, n, T, f, tipo="opacity", on="1", off="0"):
    """animate que deixa o elemento 'on' só no slot i (com transição de f)."""
    a, b = i / n, (i + 1) / n
    rep = f'dur="{T}s" repeatCount="indefinite"'
    if i == 0:
        return (f'<animate attributeName="{tipo}" values="{on};{on};{off};{off};{on}" '
                f'keyTimes="0;{b - f:.4f};{b:.4f};{1 - f:.4f};1" {rep}/>')
    return (f'<animate attributeName="{tipo}" values="{off};{off};{on};{on};{off};{off}" '
            f'keyTimes="0;{a - f:.4f};{a:.4f};{b - f:.4f};{b:.4f};1" {rep}/>')


def svg():
    n, T = len(AREAS), SLOT * len(AREAS)
    f = FADE / T
    W, H = 1200, 730
    cx, cy, R, nr, fr = 300, 432, 210, 52, 86
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="{SANS}" role="img" aria-label="Jairo Natanael — Formação multidisciplinar, um só objetivo: '
         f'Engenharia de Produção, Ciência de Dados, Lean Seis Sigma, Gestão da Manutenção, Segurança do Trabalho '
         f'e Inteligência Artificial">',
         '<defs>',
         '<radialGradient id="gw" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
         f'gradientTransform="translate({cx} {cy}) scale(330 300)"><stop offset="0" stop-color="#1d4f8f" '
         'stop-opacity=".34"/><stop offset="1" stop-color="#1d4f8f" stop-opacity="0"/></radialGradient>',
         '<radialGradient id="nd" cx=".5" cy=".35" r=".75"><stop offset="0" stop-color="#16304f"/>'
         '<stop offset="1" stop-color="#0a1524"/></radialGradient>',
         '<linearGradient id="rg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#cfe2ff"/>'
         '<stop offset=".5" stop-color="#7ab2ff"/><stop offset="1" stop-color="#2f6fc0"/></linearGradient>',
         '<filter id="bl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>',
         f'<clipPath id="pn"><rect width="{W}" height="{H}" rx="24"/></clipPath>',
         f'<clipPath id="ft"><circle cx="{cx}" cy="{cy}" r="{fr}"/></clipPath>',
         '</defs>',
         f'<g clip-path="url(#pn)"><rect width="{W}" height="{H}" fill="#04070d"/>'
         f'<rect width="{W}" height="{H}" fill="url(#gw)"/></g>',
         f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="23" fill="none" stroke="#5ee7f9" stroke-opacity=".16" stroke-width="2"/>']

    # título
    o.append(f'<rect x="40" y="34" width="150" height="30" rx="15" fill="none" stroke="#9fc3f0" stroke-opacity=".3"/>'
             f'<path d="M58 44 l5 5 l-5 5 l-5 -5 Z" fill="{AZUL}"/>'
             f'<text x="72" y="54" font-family="{MONO}" font-size="13" fill="#9fc3f0">06 // formação</text>'
             f'<text x="38" y="118" font-size="42" font-weight="300" letter-spacing="-1" fill="#f3f7fc">'
             f'Formação multidisciplinar, <tspan fill="{AZUL}" font-style="italic" font-weight="500">um só objetivo.</tspan></text>')

    # ---------- hexágono
    pts = [(cx + R * math.cos(math.radians(-90 + 60 * i)), cy + R * math.sin(math.radians(-90 + 60 * i)))
           for i in range(n)]
    o.append(f'<g><animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};360 {cx} {cy}" '
             f'dur="90s" repeatCount="indefinite"/><circle cx="{cx}" cy="{cy}" r="{R + 58}" fill="none" '
             f'stroke="#9fc3f0" stroke-opacity=".14" stroke-width="6" stroke-dasharray="3 22"/></g>')
    for i, (x, y) in enumerate(pts):
        x2, y2 = pts[(i + 1) % n]
        o.append(f'<path d="M{x:.1f} {y:.1f} L{x2:.1f} {y2:.1f} M{cx} {cy} L{x:.1f} {y:.1f}" '
                 f'stroke="#1e3350" stroke-width="5"/>')
    # pulso que sai do centro para o nó ativo
    for i, (x, y) in enumerate(pts):
        a = i / n
        o.append(f'<circle r="4" fill="{AREAS[i][2]}" opacity="0">'
                 f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{a:.4f};{a + .2 / n:.4f};{a + .6 / n:.4f};1" '
                 f'dur="{T}s" repeatCount="indefinite"/>'
                 f'<animateMotion path="M{cx} {cy} L{x:.1f} {y:.1f}" keyPoints="0;0;1;1" keyTimes="0;{a:.4f};{a + .6 / n:.4f};1" '
                 f'calcMode="linear" dur="{T}s" repeatCount="indefinite"/></circle>')
    # nós
    deco = ["#4ade80", "#60a5fa", "#60a5fa", "#4ade80", "#4ade80", "#60a5fa"]
    for i, ((x, y), area) in enumerate(zip(pts, AREAS)):
        rot, ic, cor = area[0], area[1], area[2]
        o.append(f'<circle cx="{x + nr * .78:.1f}" cy="{y - nr * .62:.1f}" r="4.5" fill="{deco[i]}"/>')
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{nr + 10}" fill="{cor}" opacity="{1 if i == 0 else 0}" '
                 f'fill-opacity=".45" filter="url(#bl)">{janela(i, n, T, f)}</circle>')
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{nr}" fill="url(#nd)" stroke="#29425f" stroke-width="2"/>')
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{nr}" fill="none" stroke="{cor}" stroke-width="2.5" '
                 f'opacity="{1 if i == 0 else 0}">{janela(i, n, T, f)}</circle>')
        o.append(icone(ic, round(x), round(y - 16), cor))
        l1, l2 = rot.split("|")
        o.append(f'<text x="{x:.1f}" y="{y + 10:.1f}" text-anchor="middle" font-size="13" fill="#e6eef8">{esc(l1)}</text>'
                 f'<text x="{x:.1f}" y="{y + 26:.1f}" text-anchor="middle" font-size="13" fill="#e6eef8">{esc(l2)}</text>')
    # foto
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{fr + 26}" fill="#2f6fc0" fill-opacity=".25" filter="url(#bl)"/>')
    o.append(f'<image href="{foto()}" x="{cx - fr}" y="{cy - fr}" width="{2 * fr}" height="{2 * fr}" '
             f'clip-path="url(#ft)" preserveAspectRatio="xMidYMid slice"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{fr + 3}" fill="none" stroke="url(#rg)" stroke-width="6"/>')
    chip = "Jairo · engenharia + dados + IA"
    cw = len(chip) * 7.3 + 24
    o.append(f'<rect x="{cx - cw / 2:.0f}" y="{cy + fr + 14}" width="{cw:.0f}" height="28" rx="14" fill="#060c16" '
             f'stroke="#9fc3f0" stroke-opacity=".28"/><text x="{cx}" y="{cy + fr + 33}" text-anchor="middle" '
             f'font-family="{MONO}" font-size="12" fill="#cfe0f5">{esc(chip)}</text>')

    # ---------- card
    kx, ky, kw, kh = 610, 168, 560, 534
    o.append(f'<rect x="{kx}" y="{ky}" width="{kw}" height="{kh}" rx="22" fill="#070d18" stroke="#9fc3f0" '
             f'stroke-opacity=".16" stroke-width="1.5"/>')
    # linha de destaque no topo (cor da área ativa)
    for i, area in enumerate(AREAS):
        o.append(f'<rect x="{kx + 60}" y="{ky}" width="{kw - 120}" height="2" fill="{area[2]}" '
                 f'opacity="{1 if i == 0 else 0}">{janela(i, n, T, f)}</rect>')
    px = kx + 34
    for i, (_, ic, cor, status, titulo, sub, frase, topicos, tags) in enumerate(AREAS):
        g = [f'<g opacity="{1 if i == 0 else 0}">{janela(i, n, T, f)}']
        g.append(f'<text x="{px}" y="{ky + 44}" font-family="{MONO}" font-size="13" fill="#7d8ea6">'
                 f'{i + 1:02d} / {n:02d}</text>')
        sw = len(status) * 7.9 + 26
        g.append(f'<rect x="{kx + kw - 34 - sw:.0f}" y="{ky + 26}" width="{sw:.0f}" height="26" rx="13" '
                 f'fill="{cor}" fill-opacity=".12"/><text x="{kx + kw - 34 - sw / 2:.0f}" y="{ky + 44}" '
                 f'text-anchor="middle" font-family="{MONO}" font-size="13" fill="{cor}">{esc(status)}</text>')
        g.append(f'<rect x="{px}" y="{ky + 70}" width="52" height="52" rx="13" fill="{cor}" fill-opacity=".12" '
                 f'stroke="{cor}" stroke-opacity=".45"/>' + icone(ic, px + 26, ky + 96, cor, 1.25))
        tl = textwrap.wrap(titulo, 26)
        y = ky + 92 if len(tl) == 1 else ky + 86
        for t in tl:
            g.append(f'<text x="{px + 70}" y="{y}" font-size="25" fill="#f3f7fc" letter-spacing="-.4">{esc(t)}</text>')
            y += 30
        for t in textwrap.wrap(sub, 52):
            g.append(f'<text x="{px + 70}" y="{y - 4}" font-size="13.5" fill="#8fa6c4">{esc(t)}</text>')
            y += 19
        y = max(y + 20, ky + 162)
        for t in textwrap.wrap(frase, 58):
            g.append(f'<text x="{px}" y="{y}" font-size="17" font-style="italic" fill="#e6eef8">{esc(t)}</text>')
            y += 25
        y += 12
        for tp in topicos:
            for k, t in enumerate(textwrap.wrap(tp, 64)):
                if k == 0:
                    g.append(f'<path d="M{px} {y - 5} H{px + 12}" stroke="{cor}" stroke-width="2"/>')
                g.append(f'<text x="{px + 22}" y="{y}" font-size="15.5" fill="#c9d5e3">{esc(t)}</text>')
                y += 23
            y += 4
        y += 8
        tx = px
        for t in tags:
            tw = len(t) * 7.6 + 20
            if tx + tw > kx + kw - 30:
                tx, y = px, y + 34
            g.append(f'<rect x="{tx:.0f}" y="{y}" width="{tw:.0f}" height="26" rx="7" fill="none" stroke="{cor}" '
                     f'stroke-opacity=".4"/><text x="{tx + tw / 2:.0f}" y="{y + 17.5}" text-anchor="middle" '
                     f'font-family="{MONO}" font-size="12.5" fill="#d4deea">{esc(t)}</text>')
            tx += tw + 8
        assert y + 26 < ky + kh - 78, (titulo, y)
        g.append('</g>')
        o.append("".join(g))
    # navegação: setas e pontos
    ny = ky + kh - 52
    for k, d in enumerate(("M4 -6 L-2 0 L4 6", "M-4 -6 L2 0 L-4 6")):
        bx = px + k * 54
        o.append(f'<rect x="{bx}" y="{ny - 21}" width="42" height="42" rx="12" fill="none" stroke="#9fc3f0" '
                 f'stroke-opacity=".25"/><path transform="translate({bx + 21} {ny})" d="{d}" stroke="#e6eef8" '
                 f'stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    dx = px + 126
    for i, area in enumerate(AREAS):
        o.append(f'<circle cx="{dx + i * 14}" cy="{ny}" r="3.5" fill="#33445c"/>')
    for i, area in enumerate(AREAS):
        x0 = dx + i * 14 - 4
        o.append(f'<rect x="{x0}" y="{ny - 4}" width="22" height="8" rx="4" fill="{area[2]}" '
                 f'opacity="{1 if i == 0 else 0}">{janela(i, n, T, f)}</rect>')
    o.append('</svg>')
    return "\n".join(o)


def main():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "hexagono.svg"), "w") as fh:
        fh.write(svg())
    print("OK: hexagono.svg")


if __name__ == "__main__":
    main()
