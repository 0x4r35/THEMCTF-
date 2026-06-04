# crypto/THEM?! secret recommendations sharing

So this was a Torus Factorization & Lattice Smash: $\Phi_4$ Exponentiation Attack. The core vulnerability relies on a custom RSA implementation that generates primes using a highly structured set of parameters. By analyzing the algebraic geometry of the prime generation, we can leverage a degree-4 cyclotomic torus ($\Phi_4$) alongside a Pollard's $p-1$ style attack to factor the modulus. 

To take it a step further and extract the similarity matrix values, I also implemented a custom lattice and discrete log approach using ECM and BKZ.

## Attack Flow Diagram

```mermaid
flowchart TD
    subgraph Phase_1 ["Phase 1: Torus Factorization"]
        direction TB
        A["Generate RSA Modulus N"] --> B["Derive Trapdoor:<br>N-1 = k(p+q)"]
        B --> C["Compute Attack Exponent<br>E = (N-1)(N+e)"]
        C --> D["Map random z onto<br>Phi_4 torus over Z_N"]
        D --> E["Calculate z^E mod N"]
        E --> F["Extract prime factor<br>p = gcd(z^E - 1, N)"]
    end

    subgraph Phase_2 ["Phase 2: Dlog & Lattice Smash"]
        direction TB
        F --> G["Factor p-1 and q-1<br>using ECM"]
        G --> H["Compute Discrete Logarithms<br>via Pollard's Rho"]
        H --> I["Construct Lattice<br>from Dlog Results"]
        I --> J["Apply BKZ Reduction<br>to recover Similarity Matrix"]
    end
```

## The Math & Vulnerability Analysis on Paper

The challenge generates the RSA modulus $N = p \cdot q$ using elements $c_1, d_1, c_2, d_2$ restricted by:
$$c_1 c_2 - d_1 d_2 = 1$$

It then defines variables $a, b,$ and $k$:
$$k = c_1 d_2 + c_2 d_1$$
$$a = c_1^2 + d_1^2$$
$$b = c_2^2 + d_2^2$$

Using the Brahmagupta-Fibonacci identity, I determined the product $ab$:
$$ab = (c_1 c_2 - d_1 d_2)^2 + (c_1 d_2 + c_2 d_1)^2$$
Substituting the known values gives us:
$$ab = 1^2 + k^2 = k^2 + 1$$

The primes are generated as:
$$p = a + k$$
$$q = b + k$$

### Deriving the Divisibility Trapdoor
Looking at $N - 1$:
$$N = p \cdot q = (a+k)(b+k) = ab + k(a+b) + k^2$$
Substitute $ab = k^2 + 1$:
$$N = 2k^2 + k(a+b) + 1$$
Therefore:
$$N - 1 = k(2k + a + b) = k(p+q)$$

Next, I analyzed the structure of $p^2 + 1$, which represents the group order of the $\Phi_4$ torus over $\mathbb{F}_p$:
$$p^2 + 1 = (a+k)^2 + 1 = a^2 + 2ak + k^2 + 1$$
Substitute $k^2 + 1 = ab$:
$$p^2 + 1 = a^2 + 2ak + ab = a(a + 2k + b) = a(p+q)$$

### The Exponentiation Exploit ($E$)
The challenge gives us an exponent $e$ ensuring $N + e \equiv 0 \pmod a$. This means there is an integer $v$ such that $N + e = v \cdot a$.

I constructed an attack exponent $E = (N - 1)(N + e)$ and expanded it:
$$E = k(p+q) \cdot (v \cdot a) = vk \cdot a(p+q)$$
Because $a(p+q) = p^2 + 1$, we get:
$$E = vk(p^2 + 1)$$

**The Critical Flaw:** The exponent $E$ is a direct multiple of $p^2 + 1$. 

By mapping a random element $z$ onto a $\Phi_4$ torus over $\mathbb{Z}_N$ (where $j^2 = t + i$ and $i^2 = -1$) and raising it to $E$, Lagrange's theorem dictates that $z^E \equiv 1 \pmod p$. However, because $q^2 + 1$ does *not* divide $E$, $z^E \not\equiv 1 \pmod q$. 

Computing $\gcd(z^E - 1, N)$ efficiently extracts the prime factor $p$.

---

## The Similarity Matrix & Dlog 

To fully break the constraints and grab the similarity matrix values, I took this a step further. Instead of just stopping at the torus, I targeted $p-1$ and $q-1$. 

1. **ECM:** I used ECM (Elliptic Curve Method) to factor $p-1$ and $q-1$ for smallish primes. I hard-capped my bound at 60 bits max to keep it fast.
2. **Dlog & Pollard's Rho:** Once the small factors were isolated, I hit it with Pollard's Rho to compute the discrete logarithms. To optimize this, I wrote my dlog solver purely in C utilizing Montgomery multiplication. This allowed me to blast through all required dlogs in a single go without Python overhead.
3. **Lattice Reduction (BKZ):** Finally, I threw the results into a lattice and used BKZ reduction to smash the lattice and recover the exact similarity matrix values. 

It takes about 300 attempts to reliably hit the conditions. 

---

## 