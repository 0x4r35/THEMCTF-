import secrets

class KElement:
    __slots__ = ("parent", "x", "y")

    def __init__(self, parent_or_N, *args):
        if type(parent_or_N).__name__ == "Phi4Torus":
            parent = parent_or_N
        else:
            parent = parent_or_N.__class__(parent_or_N, args[0])
            args = args[1:]
        x, y = parent._parse_element_args(args)
        self.parent = parent
        self.x = parent._coerce_L(x)
        self.y = parent._coerce_L(y)

    @property
    def value(self): return (self.x, self.y)
    def _coerce(self, other): return self.parent.element(other)
    
    def __mul__(self, other): return self.parent.K_mul(self, self._coerce(other))
    def __truediv__(self, other): return self.parent.K_mul(self, self.parent.K_inv(self._coerce(other)))
    def __pow__(self, e): return self.parent.K_pow(self, e)
    def bar(self): return self.parent.K_bar(self)

class Phi4Torus:
    def __init__(self, N, t):
        self.N = int(N)
        self.t = int(t) % self.N

    def __call__(self, *args):
        return self.element(*args)

    def _parse_element_args(self, args):
        if len(args) == 1:
            z = args[0]
            if isinstance(z, KElement): return z.x, z.y
            if isinstance(z, int): return z, 0
        if len(args) == 2: return args
        if len(args) == 4: return (args[0], args[1]), (args[2], args[3])

    def _coerce_L(self, x):
        if isinstance(x, int): return self.L(x, 0)
        return self.L(x[0], x[1])

    def element(self, *args): return KElement(self, *args)
    def _unwrap_K(self, z): return self.element(z).value
    
    def L(self, a, b): return (a % self.N, b % self.N)
    def L_add(self, x, y): return ((x[0] + y[0]) % self.N, (x[1] + y[1]) % self.N)
    def L_sub(self, x, y): return ((x[0] - y[0]) % self.N, (x[1] - y[1]) % self.N)
    def L_neg(self, x): return ((-x[0]) % self.N, (-x[1]) % self.N)
    def L_mul(self, x, y): return ((x[0] * y[0] - x[1] * y[1]) % self.N, (x[0] * y[1] + x[1] * y[0]) % self.N)
    
    def L_inv(self, x):
        den = (x[0] * x[0] + x[1] * x[1]) % self.N
        den_inv = pow(den, -1, self.N)
        return (x[0] * den_inv % self.N, -x[1] * den_inv % self.N)

    def K(self, *args): return self.element(*args)
    def K_one(self): return self.element(1)

    def K_mul(self, z, w):
        x, y = self._unwrap_K(z)
        u, v = self._unwrap_K(w)
        T = self.L(self.t, 1)
        first = self.L_add(self.L_mul(x, u), self.L_mul(self.L_mul(y, v), T))
        second = self.L_add(self.L_mul(x, v), self.L_mul(y, u))
        return self.K(first, second)

    def K_bar(self, z):
        x, y = self._unwrap_K(z)
        return self.K(x, self.L_neg(y))

    def K_inv(self, z):
        x, y = self._unwrap_K(z)
        T = self.L(self.t, 1)
        den = self.L_sub(self.L_mul(x, x), self.L_mul(self.L_mul(y, y), T))
        den_inv = self.L_inv(den)
        return self.K(self.L_mul(den_inv, x), self.L_mul(den_inv, self.L_neg(y)))

    def K_pow(self, z, e):
        e = int(e)
        result = self.K_one()
        base = self.element(z)
        while e:
            if e & 1: result = self.K_mul(result, base)
            base = self.K_mul(base, base)
            e >>= 1
        return result

    def random(self):
        return self(
            self.L(secrets.randbelow(self.N), secrets.randbelow(self.N)),
            self.L(secrets.randbelow(self.N), secrets.randbelow(self.N)),
        )

    def coeffs_minus_one(self, z):
        x, y = self._unwrap_K(z)
        return [(x[0] - 1) % self.N, x[1] % self.N, y[0] % self.N, y[1] % self.N]
