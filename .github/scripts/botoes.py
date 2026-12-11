"""Botões do perfil no estilo do portfólio (jairoanalytics-maker.github.io/jaironatanael).

O GitHub não permite efeito ao passar o mouse, então cada botão tem uma microanimação
própria em loop: a seta "cutuca", um brilho atravessa e o ponto de status pulsa.

Rodar:  python .github/scripts/botoes.py      → assets/botoes/*.svg
O botão de visitas é redesenhado por update_visitas.py (usa visitas() daqui).
"""
import html
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(AQUI, "..", ".."))
OUT = os.path.join(ROOT, "assets", "botoes")
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
AZUL, CLARO, ESCURO, TEXTO, BORDA = "#7ab2ff", "#f3f7fc", "#0b1422", "#e6eef8", "#9fc3f0"
H = 52

ICONES = {  # 24x24, traço
    "seta": '<path d="M7 17L17 7M9 7h8v8"/>',
    "maleta": '<rect x="3" y="7.5" width="18" height="12" rx="2.2"/><path d="M9 7.5V5.8A1.8 1.8 0 0 1 10.8 4h2.4A1.8 1.8 0 0 1 15 5.8v1.7M3 12.5h18"/>',
    "codigo": '<path d="M8.5 7L3.5 12l5 5M15.5 7l5 5-5 5"/>',
    "carta": '<rect x="3" y="5.5" width="18" height="13" rx="2.2"/><path d="M3.8 7l8.2 6 8.2-6"/>',
    "conversa": '<path d="M4.5 19.5l1.2-3.6A8 8 0 1 1 8.6 18.7z"/><path d="M9 10.5c.3 1.8 2.6 4 4.5 4.3l1.2-1.2 1.8.9"/>',
    "olho": '<path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="3.2"/>',
    "pasta": '<path d="M3 7.5A1.5 1.5 0 0 1 4.5 6h4.3l2 2h8.7A1.5 1.5 0 0 1 21 9.5v8A1.5 1.5 0 0 1 19.5 19h-15A1.5 1.5 0 0 1 3 17.5z"/>',
    "baixo": '<path d="M7 10l5 5 5-5"/>',
}


def largura(texto, tam=17, mono=False):
    return len(texto) * tam * (.6 if mono else .56)


def glifo(nome, x, y, tam, cor, larg=2):
    k = tam / 24
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.3f})" fill="none" stroke="{cor}" '
            f'stroke-width="{larg / k:.2f}" stroke-linecap="round" stroke-linejoin="round">{ICONES[nome]}</g>')


def brilho(W, cor="#ffffff", op=".55", atraso=0, dur=5):
    return (f'<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{cor}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{cor}" stop-opacity="{op}"/><stop offset="1" stop-color="{cor}" stop-opacity="0"/>'
            f'</linearGradient>', f'<rect x="-80" y="0" width="56" height="{H}" fill="url(#sh)" transform="skewX(-20)">'
            f'<animate attributeName="x" values="-80;{W + 40};{W + 40}" keyTimes="0;.28;1" dur="{dur}s" '
            f'begin="{atraso}s" repeatCount="indefinite"/></rect>')


def cutuca(conteudo, dx=2.5, dy=-2.5, atraso=0):
    """a seta avança e volta, como no hover do site."""
    return (f'<g>{conteudo}<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;{dx} {dy};0 0;0 0" keyTimes="0;.12;.24;1" dur="3.2s" begin="{atraso}s" '
            f'repeatCount="indefinite" calcMode="spline" keySplines=".3 0 .2 1;.3 0 .2 1;0 0 1 1"/></g>')


def svg(W, corpo, defs="", rotulo=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H}" viewBox="0 0 {W:.0f} {H}" '
            f'font-family="{SANS}" role="img" aria-label="{html.escape(rotulo)}">'
            f'<defs>{defs}<clipPath id="c"><rect x="1" y="1" width="{W - 2:.0f}" height="{H - 2}" rx="{H / 2 - 1}"/>'
            f'</clipPath></defs>{corpo}</svg>\n')


def primario(texto, atraso=0):
    """pílula clara com seta num círculo escuro (como 'Fale comigo' / 'Ler carta')."""
    tw = largura(texto)
    W = 30 + tw + 16 + 34 + 10
    dsh, sh = brilho(W, "#7ab2ff", ".35", atraso)
    cx = W - 9 - 17
    seta = cutuca(glifo("seta", cx - 8, H / 2 - 8, 16, CLARO, 2.2), atraso=atraso)
    corpo = (f'<rect x="1" y="1" width="{W - 2:.0f}" height="{H - 2}" rx="{H / 2 - 1}" fill="url(#bg)"/>'
             f'<g clip-path="url(#c)">{sh}</g>'
             f'<text x="28" y="{H / 2 + 6}" font-size="17" font-weight="600" fill="#0b1422">{html.escape(texto)}</text>'
             f'<circle cx="{cx}" cy="{H / 2}" r="17" fill="#0b1422"/>{seta}')
    bg = ('<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/>'
          '<stop offset="1" stop-color="#cfe2ff"/></linearGradient>')
    return svg(W, corpo, bg + dsh, texto)


