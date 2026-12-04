"""Linha do tempo da formação (Gantt) no estilo do painel → assets/formacao.svg.

Recalcula 'hoje', status e progresso a cada execução (HOJE=AAAA-MM-DD para testar).
"""
import datetime as dt
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "formacao.svg")
SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace"
CICLO = 14.0
LOOP = f'dur="{CICLO}s" repeatCount="indefinite"'
SPL = 'calcMode="spline" keySplines="0 0 1 1;.22 .8 .3 1;0 0 1 1"'

TIPOS = {"TÉCNICO": "#fbbf24", "BACHARELADO": "#5ee7f9", "MBA": "#a78bfa"}
CURSOS = [  # (nome, tipo, início AAAA-MM, fim AAAA-MM)
    ("Segurança do Trabalho", "TÉCNICO", "2015-02", "2016-12"),
    ("Engenharia de Produção", "BACHARELADO", "2015-03", "2020-12"),
    ("Lean Seis Sigma", "MBA", "2025-02", "2026-12"),
    ("Ciências de Dados", "MBA", "2025-02", "2026-12"),
    ("Data Science e Analytics", "MBA", "2025-02", "2026-12"),
    ("Inteligência Artificial", "BACHARELADO", "2026-08", "2028-12"),
]


def mes(s):
    a, m = map(int, s.split("-"))
    return a * 12 + (m - 1)


def kt(t, d):
    return f"0;{t / CICLO:.4f};{min(.999, (t + d) / CICLO):.4f};1"


