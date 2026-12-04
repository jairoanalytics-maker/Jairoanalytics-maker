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
}


def svg(texto, cor, claro=False):
    letra = "#0b2a40" if claro else "#eef9ff"
    if claro:
        cor = "#0891b2"
    W, H, cap = 900, 58, 19
    paths, lw = hud(texto, 44, 17, cap, 0.42, nse=False)
    n = len(paths)
    anims = []
    for i, p in enumerate(paths):
        d = .05 + i * (0.9 / max(n, 1))
        anims.append(p.replace("/>", f' pathLength="1" stroke-dasharray="1" stroke-dashoffset="0">'
                               f'<animate attributeName="stroke-dashoffset" values="1;0" dur=".7s" begin="{d:.2f}s" '
                               f'fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".22 .8 .3 1"/></path>'))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{texto.title()}">
<defs>
<linearGradient id="l" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{cor}" stop-opacity=".9"/><stop offset=".55" stop-color="#3b9eff" stop-opacity=".35"/><stop offset="1" stop-color="#3b9eff" stop-opacity="0"/></linearGradient>
<filter id="g" x="-10%" y="-80%" width="120%" height="260%"><feGaussianBlur stdDeviation="1.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="g2" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<g transform="translate(16 26.5) rotate(45)" filter="url(#g2)"><rect x="-7" y="-7" width="14" height="14" fill="none" stroke="{cor}" stroke-width="1.4" stroke-opacity=".75"/><rect x="-3" y="-3" width="6" height="6" fill="{cor}"><animate attributeName="opacity" values="1;.3;1" dur="2s" repeatCount="indefinite"/></rect></g>
<g fill="none" stroke="{letra}" stroke-width="0.1" stroke-linecap="round" stroke-linejoin="round" filter="url(#g)">{"".join(anims)}</g>
<rect x="44" y="50" width="{W - 44}" height="1.5" fill="url(#l)"><animate attributeName="width" values="0;{W - 44}" dur="1.2s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".22 .8 .3 1"/></rect>
<circle cx="44" cy="50.75" r="2.2" fill="{cor}" filter="url(#g2)"/>
</svg>
'''




def main():
    os.makedirs(OUT, exist_ok=True)
    for k, (t, c) in TITULOS.items():
        with open(os.path.join(OUT, f"{k}.svg"), "w") as f:
            f.write(svg(t, c))
        with open(os.path.join(OUT, f"{k}-claro.svg"), "w") as f:
            f.write(svg(t, c, claro=True))


if __name__ == "__main__":
    main()
