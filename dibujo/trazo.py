"""Rectas y curvas para dibujar letras.

Las medidas van en unidades de la fuente: la mayúscula mide 700 y la línea de base está en 0. Los
nombres de los trazos son los de SVG: m empieza un contorno, l va en recta, c en curva y z cierra.

Cada letra se dibuja con la misma función en todos los gruesos, así que siempre sale con los mismos
puntos y en el mismo orden. Eso es lo que permite que la fuente sea variable.
"""
import math

CIRCULO = 0.5523  # tensión con la que cuatro curvas cúbicas hacen un círculo


def unitario(p, q):
    """La dirección de p a q, como vector de largo 1."""
    x, y = q[0] - p[0], q[1] - p[1]
    n = math.hypot(x, y)
    return (x / n, y / n) if n > 1e-6 else (0.0, 0.0)


class Trazo:
    """Uno o varios contornos. `huecos` dice cuáles son el blanco de dentro de una letra."""

    def __init__(self):
        self.contornos = []
        self.huecos = []

    # ---- punto a punto
    def m(self, x, y, hueco=False):
        self.contornos.append([("m", (x, y))])
        self.huecos.append(hueco)
        return self

    @property
    def aqui(self):
        return self.contornos[-1][-1][-1]

    def l(self, *xy):
        """Rectas que pasan por los puntos que se le den: l(x1, y1, x2, y2…)."""
        for punto in zip(xy[::2], xy[1::2]):
            self.contornos[-1].append(("l", punto))
        return self

    def c(self, x1, y1, x2, y2, x, y):
        self.contornos[-1].append(("c", (x1, y1), (x2, y2), (x, y)))
        return self

    def q(self, x, y, sale, k1=CIRCULO, k2=None):
        """Cuarto de curva hasta (x, y). Sale en vertical ('v') o en horizontal ('h').

        k1 y k2 son la tensión de cada extremo: cuanto más alta, más cuadrada la curva."""
        k2 = k1 if k2 is None else k2
        a, b = self.aqui
        if sale == "v":
            return self.c(a, b + k1 * (y - b), x - k2 * (x - a), y, x, y)
        return self.c(a + k1 * (x - a), b, x, y - k2 * (y - b), x, y)

    def z(self):
        """Cierra el contorno. Si acaba donde empezó, el último punto sobra."""
        c = self.contornos[-1]
        (x0, y0), (x1, y1) = c[0][1], c[-1][-1]
        if len(c) > 1 and c[-1][0] == "l" and math.hypot(x1 - x0, y1 - y0) < 0.01:
            c.pop()
        return self

    # ---- figuras enteras
    def poligono(self, *xy, hueco=False):
        return self.m(xy[0], xy[1], hueco).l(*xy[2:]).z()

    def caja(self, x0, y0, x1, y1, hueco=False):
        return self.poligono(x0, y0, x0, y1, x1, y1, x1, y0, hueco=hueco)

    def redondeado(self, *puntos, hueco=False):
        """Polígono con esquinas redondas. (x, y) es una esquina viva; (x, y, a, b), una curva que
        empieza a una distancia a de la esquina y acaba a una distancia b."""
        n = len(puntos)
        entradas, curvas = [], []
        for i, p in enumerate(puntos):
            if len(p) == 2:
                entradas.append(p)
                curvas.append(None)
                continue
            x, y, a, b = p
            u, w = unitario((x, y), puntos[i - 1][:2]), unitario((x, y), puntos[(i + 1) % n][:2])
            giro = math.acos(max(-1, min(1, -(u[0] * w[0] + u[1] * w[1]))))
            k = 4 / 3 * math.tan(giro / 4) / math.tan(giro / 2) if giro > 1e-4 else 2 / 3
            k = min(0.98, k)
            e, s = (x + a * u[0], y + a * u[1]), (x + b * w[0], y + b * w[1])
            entradas.append(e)
            curvas.append((e[0] + k * (x - e[0]), e[1] + k * (y - e[1]),
                           s[0] + k * (x - s[0]), s[1] + k * (y - s[1]), *s))
        self.m(*entradas[0], hueco)
        for i in range(n):
            if i:
                self.l(*entradas[i])
            if curvas[i]:
                self.c(*curvas[i])
        return self.z()

    def ovalo(self, x0, y0, x1, y1, kv=CIRCULO, kh=CIRCULO, hueco=False):
        """Óvalo que llena la caja, con la tensión que se le dé."""
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        self.m(x0, y, hueco)
        self.q(x, y1, "v", kv, kh).q(x1, y, "h", kh, kv).q(x, y0, "v", kv, kh).q(x0, y, "h", kh, kv)
        return self.z()

    # ---- juntar y mover
    def mas(self, *otros):
        for o in otros:
            self.contornos += [list(c) for c in o.contornos]
            self.huecos += o.huecos
        return self

    def afin(self, a=1, b=0, c=0, d=1, e=0, f=0):
        """La misma matriz que en SVG y en las fuentes: x' = ax + cy + e, y' = bx + dy + f."""
        t = Trazo()
        g = lambda p: (a * p[0] + c * p[1] + e, b * p[0] + d * p[1] + f)
        t.contornos = [[(o[0], *(g(p) for p in o[1:])) for o in k] for k in self.contornos]
        t.huecos = list(self.huecos)
        return t

    def mueve(self, x, y=0):
        return self.afin(e=x, f=y)

    def espejo(self, ancho):
        return self.afin(a=-1, e=ancho)

    def gira(self, ancho, alto):
        """Media vuelta."""
        return self.afin(a=-1, d=-1, e=ancho, f=alto)

    def escala(self, x, y=None):
        return self.afin(a=x, d=x if y is None else y)

    # ---- medir
    def puntos(self):
        return [p for c in self.contornos for o in c for p in o[1:]]

    def caja_de_puntos(self):
        xs, ys = zip(*self.puntos())
        return min(xs), min(ys), max(xs), max(ys)

    def tramos(self, contorno):
        """El contorno como lista de rectas (2 puntos) y curvas (4 puntos), con el cierre incluido."""
        ini = a = contorno[0][1]
        s = []
        for o in contorno[1:]:
            s.append((a, *o[1:]))
            a = o[-1]
        if math.hypot(a[0] - ini[0], a[1] - ini[1]) > 0.01:
            s.append((a, ini))
        return s

    def area(self, contorno):
        s = 0
        for t in self.tramos(contorno):
            p = [t[0], t[-1]] if len(t) == 2 else [en_curva(t, i / 8) for i in range(9)]
            s += sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:]))
        return s / 2

    def orientado(self):
        """Los contornos de fuera, en sentido contrario al reloj, y los huecos al revés, como pide
        PostScript. Al pasar a TrueType se les da la vuelta."""
        t = Trazo()
        t.huecos = list(self.huecos)
        for c, hueco in zip(self.contornos, self.huecos):
            t.contornos.append(self._reves(c) if (self.area(c) > 0) == hueco else list(c))
        return t

    def _reves(self, contorno):
        s = self.tramos(contorno)[::-1]
        r = [("m", s[0][-1])]
        for t in s:
            r.append(("l", t[0]) if len(t) == 2 else ("c", t[2], t[1], t[0]))
        return r

    def svg(self, decimales=1):
        """El atributo d de un <path>, con la y hacia abajo."""
        f = lambda p: f"{p[0]:.{decimales}f} {-p[1]:.{decimales}f}"
        return "".join("".join(o[0].upper() + " ".join(map(f, o[1:])) for o in c) + "Z"
                       for c in self.contornos)


def en_curva(t, u):
    """El punto de una curva cúbica en el parámetro u, de 0 a 1."""
    a, b, c, d = t
    v = 1 - u
    return tuple(v ** 3 * a[i] + 3 * v * v * u * b[i] + 3 * v * u * u * c[i] + u ** 3 * d[i]
                 for i in (0, 1))
