"""Painel de atividade no GitHub no estilo do portfólio (jairoanalytics-maker.github.io/jaironatanael).

Lê o calendário de contribuições (GraphQL com GITHUB_TOKEN; se falhar, a página
pública de contribuições) e gera assets/contrib/contribuicoes.svg, animado em loop.
Para testar localmente: CONTRIB_JSON=arquivo.json  ([{"date": "...", "count": n}, ...])
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request

USER = os.environ.get("GH_USER", "jairoanalytics-maker")
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "contrib", "contribuicoes.svg")
SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace"
CICLO = 14.0
LOOP = f'dur="{CICLO}s" repeatCount="indefinite"'
NIVEIS = ["#0c1a2b", "#1d3f6e", "#2a5a9c", "#4f8fe0", "#7ab2ff"]
MESES = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"]


def via_graphql():
    tok = os.environ.get("GITHUB_TOKEN")
    if not tok:
        return None
    q = ('{user(login:"%s"){contributionsCollection{contributionCalendar{weeks{contributionDays'
         '{date contributionCount}}}}}}' % USER)
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": q}).encode(),
                                 headers={"Authorization": f"bearer {tok}", "User-Agent": "contrib-svg"})
    d = json.load(urllib.request.urlopen(req, timeout=30))
    semanas = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [{"date": x["date"], "count": x["contributionCount"]} for w in semanas for x in w["contributionDays"]]


def via_html():
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions",
                                 headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode()
    ids = dict(re.findall(r'data-date="([\d-]+)"[^>]*?id="([^"]+)"', html))
    tips = {i: t for i, t in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)<', html)}
    dias = []
    for data, i in ids.items():
        m = re.match(r"\s*(\d+)", tips.get(i, ""))
        dias.append({"date": data, "count": int(m.group(1)) if m else 0})
    return sorted(dias, key=lambda x: x["date"])


def carregar():
    if os.environ.get("CONTRIB_JSON"):
        return json.load(open(os.environ["CONTRIB_JSON"]))
    for f in (via_graphql, via_html):
        try:
            d = f()
            if d:
                return d
        except Exception as e:  # noqa: BLE001
            print(f"{f.__name__} falhou: {e}", file=sys.stderr)
    return None


def nivel(c, mx):
    if c == 0:
        return 0
    q = c / max(mx, 1)
    return 1 if q <= .25 else 2 if q <= .5 else 3 if q <= .75 else 4


def stats(dias):
    total = sum(d["count"] for d in dias)
    ativos = sum(1 for d in dias if d["count"])
    maior = atual = run = 0
    for d in dias:
        run = run + 1 if d["count"] else 0
        maior = max(maior, run)
    hoje = dias[-1]
    i = len(dias) - 1
    if hoje["count"] == 0:  # o dia de hoje ainda pode estar em andamento
        i -= 1
    while i >= 0 and dias[i]["count"]:
        atual += 1
        i -= 1
    melhor = max(dias, key=lambda d: d["count"])
    return total, ativos, maior, atual, melhor


def semanais(dias, n=12):
    """total por semana nas últimas n semanas (para a minibarra)."""
    tot = []
    for k in range(n):
        fim = len(dias) - k * 7
        tot.append(sum(d["count"] for d in dias[max(0, fim - 7):fim]))
    return tot[::-1]


def svg(dias):
    """painel no estilo do portfólio: título com destaque em itálico, grade animada e cartões de números."""
    W, H = 1200, 492
    P, S = 19, 15                      # passo e tamanho das células
    primeiro = dt.date.fromisoformat(dias[0]["date"])
    off = (primeiro.weekday() + 1) % 7
    n_sem = (off + len(dias) + 6) // 7
    X0 = (W - n_sem * P) / 2 + 22
    Y0 = 188
    mx = max(d["count"] for d in dias) or 1
    total, ativos, maior, atual, melhor = stats(dias)
    AZUL = "#7ab2ff"

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="{SANS}" role="img" aria-label="Atividade no GitHub: {total} contribuições no último ano">',
         '<defs>',
         '<radialGradient id="gw" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
         'gradientTransform="translate(900 120) scale(620 360)"><stop offset="0" stop-color="#1d4f8f" stop-opacity=".30"/>'
         '<stop offset="1" stop-color="#1d4f8f" stop-opacity="0"/></radialGradient>',
         '<filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2.4" result="b"/>'
         '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
         '<linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7ab2ff" stop-opacity="0"/>'
         '<stop offset=".5" stop-color="#7ab2ff" stop-opacity=".14"/><stop offset="1" stop-color="#7ab2ff" stop-opacity="0"/>'
         '</linearGradient>',
         f'<clipPath id="pn"><rect width="{W}" height="{H}" rx="24"/></clipPath>',
         '</defs>',
         f'<g clip-path="url(#pn)"><rect width="{W}" height="{H}" fill="#04070d"/><rect width="{W}" height="{H}" fill="url(#gw)"/></g>',
         f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="23" fill="none" stroke="{AZUL}" stroke-opacity=".16" stroke-width="2"/>']

    # cabeçalho no estilo das seções do site
    o.append(f'<rect x="40" y="34" width="146" height="30" rx="15" fill="none" stroke="#9fc3f0" stroke-opacity=".3"/>'
             f'<path d="M58 44 l5 5 l-5 5 l-5 -5 Z" fill="{AZUL}"/>'
             f'<text x="72" y="54" font-family="{MONO}" font-size="13" fill="#9fc3f0">// atividade</text>')
    o.append(f'<text x="38" y="116" font-size="40" font-weight="300" letter-spacing="-1" fill="#f3f7fc">'
             f'Constância que vira <tspan fill="{AZUL}" font-style="italic" font-weight="500">resultado.</tspan></text>')
    o.append('<text x="40" y="148" font-size="16" fill="#8fa6c4">Contribuições no GitHub nos últimos 12 meses '
             '· atualizado diariamente</text>')
    o.append(f'<text x="{W - 40}" y="104" text-anchor="end" font-size="58" font-weight="300" fill="{AZUL}" '
             f'letter-spacing="-2">{total}</text>'
             f'<text x="{W - 40}" y="130" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2" '
             f'fill="#7d8ea6">CONTRIBUIÇÕES</text>')

    # meses e dias da semana
    ult = None
    for w in range(n_sem):
        idx = max(w * 7 - off, 0)
        if idx >= len(dias):
            break
        d = dt.date.fromisoformat(dias[idx]["date"])
        if d.month != ult:
            if ult is not None or d.day <= 7:
                o.append(f'<text x="{X0 + w * P:.1f}" y="{Y0 - 12}" font-family="{MONO}" font-size="11.5" '
                         f'fill="#5d7390">{MESES[d.month - 1].lower()}</text>')
            ult = d.month
    for r, nome in ((1, "seg"), (3, "qua"), (5, "sex")):
        o.append(f'<text x="{X0 - 12:.1f}" y="{Y0 + r * P + S - 3:.1f}" text-anchor="end" font-family="{MONO}" '
                 f'font-size="11" fill="#5d7390">{nome}</text>')

    # grade: semanas entram da esquerda para a direita; células ativas acendem em sequência
    alvo = None
    for w in range(n_sem):
        t = .3 + w * .04
        kt = f"0;{t / CICLO:.4f};{(t + .45) / CICLO:.4f};1"
        o.append(f'<g opacity="1"><animate attributeName="opacity" values="0;0;1;1" keyTimes="{kt}" {LOOP}/>')
        for r in range(7):
            i = w * 7 + r - off
            if i < 0 or i >= len(dias):
                continue
            c = dias[i]["count"]
            lv = nivel(c, mx)
            x, y = X0 + w * P, Y0 + r * P
            data = dt.date.fromisoformat(dias[i]["date"]).strftime("%d/%m/%Y")
            if dias[i]["date"] == melhor["date"] and c:
                alvo = (x + S / 2, y + S / 2)
            if lv == 0:
                o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{S}" height="{S}" rx="4" fill="#0c1626" '
                         f'stroke="#9fc3f0" stroke-opacity=".07"><title>sem contribuições em {data}</title></rect>')
                continue
            bt = t + .5
            o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{S}" height="{S}" rx="4" fill="{NIVEIS[lv]}"'
                     f'{" filter=\"url(#glow)\"" if lv >= 3 else ""}><title>{c} contribuiç'
                     f'{"ão" if c == 1 else "ões"} em {data}</title>'
                     f'<animate attributeName="fill" values="{NIVEIS[lv]};{NIVEIS[lv]};#f3f7fc;{NIVEIS[lv]};{NIVEIS[lv]}" '
                     f'keyTimes="0;{bt / CICLO:.4f};{(bt + .18) / CICLO:.4f};{(bt + .7) / CICLO:.4f};1" {LOOP}/></rect>')
        o.append('</g>')

    # varredura de luz e destaque do melhor dia
    gw = n_sem * P
    o.append(f'<clipPath id="gr"><rect x="{X0 - 4:.0f}" y="{Y0 - 6}" width="{gw + 4:.0f}" height="{7 * P + 6}"/></clipPath>'
             f'<rect x="{X0 - 140:.0f}" y="{Y0 - 6}" width="140" height="{7 * P + 6}" fill="url(#sweep)" clip-path="url(#gr)">'
             f'<animate attributeName="x" values="{X0 - 140:.0f};{X0 - 140:.0f};{X0 + gw:.0f};{X0 + gw:.0f}" '
             f'keyTimes="0;{5 / CICLO:.4f};{9 / CICLO:.4f};1" {LOOP}/></rect>')
    if alvo:
        ax, ay = alvo
        o.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="10" fill="none" stroke="{AZUL}" stroke-width="1.6">'
                 f'<animate attributeName="r" values="9;17" dur="2s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values=".9;0" dur="2s" repeatCount="indefinite"/></circle>')

    # cartões de números (como os do site) + minibarras das últimas semanas
    yk, ch, gap = Y0 + 7 * P + 36, 92, 14
    cw = (W - 80 - 4 * gap) / 5
    kpis = [("CONTRIBUIÇÕES", f"{total}", AZUL), ("DIAS ATIVOS", f"{ativos}", "#f3f7fc"),
            ("MAIOR SEQUÊNCIA", f"{maior} {'dia' if maior == 1 else 'dias'}", "#f3f7fc"),
            ("MELHOR DIA", (f"{melhor['count']} · {dt.date.fromisoformat(melhor['date']).strftime('%d/%m')}"
                            if melhor["count"] else "—"), "#f3f7fc")]
    for k, (rot, val, cor) in enumerate(kpis):
        x = 40 + k * (cw + gap)
        o.append(f'<rect x="{x:.0f}" y="{yk}" width="{cw:.0f}" height="{ch}" rx="14" fill="#0b1422" '
                 f'stroke="#9fc3f0" stroke-opacity=".12"/>'
                 f'<text x="{x + 18:.0f}" y="{yk + 32}" font-family="{MONO}" font-size="11" letter-spacing="1.5" '
                 f'fill="#7d8ea6">{rot}</text><text x="{x + 18:.0f}" y="{yk + 68}" font-size="26" font-weight="600" '
                 f'fill="{cor}">{val}</text>')
    x = 40 + 4 * (cw + gap)
    sem = semanais(dias)
    smx = max(sem) or 1
    o.append(f'<rect x="{x:.0f}" y="{yk}" width="{cw:.0f}" height="{ch}" rx="14" fill="#0b1422" stroke="#9fc3f0" '
             f'stroke-opacity=".12"/><text x="{x + 18:.0f}" y="{yk + 32}" font-family="{MONO}" font-size="11" '
             f'letter-spacing="1.5" fill="#7d8ea6">ÚLTIMAS 12 SEM.</text>')
    bw = (cw - 36 - 11 * 4) / 12
    for k, v in enumerate(sem):
        h = max(3, v / smx * 34)
        bx, by = x + 18 + k * (bw + 4), yk + ch - 16 - h
        o.append(f'<rect x="{bx:.1f}" y="{yk + ch - 16 - 3:.1f}" width="{bw:.1f}" height="3" rx="1.5" fill="{AZUL}" '
                 f'fill-opacity="{.35 if v == 0 else .9}"><animate attributeName="height" values="3;3;{h:.1f};{h:.1f}" '
                 f'keyTimes="0;{(1 + k * .08) / CICLO:.4f};{(1.6 + k * .08) / CICLO:.4f};1" {LOOP}/>'
                 f'<animate attributeName="y" values="{yk + ch - 19:.1f};{yk + ch - 19:.1f};{by:.1f};{by:.1f}" '
                 f'keyTimes="0;{(1 + k * .08) / CICLO:.4f};{(1.6 + k * .08) / CICLO:.4f};1" {LOOP}/></rect>')

    # legenda
    lx = W - 40 - 40 - 5 * 19
    ly = Y0 + 7 * P + 6
    o.append(f'<text x="{lx - 10}" y="{ly + 11}" text-anchor="end" font-family="{MONO}" font-size="11" fill="#5d7390">menos</text>')
    for k, cor in enumerate(NIVEIS):
        o.append(f'<rect x="{lx + k * 19}" y="{ly}" width="14" height="14" rx="4" fill="{cor}"/>')
    o.append(f'<text x="{lx + 5 * 19 + 4}" y="{ly + 11}" font-family="{MONO}" font-size="11" fill="#5d7390">mais</text>')
    o.append('</svg>')
    return "\n".join(o)


def main():
    dias = carregar()
    if not dias:
        print("Sem dados de contribuição; mantendo o SVG anterior.")
        return
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(svg(dias))
    print(f"OK: {sum(d['count'] for d in dias)} contribuições, {len(dias)} dias")


if __name__ == "__main__":
    main()