def secundario(texto, icone=None, cor=AZUL, atraso=0):
    """pílula escura com borda fina; ícone colorido opcional à esquerda."""
    tw = largura(texto)
    ix = 22 if icone else 0
    W = 28 + (ix + 10 if icone else 0) + tw + 28
    dsh, sh = brilho(W, "#ffffff", ".10", atraso, 6)
    ic = glifo(icone, 24, H / 2 - 10, 20, cor) if icone else ""
    tx = 28 + (ix + 10 if icone else 0)
    corpo = (f'<rect x="1" y="1" width="{W - 2:.0f}" height="{H - 2}" rx="{H / 2 - 1}" fill="{ESCURO}" '
             f'stroke="{BORDA}" stroke-opacity=".28" stroke-width="1.4"/>'
             f'<g clip-path="url(#c)">{sh}</g>{ic}'
             f'<text x="{tx}" y="{H / 2 + 6}" font-size="17" font-weight="600" fill="{TEXTO}">{html.escape(texto)}</text>')
    return svg(W, corpo, dsh, texto)


def disclosure(texto, icone, cor=AZUL):
    """botão para abrir uma lista (summary): ícone, texto e seta para baixo que balança."""
    tw = largura(texto)
    W = 28 + 30 + tw + 16 + 24 + 22
    ic = glifo(icone, 24, H / 2 - 10, 20, cor)
    seta = (f'<g>{glifo("baixo", W - 44, H / 2 - 9, 18, TEXTO)}<animateTransform attributeName="transform" '
            f'type="translate" values="0 0;0 3;0 0" dur="1.8s" repeatCount="indefinite" calcMode="spline" '
            f'keySplines=".45 0 .55 1;.45 0 .55 1"/></g>')
    corpo = (f'<rect x="1" y="1" width="{W - 2:.0f}" height="{H - 2}" rx="{H / 2 - 1}" fill="{ESCURO}" '
             f'stroke="{cor}" stroke-opacity=".45" stroke-width="1.4"/>{ic}'
             f'<text x="58" y="{H / 2 + 6}" font-size="17" font-weight="600" fill="{TEXTO}">{html.escape(texto)}</text>{seta}')
    return svg(W, corpo, "", texto)


def visitas(total, out_dir=None):
    """contador de visitas: ponto verde pulsando, olho, rótulo em mono e o número em azul."""
    n = f"{total:,}".replace(",", ".")
    W = 24 + 12 + 14 + 22 + largura("VISITAS", 13, True) + 14 + largura(n, 18) + 26
    corpo = (f'<rect x="1" y="1" width="{W - 2:.0f}" height="{H - 2}" rx="{H / 2 - 1}" fill="{ESCURO}" '
             f'stroke="{BORDA}" stroke-opacity=".28" stroke-width="1.4"/>'
             f'<circle cx="26" cy="{H / 2}" r="5" fill="#4ade80"><animate attributeName="opacity" values="1;.3;1" '
             f'dur="1.8s" repeatCount="indefinite"/></circle>'
             f'<circle cx="26" cy="{H / 2}" r="5" fill="none" stroke="#4ade80"><animate attributeName="r" values="5;11" '
             f'dur="1.8s" repeatCount="indefinite"/><animate attributeName="opacity" values=".7;0" dur="1.8s" '
             f'repeatCount="indefinite"/></circle>'
             + glifo("olho", 44, H / 2 - 10, 20, AZUL) +
             f'<text x="74" y="{H / 2 + 5}" font-family="{MONO}" font-size="13" letter-spacing="2" fill="#8fa6c4">VISITAS</text>'
             f'<text x="{74 + largura("VISITAS", 13, True) + 16:.0f}" y="{H / 2 + 6.5}" font-size="18" font-weight="700" '
             f'fill="{AZUL}">{n}</text>')
    s = svg(W, corpo, "", f"{n} visitas ao perfil")
    if out_dir:
        open(os.path.join(out_dir, "btn-visitas.svg"), "w").write(s)
    return s


# botões fixos do perfil: arquivo, função, argumentos
BOTOES = [
    ("carta", primario, ("Ler carta de apresentação",)),
    ("contato", secundario, ("Entrar em contato",)),
    ("linkedin", secundario, ("LinkedIn", "maleta", "#60a5fa", .6)),
    ("github", secundario, ("GitHub", "codigo", "#a78bfa", 1.2)),
    ("email", secundario, ("E-mail", "carta", "#fbbf24", 1.8)),
    ("whatsapp", secundario, ("WhatsApp", "conversa", "#4ade80", 2.4)),
    ("certificados", disclosure, ("Abrir um certificado", "pasta")),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for nome, fn, args in BOTOES:
        with open(os.path.join(OUT, f"{nome}.svg"), "w") as f:
            f.write(fn(*args))
    estado = os.path.join(ROOT, ".github", "visitas_state.json")
    if os.path.exists(estado):
        visitas(json.load(open(estado)).get("last", 0), os.path.join(ROOT, "assets"))
    print("OK:", ", ".join(b[0] for b in BOTOES), "+ visitas")


if __name__ == "__main__":
    main()
