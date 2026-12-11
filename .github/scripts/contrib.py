"""Gráfico de contribuições do GitHub em azul/ciano (estilo HUD do perfil).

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


def svg(dias):
    W, H = 960, 318
    X0, Y0, P, S = 74, 112, 16, 12.5
    # monta semanas começando no domingo
    primeiro = dt.date.fromisoformat(dias[0]["date"])
    off = (primeiro.weekday() + 1) % 7
    mx = max(d["count"] for d in dias) or 1
    total, ativos, maior, atual, melhor = stats(dias)
    n_sem = (off + len(dias) + 6) // 7

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="{SANS}" role="img" aria-label="Contribuições no GitHub: {total} no último ano">',
         '<defs>',
         '<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05080e"/>'
         '<stop offset="1" stop-color="#020408"/></linearGradient>',
         '<linearGradient id="card" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1b2c" stop-opacity=".50"/>'
         '<stop offset="1" stop-color="#07101b" stop-opacity=".38"/></linearGradient>',
         '<radialGradient id="blobc"><stop offset="0" stop-color="#5b9cf0" stop-opacity=".22"/>'
         '<stop offset="1" stop-color="#5b9cf0" stop-opacity="0"/></radialGradient>',
         '<radialGradient id="blobb"><stop offset="0" stop-color="#2f6fc0" stop-opacity=".22"/>'
         '<stop offset="1" stop-color="#2f6fc0" stop-opacity="0"/></radialGradient>',
         '<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1.1" '
         'fill="#7ab2ff" fill-opacity=".12"/></pattern>',
         '<filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2.6" result="b"/>'
         '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
         '<linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7ab2ff" stop-opacity="0"/>'
         '<stop offset=".5" stop-color="#7ab2ff" stop-opacity=".16"/><stop offset="1" stop-color="#7ab2ff" stop-opacity="0"/>'
         '</linearGradient>',
         f'<clipPath id="clip"><rect x="0" y="0" width="{W}" height="{H}" rx="18"/></clipPath>',
         '</defs>',
         f'<g clip-path="url(#clip)"><rect width="{W}" height="{H}" fill="url(#bg)"/>',
         f'<ellipse cx="180" cy="120" rx="360" ry="200" fill="url(#blobc)"/>',
         f'<ellipse cx="820" cy="260" rx="380" ry="200" fill="url(#blobb)"/>',
         f'<rect width="{W}" height="{H}" fill="url(#dots)"/>',
         f'<rect x="12" y="12" width="{W - 24}" height="{H - 24}" rx="16" fill="url(#card)" '
         'stroke="#7ab2ff" stroke-opacity=".16"/>']

    # cabeçalho
    o.append(f'<circle cx="38" cy="44" r="4" fill="#7ab2ff" filter="url(#glow)">'
             f'<animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>')
    o.append(f'<text x="52" y="49" fill="#f3f7fc" font-size="15" font-weight="600" letter-spacing="2.4">'
             f'ATIVIDADE NO GITHUB</text>')
    o.append(f'<text x="52" y="69" fill="#8fa6c4" font-size="11.5" letter-spacing=".6">'
             f'Contribuições dos últimos 12 meses · atualizado diariamente</text>')
    o.append(f'<text x="{W - 36}" y="58" text-anchor="end" fill="#7ab2ff" font-size="34" font-weight="300" '
             f'font-family="{MONO}" filter="url(#glow)">{total}</text>')
    o.append(f'<text x="{W - 36}" y="76" text-anchor="end" fill="#8fa6c4" font-size="10" letter-spacing="1.6">'
             f'CONTRIBUIÇÕES</text>')

    # meses e dias
    ult_mes = None
    for w in range(n_sem):
        idx = w * 7 - off
        idx = max(idx, 0)
        if idx >= len(dias):
            break
        d = dt.date.fromisoformat(dias[idx]["date"])
        if d.month != ult_mes and (w * 7 - off) >= -6:
            if ult_mes is not None or d.day <= 7:
                o.append(f'<text x="{X0 + w * P:.1f}" y="{Y0 - 10}" fill="#8fa6c4" font-size="10" '
                         f'letter-spacing="1">{MESES[d.month - 1]}</text>')
            ult_mes = d.month
    for r, nome in ((1, "SEG"), (3, "QUA"), (5, "SEX")):
        o.append(f'<text x="{X0 - 12}" y="{Y0 + r * P + S - 2:.1f}" text-anchor="end" fill="#5d7390" '
                 f'font-size="9.5" letter-spacing="1">{nome}</text>')

    # grade: cada semana entra da esquerda para a direita, em loop
    for w in range(n_sem):
        t = .4 + w * .045
        kt = f"0;{t / CICLO:.4f};{(t + .5) / CICLO:.4f};1"
        o.append(f'<g opacity="1"><animate attributeName="opacity" values="0;0;1;1" keyTimes="{kt}" {LOOP}/>')
        for r in range(7):
            i = w * 7 + r - off
            if i < 0 or i >= len(dias):
                continue
            c = dias[i]["count"]
            lv = nivel(c, mx)
            x, y = X0 + w * P, Y0 + r * P
            extra = ' filter="url(#glow)"' if lv >= 3 else ""
            stroke = ' stroke="#7ab2ff" stroke-opacity=".07"' if lv == 0 else ""
            op = ' fill-opacity=".7"' if lv == 0 else ""
            data = dt.date.fromisoformat(dias[i]["date"]).strftime("%d/%m/%Y")
            o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{S}" height="{S}" rx="3.2" fill="{NIVEIS[lv]}"'
                     f'{op}{stroke}{extra}><title>{c} contribuiç{"ão" if c == 1 else "ões"} em {data}</title>')
            if lv:
                bt = t + .55
                o.append(f'<animate attributeName="fill" values="{NIVEIS[lv]};{NIVEIS[lv]};#f3f7fc;{NIVEIS[lv]};'
                         f'{NIVEIS[lv]}" keyTimes="0;{bt / CICLO:.4f};{(bt + .2) / CICLO:.4f};'
                         f'{(bt + .7) / CICLO:.4f};1" {LOOP}/>')
            o.append('</rect>')
        o.append('</g>')

    # luz de varredura
    gw = n_sem * P
    o.append(f'<rect x="{X0 - 120}" y="{Y0 - 6}" width="120" height="{7 * P + 8}" fill="url(#sweep)">'
             f'<animate attributeName="x" values="{X0 - 120};{X0 - 120};{X0 + gw};{X0 + gw}" '
             f'keyTimes="0;{5 / CICLO:.4f};{9 / CICLO:.4f};1" {LOOP}/></rect>')

    # indicadores
    yk = Y0 + 7 * P + 34
    o.append(f'<line x1="32" y1="{yk - 18}" x2="{W - 32}" y2="{yk - 18}" stroke="#7ab2ff" stroke-opacity=".10"/>')
    kpis = [("DIAS ATIVOS", f"{ativos}"), ("MAIOR SEQUÊNCIA", f"{maior} {'dia' if maior == 1 else 'dias'}"),
            ("SEQUÊNCIA ATUAL", f"{atual} {'dia' if atual == 1 else 'dias'}"),
            ("MELHOR DIA", f"{melhor['count']} · {dt.date.fromisoformat(melhor['date']).strftime('%d/%m')}"
             if melhor["count"] else "—")]
    for k, (rot, val) in enumerate(kpis):
        x = 40 + k * 160
        o.append(f'<text x="{x}" y="{yk + 4}" fill="#5d7390" font-size="9.5" letter-spacing="1.4">{rot}</text>')
        o.append(f'<text x="{x}" y="{yk + 28}" fill="#f3f7fc" font-size="19" font-weight="300" '
                 f'font-family="{MONO}">{val}</text>')
    # legenda
    lx = W - 40 - 5 * 17 - 70
    o.append(f'<text x="{lx}" y="{yk + 25}" text-anchor="end" fill="#5d7390" font-size="10">Menos</text>')
    for k, cor in enumerate(NIVEIS):
        o.append(f'<rect x="{lx + 8 + k * 17}" y="{yk + 15}" width="{S}" height="{S}" rx="3.2" fill="{cor}"'
                 f'{" filter=\"url(#glow)\"" if k >= 3 else ""}/>')
    o.append(f'<text x="{lx + 8 + 5 * 17 + 4}" y="{yk + 25}" fill="#5d7390" font-size="10">Mais</text>')
    o.append('</g></svg>')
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
