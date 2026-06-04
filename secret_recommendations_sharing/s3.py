import json
import secrets
from math import gcd

from torus_engine import Phi4Torus

def execute_attack():
    try:
        with open("session_state.json", "r") as f:
            state = json.load(f)

    except FileNotFoundError:
        return

    N = state["N"]
    E = state["E"]

    trials = 300

    for _ in range(trials):
        t = secrets.randbelow(1 << 32) + 1

        K = Phi4Torus(N, t)

        w = K.random()
        z = w / w.bar()

        h = z ** E

        g = N

        for c in K.coeffs_minus_one(h):
            g = gcd(g, c)

        if 1 < g < N:
            state["p"] = g

            with open("session_state.json", "w") as f:
                json.dump(state, f, indent=4)

            return

if __name__ == "__main__":
    execute_attack()