def svg(hoje):
    W, H = 960, 588
    Y0A, Y1A = 2014, 2029
    LX, RX = 330, 896
    m_hoje = hoje.year * 12 + hoje.month - 1

    def X(m):
        return LX + (m - Y0A * 12) / ((Y1A - Y0A) * 12) * (RX - LX)

    status = []
    for nome, tipo, ini, fim in CURSOS:
        a, b = mes(ini), mes(fim)
        if m_hoje >= b:
            st, pr = ("CONCLUÍDO", 1.0) if m_hoje > b else ("CONCLUINDO", 1.0)
        else:
            pr = max(0.0, (m_hoje - a + 1) / (b - a + 1))
            st = f"EM ANDAMENTO · {pr * 100:.0f}%"
        status.append((st, pr))
    concl = sum(1 for s, _ in status if s.startswith("CONCLU"))
    anos = hoje.year - 2015
    ia_pr = status[-1][1]

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="{SANS}" role="img" aria-label="Linha do tempo da formação acadêmica">',
         '<defs>',
         '<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05080e"/>'
         '<stop offset="1" stop-color="#020408"/></linearGradient>',
         '<linearGradient id="card" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#10223a" stop-opacity=".55"/>'
         '<stop offset="1" stop-color="#07101b" stop-opacity=".40"/></linearGradient>',
         '<radialGradient id="blobc"><stop offset="0" stop-color="#22d3ee" stop-opacity=".20"/>'
         '<stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>',
         '<radialGradient id="blobv"><stop offset="0" stop-color="#a78bfa" stop-opacity=".18"/>'
         '<stop offset="1" stop-color="#a78bfa" stop-opacity="0"/></radialGradient>',
         '<radialGradient id="bloba"><stop offset="0" stop-color="#fbbf24" stop-opacity=".10"/>'
         '<stop offset="1" stop-color="#fbbf24" stop-opacity="0"/></radialGradient>',
         '<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1.1" '
         'fill="#5ee7f9" fill-opacity=".11"/></pattern>',
         '<filter id="glow" x="-30%" y="-200%" width="160%" height="500%"><feGaussianBlur stdDeviation="3" result="b"/>'
         '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
         f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="18"/></clipPath>']
    for tipo, cor in TIPOS.items():
        k = {"TÉCNICO": "t", "BACHARELADO": "b", "MBA": "m"}[tipo]
        o.append(f'<linearGradient id="g{k}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{cor}" '
                 f'stop-opacity=".55"/><stop offset="1" stop-color="{cor}"/></linearGradient>')
    o += ['</defs>',
          f'<g clip-path="url(#clip)"><rect width="{W}" height="{H}" fill="url(#bg)"/>',
          '<ellipse cx="200" cy="300" rx="320" ry="240" fill="url(#bloba)"/>',
          '<ellipse cx="780" cy="420" rx="360" ry="220" fill="url(#blobv)"/>',
          '<ellipse cx="520" cy="80" rx="420" ry="160" fill="url(#blobc)"/>',
          f'<rect width="{W}" height="{H}" fill="url(#dots)"/>',
          f'<rect x="12" y="12" width="{W - 24}" height="{H - 24}" rx="16" fill="none" stroke="#5ee7f9" stroke-opacity=".16"/>']

    # --- indicadores
    kpis = [("FORMAÇÕES", f"{len(CURSOS)}", f"{concl} concluídas", "#5ee7f9"),
            ("MBAs", f"{sum(1 for c in CURSOS if c[1] == 'MBA')}", "Lean · Dados · Analytics", "#a78bfa"),
            ("ANOS DE TRAJETÓRIA", f"{anos}", "desde 2015", "#fbbf24"),
            ("GRADUAÇÃO IA", f"{ia_pr * 100:.0f}%", "previsão 12/2028", "#5ee7f9")]
    kw, kg = (W - 72 - 3 * 14) / 4, 14
    for i, (rot, val, sub, cor) in enumerate(kpis):
        x, y = 36 + i * (kw + kg), 32
        t = .2 + i * .15
        o.append(f'<g opacity="1"><animate attributeName="opacity" values="0;0;1;1" keyTimes="{kt(t, .6)}" {SPL} {LOOP}/>'
                 f'<animateTransform attributeName="transform" type="translate" values="0 10;0 10;0 0;0 0" '
                 f'keyTimes="{kt(t, .6)}" {SPL} {LOOP}/>')
        o.append(f'<rect x="{x:.1f}" y="{y}" width="{kw:.1f}" height="84" rx="14" fill="url(#card)" '
                 f'stroke="#5ee7f9" stroke-opacity=".16"/>'
                 f'<rect x="{x + 16:.1f}" y="{y + 16}" width="3" height="52" rx="1.5" fill="{cor}"/>'
                 f'<text x="{x + 30:.1f}" y="{y + 30}" fill="#7fa8c4" font-size="10" letter-spacing="1.8">{rot}</text>'
                 f'<text x="{x + 30:.1f}" y="{y + 60}" fill="#f2fbff" font-size="26" font-weight="300" '
                 f'font-family="{MONO}">{val}</text>'
                 f'<text x="{x + 30:.1f}" y="{y + 74}" fill="#5d7f98" font-size="10.5">{sub}</text>')
        if i == 3:  # anel de progresso
            cx, cy, r = x + kw - 34, y + 46, 18
            c = 2 * 3.14159 * r
            o.append(f'<circle cx="{cx:.1f}" cy="{cy}" r="{r}" fill="none" stroke="#5ee7f9" stroke-opacity=".14" stroke-width="5"/>'
                     f'<circle cx="{cx:.1f}" cy="{cy}" r="{r}" fill="none" stroke="#5ee7f9" stroke-width="5" '
                     f'stroke-linecap="round" stroke-dasharray="{c * ia_pr:.1f} {c:.1f}" '
                     f'transform="rotate(-90 {cx:.1f} {cy})" filter="url(#glow)">'
                     f'<animate attributeName="stroke-dasharray" values="0 {c:.1f};0 {c:.1f};{c * ia_pr:.1f} {c:.1f};'
                     f'{c * ia_pr:.1f} {c:.1f}" keyTimes="{kt(t + .4, 1.2)}" {SPL} {LOOP}/></circle>')
        o.append('</g>')

    # --- eixo de anos
    YT, RH = 156, 58
    ybot = YT + 22 + RH * len(CURSOS)
    for a in range(Y0A, Y1A + 1):
        x = X(a * 12)
        fut = a > hoje.year
        o.append(f'<line x1="{x:.1f}" y1="{YT + 10}" x2="{x:.1f}" y2="{ybot}" stroke="#5ee7f9" '
                 f'stroke-opacity="{.04 if fut else .07}"/>')
        if a < Y1A:
            o.append(f'<text x="{x + (X(12) - X(0)) / 2:.1f}" y="{YT}" text-anchor="middle" '
                     f'fill="{"#3c5568" if fut else "#7fa8c4"}" font-size="10" font-family="{MONO}">{a}</text>')

    # --- linhas do Gantt
    for i, ((nome, tipo, ini, fim), (st, pr)) in enumerate(zip(CURSOS, status)):
        cor = TIPOS[tipo]
        gid = {"TÉCNICO": "gt", "BACHARELADO": "gb", "MBA": "gm"}[tipo]
        y = YT + 22 + i * RH
        t = 1.4 + i * .45
        if i % 2 == 0:
            o.append(f'<rect x="36" y="{y}" width="{W - 72}" height="{RH - 6}" rx="10" fill="#5ee7f9" fill-opacity=".03"/>')
        cy = y + (RH - 6) / 2
        o.append(f'<g opacity="1"><animate attributeName="opacity" values="0;0;1;1" keyTimes="{kt(t, .5)}" {SPL} {LOOP}/>')
        o.append(f'<rect x="48" y="{cy - 15}" width="3" height="30" rx="1.5" fill="{cor}"/>'
                 f'<text x="62" y="{cy - 2}" fill="#eef9ff" font-size="15" font-weight="600">{nome}</text>'
                 f'<text x="62" y="{cy + 15}" font-size="10.5" letter-spacing=".8" font-family="{MONO}">'
                 f'<tspan fill="{cor}" font-weight="700">{tipo}</tspan><tspan fill="#6f93ad">  {ini[5:]}/{ini[:4]} – '
                 f'{fim[5:]}/{fim[:4]}</tspan></text>')
        o.append('</g>')
        x1, x2 = X(mes(ini)), X(mes(fim) + 1)
        bw = x2 - x1
        andamento = st.startswith("EM")
        # trilho (previsão) para curso em andamento
        if andamento:
            o.append(f'<rect x="{x1:.1f}" y="{cy - 6}" width="{bw:.1f}" height="12" rx="6" fill="none" '
                     f'stroke="{cor}" stroke-opacity=".55" stroke-dasharray="4 4"/>')
        fw = bw * (pr if andamento else 1)
        o.append(f'<rect x="{x1:.1f}" y="{cy - 6}" width="{fw:.1f}" height="12" rx="6" fill="url(#{gid})" filter="url(#glow)">'
                 f'<animate attributeName="width" values="0;0;{fw:.1f};{fw:.1f}" keyTimes="{kt(t + .2, 1.1)}" {SPL} {LOOP}/>'
                 f'</rect>')
        # marco de conclusão
        mx = x2
        o.append(f'<g opacity="1"><animate attributeName="opacity" values="0;0;1;1" keyTimes="{kt(t + 1.2, .4)}" {SPL} {LOOP}/>'
                 f'<rect x="{mx - 5:.1f}" y="{cy - 5}" width="10" height="10" transform="rotate(45 {mx:.1f} {cy})" '
                 f'fill="#05080e" stroke="{cor}" stroke-width="1.6"{" stroke-dasharray=\"2 2\"" if andamento else ""}/>')
        # status
        chip_c = "#34d399" if st.startswith("CONCLUÍDO") else cor
        cw = len(st) * 6.4 + 20
        cxp = mx + 14 if mx + 14 + cw < RX + 4 else x1 - cw - 12
        o.append(f'<rect x="{cxp:.1f}" y="{cy - 10}" width="{cw:.1f}" height="20" rx="10" fill="{chip_c}" '
                 f'fill-opacity=".10" stroke="{chip_c}" stroke-opacity=".5"/>'
                 f'<text x="{cxp + cw / 2:.1f}" y="{cy + 3.6}" text-anchor="middle" fill="{chip_c}" font-size="9.5" '
                 f'font-weight="600" letter-spacing="1">{st}</text></g>')

    # --- linha de hoje
    xh = X(m_hoje + .5)
    o.append(f'<line x1="{xh:.1f}" y1="{YT + 10}" x2="{xh:.1f}" y2="{ybot}" stroke="#5ee7f9" stroke-width="1.4" '
             f'stroke-opacity=".8"/>'
             f'<circle cx="{xh:.1f}" cy="{ybot}" r="4" fill="#5ee7f9"><animate attributeName="r" values="3;6;3" dur="1.8s" '
             f'repeatCount="indefinite"/></circle>'
             f'<rect x="{xh - 52:.1f}" y="{ybot + 12}" width="104" height="22" rx="11" fill="#5ee7f9" fill-opacity=".12" '
             f'stroke="#5ee7f9" stroke-opacity=".5"/>'
             f'<text x="{xh:.1f}" y="{ybot + 27}" text-anchor="middle" fill="#d9f6ff" font-size="10.5" letter-spacing="1.4" '
             f'font-family="{MONO}">HOJE {hoje.month:02d}/{hoje.year}</text>')

    # --- legenda
    yl = H - 34
    lx = 48
    for tipo, cor in TIPOS.items():
        o.append(f'<rect x="{lx}" y="{yl - 8}" width="22" height="8" rx="4" fill="{cor}"/>'
                 f'<text x="{lx + 30}" y="{yl}" fill="#9dbbd0" font-size="11">{'MBA' if tipo == 'MBA' else tipo.title()}</text>')
        lx += 130
    o.append(f'<rect x="{lx}" y="{yl - 8}" width="22" height="8" rx="4" fill="none" stroke="#9dbbd0" '
             f'stroke-dasharray="3 3"/><text x="{lx + 30}" y="{yl}" fill="#9dbbd0" font-size="11">Previsão</text>')
    o.append('</g></svg>')
    return "\n".join(o)


def main():
    hoje = dt.date.fromisoformat(os.environ["HOJE"]) if os.environ.get("HOJE") else dt.date.today()
    with open(OUT, "w") as f:
        f.write(svg(hoje))
    print("OK formacao.svg", hoje)


if __name__ == "__main__":
    main()
