"""Selos de certificação no perfil.

Lê certificados.yml do repositório Certificacoes (público), desenha um selo por
certificado em assets/selos/ e reescreve a seção entre os marcadores
<!-- CERTS:START --> e <!-- CERTS:END --> do README.

Uso:  python .github/scripts/cert_badges.py            (baixa o YAML do GitHub)
      CERTS_YML=/caminho/certificados.yml python ...  (usa um arquivo local)
"""
import html, os, re, sys, unicodedata, urllib.request

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "selos")
REPO = "https://github.com/jairoanalytics-maker/Certificacoes"
RAW = "https://raw.githubusercontent.com/jairoanalytics-maker/Certificacoes/main/certificados.yml"
SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
PER_ROW = 9

# cor e nome curto por instituição (só cores, sem logotipos)
INST = [
    ("itaú", "ITAÚ · DIO", "#ff7a1a"),
    ("dio", "DIO", "#b26bff"),
    ("fm2s", "FM2S", "#f5b942"),
    ("fgv", "FGV", "#3b9eff"),
    ("wolfram", "WOLFRAM U", "#ff5a4a"),
    ("helsinki", "UNIV. HELSINKI", "#7c83ff"),
]
ESPECIAL = {"green belt": "#3fdc6a"}  # cor própria para alguns títulos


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


def badge_svg(c, i):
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
    delay = 0.1 + (i % PER_ROW) * 0.12 + (i // PER_ROW) * 0.25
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
    tags = []
    for i, c in enumerate(certs):
        s = slug(c.get("curto") or c.get("titulo", "")) or f"cert-{i}"
        open(os.path.join(OUT, f"{s}.svg"), "w", encoding="utf-8").write(badge_svg(c, i))
        link = c.get("link_validacao") or f'{REPO}/blob/main/{c["arquivo"]}'.replace(" ", "%20")
        alt = html.escape(f'{c.get("titulo", "")} — {c.get("instituicao", "")}')
        tags.append(f'<a href="{link}"><img src="./assets/selos/{s}.svg" width="9%" alt="{alt}" title="{alt}"/></a>')
    n = len(certs)
    open(os.path.join(OUT, "ver-todas.svg"), "w").write(mais_svg(n, 0.1 + (n % PER_ROW) * 0.12 + (n // PER_ROW) * 0.25))
    tags.append(f'<a href="{REPO}"><img src="./assets/selos/ver-todas.svg" width="9%" alt="Ver todas as certificações"/></a>')
    rows = ["\n".join(tags[k:k + PER_ROW]) for k in range(0, len(tags), PER_ROW)]
    block = ("<!-- CERTS:START -->\n<a name=\"certificacoes\"><picture><source media=\"(prefers-color-scheme: light)\" srcset=\"./assets/titulos/certificacoes-claro.svg\"/><img src=\"./assets/titulos/certificacoes.svg\" width=\"100%\" alt=\"Certificações\"/></picture></a>\n\n<div align=\"center\">\n\n"
             + "\n<br/>\n".join(rows) +
             "\n\n<sub>Clique em um selo para abrir o certificado ou o link oficial de verificação.</sub>\n\n</div>\n<!-- CERTS:END -->")
    readme = os.path.join(ROOT, "README.md")
    md = open(readme, encoding="utf-8").read()
    md = re.sub(r"<!-- CERTS:START -->.*?<!-- CERTS:END -->", lambda m: block, md, flags=re.S)
    open(readme, "w", encoding="utf-8").write(md)
    print(n, "selos")


if __name__ == "__main__":
    main()
