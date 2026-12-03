"""Lê o total de visitas do komarev e redesenha assets/btn-visitas.svg no estilo HUD.

O contador real fica no README como imagem invisível (style=pixel), contando as
visitas de verdade. Aqui só lemos o número. Como não há leitura "sem contar",
fazemos duas leituras seguidas: se a segunda vier +1, sabemos que as leituras do
robô também contam e descontamos (o total descontado fica em visitas_state.json).
"""
import json, os, re, sys, urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from hud_buttons import button, fmt  # noqa: E402

USER = "jairoanalytics-maker"
URL = f"https://komarev.com/ghpvc/?username={USER}&style=flat&label=v"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
STATE = os.path.join(ROOT, ".github", "visitas_state.json")


def read_count():
    req = urllib.request.Request(URL, headers={"User-Agent": "visitas-bot", "Cache-Control": "no-cache"})
    svg = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    nums = re.findall(r">\s*([\d,.]+)\s*<", svg)
    if not nums:
        raise SystemExit("número não encontrado no SVG do komarev")
    return int(re.sub(r"[^\d]", "", nums[-1]))


def main():
    state = {"self_hits": 0}
    if os.path.exists(STATE):
        state = json.load(open(STATE))
    a = read_count()
    b = read_count()
    if b == a + 1:            # as leituras do robô contam: desconta as duas
        state["self_hits"] += 2
    elif b > a + 1:           # entrou visita real entre as leituras; desconta ao menos 1
        state["self_hits"] += 1
    total = max(0, b - state["self_hits"])
    state["last"] = total
    json.dump(state, open(STATE, "w"), indent=2)
    button("visitas", "VISITAS", "eye", 1.8, os.path.join(ROOT, "assets"), value=fmt(total))
    print("visitas:", total, state)


if __name__ == "__main__":
    main()
