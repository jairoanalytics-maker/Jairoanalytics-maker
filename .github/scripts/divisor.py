"""Divisor entre as seções, igual ao do portfólio (.sx): linha fina de luz com um losango no centro.

A linha abre do meio para os lados; depois, de tempos em tempos, dois brilhos saem do centro
e correm para as pontas. Rodar:  python .github/scripts/divisor.py  → assets/divisor.svg
"""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "divisor.svg")
W, H = 1200, 44
CY = H / 2
M = 44                       # margem das pontas (no site: max(3.6vw, 20px))
ABRE = 1.3                   # segundos para abrir
CICLO = 7                    # brilhos correndo a cada 7 s


def svg():
    meio = W / 2
    larg = W - 2 * M
    abre = ('values="0;{0}" dur="{1}s" begin=".15s" fill="freeze" calcMode="spline" keyTimes="0;1" '
            'keySplines=".22 .8 .3 1"').format(larg, ABRE)
    brilho = []
    for lado, (a, b) in (("e", (meio - 30, M - 40)), ("d", (meio + 30 - 120, W - M - 80))):
        brilho.append(
            f'<rect x="{a:.0f}" y="{CY - 1.5}" width="120" height="3" fill="url(#luz)" filter="url(#bl)" opacity="0">'
            f'<animate attributeName="x" values="{a:.0f};{b:.0f};{b:.0f}" keyTimes="0;.32;1" dur="{CICLO}s" '
            f'begin="{ABRE + .2}s" repeatCount="indefinite" calcMode="spline" keySplines=".4 0 .2 1;0 0 1 1"/>'
            f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.05;.26;.32;1" dur="{CICLO}s" '
            f'begin="{ABRE + .2}s" repeatCount="indefinite"/></rect>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="divisor">
<defs>
  <linearGradient id="linha" x1="{M}" y1="0" x2="{W - M}" y2="0" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#A8BED6" stop-opacity="0"/><stop offset=".18" stop-color="#A8BED6" stop-opacity=".28"/>
    <stop offset=".5" stop-color="#C4D6E8" stop-opacity=".6"/><stop offset=".82" stop-color="#A8BED6" stop-opacity=".28"/>
    <stop offset="1" stop-color="#A8BED6" stop-opacity="0"/></linearGradient>
  <linearGradient id="luz" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#DCE9F6" stop-opacity="0"/>
    <stop offset=".5" stop-color="#DCE9F6"/><stop offset="1" stop-color="#DCE9F6" stop-opacity="0"/></linearGradient>
  <radialGradient id="halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#9DBEE0" stop-opacity=".16"/>
    <stop offset="1" stop-color="#9DBEE0" stop-opacity="0"/></radialGradient>
  <filter id="bl" x="-20%" y="-300%" width="140%" height="700%"><feGaussianBlur stdDeviation="1.2"/></filter>
  <filter id="gl" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="4" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="abre"><rect x="{meio}" y="0" width="0" height="{H}">
    <animate attributeName="width" {abre}/>
    <animate attributeName="x" values="{meio};{M}" dur="{ABRE}s" begin=".15s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".22 .8 .3 1"/>
  </rect></clipPath>
</defs>
<ellipse cx="{meio}" cy="{CY}" rx="{W * .2:.0f}" ry="16" fill="url(#halo)" opacity="0">
  <animate attributeName="opacity" values="0;1" dur=".8s" begin=".4s" fill="freeze"/></ellipse>
<g clip-path="url(#abre)">
  <rect x="{M}" y="{CY - .6}" width="{larg}" height="1.2" fill="url(#linha)"/>
  {"".join(brilho)}
</g>
<g transform="translate({meio} {CY}) rotate(45)" filter="url(#gl)">
  <rect x="-5" y="-5" width="10" height="10" fill="#05090F" stroke="#C4D6E8" stroke-opacity=".65" stroke-width="1.2">
    <animateTransform attributeName="transform" type="scale" values="0;1.25;1" keyTimes="0;.6;1" dur=".7s" fill="freeze" calcMode="spline" keySplines=".3 0 .2 1;.3 0 .2 1"/>
  </rect>
</g>
</svg>
'''


if __name__ == "__main__":
    with open(OUT, "w") as f:
        f.write(svg())
    print("OK: divisor.svg")
