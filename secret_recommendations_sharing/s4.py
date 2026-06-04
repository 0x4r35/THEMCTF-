import json

from Crypto.Util.number import long_to_bytes, inverse

def decrypt_payload():
    try:
        with open("session_state.json", "r") as f:
            state = json.load(f)

    except FileNotFoundError:
        return

    if "p" not in state:
        return

    N = state["N"]
    e = state["e"]
    ct = state["ct"]
    p = state["p"]

    q = N // p

    assert p * q == N

    phi = (p - 1) * (q - 1)
    d = inverse(e, phi)

    m = pow(ct, d, N)

    long_to_bytes(m)

if __name__ == "__main__":
    decrypt_payload()
