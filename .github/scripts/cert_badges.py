"""Selos de certificação no perfil.

Lê certificados.yml do repositório Certificacoes (público), desenha um selo por
certificado em assets/selos/ e reescreve a seção entre os marcadores
<!-- CERTS:START --> e <!-- CERTS:END --> do README.

Uso:  python .github/scripts/cert_badges.py            (baixa o YAML do GitHub)
      CERTS_YML=/caminho/certificados.yml python ...  (usa um arquivo local)
"""
import html, os, re, sys, unicodedata, urllib.request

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


def wrap(text, maxc, maxl=3):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= maxc:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    lines = [l for l in lines if l]
    if len(lines) > maxl:
        lines = lines[:maxl]
        lines[-1] = lines[-1][: maxc - 1] + "…"
    return lines


def carga(c):
    if c.get("carga"):
        return str(c["carga"])
    return f'{c["horas"]} HORAS' if c.get("horas") and int(c["horas"]) > 1 else (f'{c["horas"]} HORA' if c.get("horas") else "")


def medal(cx, cy, r, color):
    """anel com 24 dentes (selo) + aro interno."""
    import math
    pts = []
    n = 24
    for k in range(2 * n):
        a = math.pi * k / n - math.pi / 2
        rr = r if k % 2 == 0 else r - 5
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return (f'<polygon points="{" ".join(pts)}" fill="url(#ring)" stroke="{color}" stroke-opacity="0.9" stroke-width="1.2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r - 11}" fill="url(#core)" stroke="{color}" stroke-opacity="0.55" stroke-width="1.5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r - 16}" fill="none" stroke="#ffffff" stroke-opacity="0.07" stroke-width="1"/>')


def badge_svg(c, i, t0=0.1):
    W = H = 200
    short, color = inst_info(c)
    title = c.get("curto") or c.get("titulo", "")
    lines = wrap(title, 13 if len(title) > 22 else 14)
    fs = 17 if len(lines) <= 2 else 15
    cy0 = 96 - (len(lines) - 1) * (fs + 2) / 2
    tl = "".join(
        f'<text x="100" y="{cy0 + k * (fs + 2) + fs * 0.35:.1f}" text-anchor="middle" fill="#f2faff" '
        f'font-family="{SANS}" font-size="{fs}" font-weight="700">{html.escape(l)}</text>'
        for k, l in enumerate(lines))
    cg = carga(c).upper()
    delay = t0 + (i % PER_ROW) * 0.12 + (i // PER_ROW) * 0.25
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(c.get("titulo", ""))}">
<defs>
  <linearGradient id="tile" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#142538"/><stop offset="1" stop-color="#0a131f"/></linearGradient>
  <radialGradient id="core" cx="0.5" cy="0.35" r="0.75"><stop offset="0" stop-color="#1b3047"/><stop offset="1" stop-color="#08111c"/></radialGradient>
  <linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{color}" stop-opacity="0.95"/>
    <stop offset="0.5" stop-color="{color}" stop-opacity="0.45"/><stop offset="1" stop-color="{color}" stop-opacity="0.9"/></linearGradient>
  <linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset="0.5" stop-color="#fff" stop-opacity="0.22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="5"/></filter>
  <clipPath id="t"><rect x="4" y="4" width="192" height="192" rx="22"/></clipPath>
</defs>
<g opacity="0" transform="translate(0 10)">
  <animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" dur="0.7s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.22 0.8 0.3 1"/>
  <animateTransform attributeName="transform" type="translate" from="0 10" to="0 0" begin="{delay:.2f}s" dur="0.7s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.22 0.8 0.3 1"/>
  <rect x="4" y="4" width="192" height="192" rx="22" fill="url(#tile)" stroke="{color}" stroke-opacity="0.35" stroke-width="1.4"/>
  <circle cx="100" cy="92" r="60" fill="{color}" opacity="0.22" filter="url(#glow)"/>
  {medal(100, 92, 74, color)}
  <text x="100" y="{cy0 - fs - 6:.1f}" text-anchor="middle" fill="{color}" font-family="{SANS}" font-size="10.5" font-weight="700" letter-spacing="1.8">{html.escape(short)}</text>
  {tl}
  <path d="M46 160 h108 l-7 11 7 11 H46 l7-11z" fill="{color}"/>
  <text x="100" y="175.5" text-anchor="middle" fill="#08111c" font-family="{SANS}" font-size="11.5" font-weight="800" letter-spacing="1.2">{html.escape(cg)}</text>
  <g clip-path="url(#t)"><rect x="-90" y="0" width="70" height="200" fill="url(#sh)" transform="skewX(-18)">
    <animate attributeName="x" values="-90;260;260" keyTimes="0;0.25;1" dur="8s" begin="{delay + 1.2:.2f}s" repeatCount="indefinite"/></rect></g>
