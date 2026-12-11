"""Gera a textura de fumaça (fumaca.jpg) usada no fundo da apresentação.

Ruído fractal com 'domain warping' (o que dá o aspecto de fios de fumaça), colorido com a
paleta do portfólio: #02040A → #15345D → #31659E → #63A4E0. Rodar uma vez:
    python .github/scripts/sobre/gerar_fumaca.py
"""
import os

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H = 1500, 960
rng = np.random.default_rng(7)


def ruido(escala, oitavas=5):
    """ruído fractal suave (soma de oitavas de ruído aleatório ampliado com interpolação cúbica)."""
    total = np.zeros((H, W), np.float32)
    amp, peso = 1.0, 0.0
    for k in range(oitavas):
        gw, gh = max(2, int(W / escala * 2 ** k)), max(2, int(H / escala * 2 ** k))
        base = rng.random((gh, gw)).astype(np.float32)
        total += amp * cv2.resize(base, (W, H), interpolation=cv2.INTER_CUBIC)
        peso += amp
        amp *= .5
    return total / peso


# domain warping: desloca o ruído por outro ruído → fios e volutas
q1, q2 = ruido(520), ruido(520)
ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
mx = xs + (q1 - .5) * 420
my = ys + (q2 - .5) * 420
base = ruido(380)
f = cv2.remap(base, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
f = cv2.GaussianBlur(f, (0, 0), 6)
f = (f - f.min()) / (f.max() - f.min())
f = np.clip((f - .25) / .75, 0, 1) ** 1.7            # mais contraste: fundo escuro, fumaça clara

paleta = np.array([[2, 4, 10], [21, 52, 93], [49, 101, 158], [99, 164, 224]], np.float32)  # RGB
pos = np.array([0, .45, .78, 1.0], np.float32)
rgb = np.stack([np.interp(f, pos, paleta[:, c]) for c in range(3)], -1)
rgb *= .92                                            # mais escuro, como no site
img = np.clip(rgb, 0, 255).astype(np.uint8)
cv2.imwrite(os.path.join(AQUI, "fumaca.jpg"), cv2.cvtColor(img, cv2.COLOR_RGB2BGR),
            [cv2.IMWRITE_JPEG_QUALITY, 72, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
print("OK fumaca.jpg", os.path.getsize(os.path.join(AQUI, "fumaca.jpg")) // 1024, "KB")
