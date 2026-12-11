"""Títulos das seções do README na fonte HUD (assets/titulos/*.svg)."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from hud_font import hud  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "titulos")
TITULOS = {  # arquivo: (texto, cor)
    "certificacoes": ("CERTIFICAÇÕES", "#5ee7f9"),
    "sobre-mim": ("SOBRE MIM", "#5ee7f9"),
    "painel": ("PAINEL DE PERFORMANCE", "#5ee7f9"),
    "atividade": ("ATIVIDADE NO GITHUB", "#5ee7f9"),
    "formacao": ("FORMAÇÃO", "#5ee7f9"),
    "stack": ("STACK TECNOLÓGICO", "#5ee7f9"),
    "projetos": ("PROJETOS EM DESTAQUE", "#5ee7f9"),
    "dashboards": ("DASHBOARDS", "#5ee7f9"),
}


def svg(texto, cor):
    W, H, cap = 900, 64, 19
    paths, lw = hud(texto, 52, 21, cap, 0.42, nse=False)
    n = len(paths)
    anims = []
    for i, p in enumerate(paths):
        d = .05 + i * (0.9 / max(n, 1))
        anims.append(p.replace("/>", f' pathLength="1" stroke-dasharray="1" stroke-dashoffset="0">'
                               f'<animate attributeName="stroke-dashoffset" values="1;0" dur=".7s" begin="{d:.2f}s" '
                               f'fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".22 .8 .3 1"/></path>'))
    letras = "".join(anims)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{texto.title()}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0a1626"/><stop offset=".6" stop-color="#060d18"/><stop offset="1" stop-color="#04080f"/></linearGradient>
<radialGradient id="blob" cx="0" cy=".5" r="1"><stop offset="0" stop-color="#22d3ee" stop-opacity=".28"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>
<linearGradient id="l" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{cor}"/><stop offset=".55" stop-color="#3b9eff" stop-opacity=".45"/><stop offset="1" stop-color="#3b9eff" stop-opacity="0"/></linearGradient>
<filter id="g" x="-10%" y="-80%" width="120%" height="260%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="g2" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#bg)"/><ellipse cx="60" cy="32" rx="420" ry="70" fill="url(#blob)"/></g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="#5ee7f9" stroke-opacity=".22"/>
<g transform="translate(26 31.5) rotate(45)" filter="url(#g2)"><rect x="-7" y="-7" width="14" height="14" fill="none" stroke="{cor}" stroke-width="1.5"/><rect x="-3" y="-3" width="6" height="6" fill="{cor}"><animate attributeName="opacity" values="1;.3;1" dur="2s" repeatCount="indefinite"/></rect></g>
<g fill="none" stroke="#5ee7f9" stroke-opacity=".55" stroke-width="0.16" stroke-linecap="round" stroke-linejoin="round" filter="url(#g)">{letras}</g>
<g fill="none" stroke="#ffffff" stroke-width="0.11" stroke-linecap="round" stroke-linejoin="round">{letras}</g>
<rect x="52" y="52" width="{W - 80}" height="1.5" fill="url(#l)"><animate attributeName="width" values="0;{W - 80}" dur="1.2s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".22 .8 .3 1"/></rect>
<circle cx="52" cy="52.75" r="2.2" fill="{cor}" filter="url(#g2)"/>
</svg>
'''


def main():
    os.makedirs(OUT, exist_ok=True)
    for k, (t, c) in TITULOS.items():
        with open(os.path.join(OUT, f"{k}.svg"), "w") as f:
            f.write(svg(t, c))


if __name__ == "__main__":
    main()