</g>
</svg>
'''


def mais_svg(n, delay):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200" role="img" aria-label="Ver todas as certificações">
<defs><linearGradient id="tile" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#142538"/><stop offset="1" stop-color="#0a131f"/></linearGradient></defs>
<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" dur="0.7s" fill="freeze"/>
  <rect x="4" y="4" width="192" height="192" rx="22" fill="url(#tile)" stroke="#67e8f9" stroke-opacity="0.6" stroke-width="1.4" stroke-dasharray="6 6"/>
  <circle cx="100" cy="78" r="30" fill="none" stroke="#67e8f9" stroke-width="2.4"/>
  <path d="M88 78h24M102 68l10 10-10 10" fill="none" stroke="#67e8f9" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
  <text x="100" y="138" text-anchor="middle" fill="#f2faff" font-family="{SANS}" font-size="16" font-weight="700">Ver todas</text>
  <text x="100" y="160" text-anchor="middle" fill="#7dd3fc" font-family="{SANS}" font-size="12.5" letter-spacing="1.2">{n} CERTIFICAÇÕES</text>
</g>
</svg>
'''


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
    ativos = [g for g in grupos if any((grupo_de(c) if grupo_de(c) in conhecidos else "outros") == g[0] for c in certs)]
    for gid, label, color, icone in grupos:
        items = [c for c in certs if (grupo_de(c) if grupo_de(c) in conhecidos else "outros") == gid]
        if not items:
            continue
        open(os.path.join(OUT, f"grupo-{gid}.svg"), "w", encoding="utf-8").write(grupo_svg(label, color, icone, len(items), t))
        tags = []
        for i, c in enumerate(items):
            s = slug(c.get("curto") or c.get("titulo", "")) or f"cert-{gid}-{i}"
            open(os.path.join(OUT, f"{s}.svg"), "w", encoding="utf-8").write(badge_svg(c, i, t + 0.3))
            link = f'{REPO}/blob/main/{c["arquivo"]}'.replace(" ", "%20")
            alt = html.escape(f'{c.get("titulo", "")} — {c.get("instituicao", "")}')
            tags.append(f'<a href="{link}"><img src="./assets/selos/{s}.svg" width="9%" alt="{alt}" title="{alt}"/></a>')
        if gid == ativos[-1][0]:
            open(os.path.join(OUT, "ver-todas.svg"), "w").write(mais_svg(n, t + 0.3 + len(items) * 0.12))
            tags.append(f'<a href="{REPO}"><img src="./assets/selos/ver-todas.svg" width="9%" alt="Ver todas as certificações"/></a>')
        rows = ["\n".join(tags[k:k + PER_ROW]) for k in range(0, len(tags), PER_ROW)]
        partes.append(f'<img src="./assets/selos/grupo-{gid}.svg" width="100%" alt="{NOME[gid]}"/>\n\n'
                      + "\n<br/>\n".join(rows))
        t += 0.45
    block = ("<!-- CERTS:START -->\n<a name=\"certificacoes\"><img src=\"./assets/titulos/certificacoes.svg\" width=\"100%\" alt=\"Certificações\"/></a>\n\n<div align=\"center\">\n\n"
             + "\n\n<br/>\n\n".join(partes) +
             "\n\n<sub>Clique em um selo para abrir o arquivo do certificado. Links oficiais de validação ficam na lista completa do repositório.</sub>\n\n</div>\n<!-- CERTS:END -->")
    readme = os.path.join(ROOT, "README.md")
    md = open(readme, encoding="utf-8").read()
    md = re.sub(r"<!-- CERTS:START -->.*?<!-- CERTS:END -->", lambda m: block, md, flags=re.S)
    open(readme, "w", encoding="utf-8").write(md)
    print(n, "selos")


if __name__ == "__main__":
    main()
