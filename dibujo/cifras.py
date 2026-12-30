"""Las cifras. El 3, el 5, el 6 y el 8 parten en la línea de arriba; el 4 y el 9, en la de abajo."""
import math

from .letras import APERTURA, O, boveda, cima, cintura, cuenco, fondo
from .medidas import ALTO as H, LINEA_ALTA, LINEA_BAJA, SOBRA
from .trazo import Trazo


def cero(p):
    return O(p, p.w(276, 300))


def uno(p):
    v = p.v
    V, f, y = p.V, p.w(80, 90), H - v(112, 136)
    return Trazo().poligono(f, 0, f, y, 0, y - 34, 0, y - 34 + v(66, 92), f + v(10, 14), H, f + V, H, f + V, 0), f + V


def dos(p):
    """La curva de arriba baja en recta hasta el pie, con la misma pendiente por los dos lados."""
    v = p.v
    W, V, x = p.w(276, 300), p.V, p.w(276, 300) - p.V
    _, ya, yi, yb = p.arriba
    m, k, fuera = 1.6, 0.36, 104
    s = math.hypot(1, m)
    pie = p.T + 6                                       # el pie sube un poco en vertical, a la izquierda
    g = p.asta * v(82, 120) - 6 / m                     # lo que mide la diagonal en horizontal
    yr, yx = p.T + (W - g) * m, pie + x * m             # dónde se juntan la diagonal y el costado, fuera y dentro
    dentro = min(v(84, 74), yb - yx - 12)               # en las cifras pequeñas no cabe la curva entera
    t = cima(Trazo().m(0, APERTURA[0]).l(0, ya), p, 0, W)
    t.l(W, yr + fuera).c(W, yr + fuera * k, W - fuera / s * k, yr - fuera * m / s * k, W - fuera / s, yr - fuera * m / s)
    t.l(g, p.T, W, p.T, W, 0, 0, 0, 0, pie, x - dentro / s, yx - dentro * m / s)
    t.c(x - dentro / s * k, yx - dentro * m / s * k, x, yx + dentro * k, x, yx + dentro).l(x, yb)
    return boveda(t, p, x, V, yi).l(V, APERTURA[0]).z(), W


def _punta():
    """Hasta dónde sube la punta de abajo del 3 y del 5. Se abren más que la C, que se taparían."""
    return H - APERTURA[0] - 12


def corte(p):
    """Dónde se corta la punta de arriba del 3, el 6 y el €: poco después de la curva, para que quede
    aire hasta el trazo de en medio."""
    return p.arriba[3] - p.v(14, 10)


def tres(p):
    v = p.v
    W = p.w(278, 302)
    W1, V = W - v(8, 10), p.V
    x, x1 = W - V, W1 - V
    _, ya, yi, yb = p.arriba
    _, za, zi, zb = p.abajo
    xn, yn, xw = W - v(40, 56), LINEA_ALTA, p.w(94, 104)
    m, r, b = p.B / 2, v(34, 40), _punta()
    a = corte(p)
    t = cima(Trazo().m(0, a).l(0, ya), p, 0, W1)
    fondo(cintura(t, p, W1, W, xn, yn, za), p, 0, W).l(0, b, V, b, V, zb)
    cuenco(t, p, V, x, zi).l(x, yn - m - r).q(x - r, yn - m, "v")
    t.l(xw, yn - m, xw, yn + m, x1 - r, yn + m).q(x1, yn + m + r, "h").l(x1, yb)
    return boveda(t, p, x1, V, yi).l(V, a).z(), W


def cuatro(p):
    v = p.v
    W = p.w(300, 328)
    V, xs = p.V, W - p.V - v(26, 26)
    y0, y1 = LINEA_BAJA - p.B / 2, LINEA_BAJA + p.B / 2
    e, xt, d = 10, xs - v(4, 6), p.asta * v(70, 97)      # e: lo que sube el corte de la izquierda
    borde = lambda y: (y - y1 - e) * xt / (H - y1 - e)   # el borde de fuera de la diagonal
    t = Trazo().poligono(xs, 0, xs, y0, 0, y0, 0, y1 + e, xt, H, xs + V, H, xs + V, y1, W, y1, W, y0, xs + V, y0, xs + V, 0)
    return t.poligono(xs, y1, xs, y1 + e + (xs - d) * (H - y1 - e) / xt, borde(y1) + d, y1, hueco=True), W


def cinco(p):
    v = p.v
    W = p.w(278, 302)
    w2, V, x, b, T = W - v(10, 12), p.V, W - p.V, _punta(), p.T * 0.9
    _, za, zi, zb = p.abajo
    y = LINEA_ALTA + T / 2
    c, d = p.cx + 20, p.cy + 14
    t = Trazo().m(0, H).l(w2, H, w2, H - p.T, V, H - p.T, V, y, W - c, y).q(W, y - d, "h", 0.6, 0.6).l(W, za)
    fondo(t, p, 0, W).l(0, b, V, b, V, zb)
    return cuenco(t, p, V, x, zi).l(x, y - T - p.iy).q(x - p.ix, y - T, "v").l(0, y - T).z(), W


def seis(p):
    W = p.w(284, 306)
    V, x, T = p.V, W - p.V, p.T * 0.9
    _, ya, yi, yb = p.arriba
    _, za, zi, zb = p.abajo
    y = LINEA_ALTA + T / 2
    c, d = p.cx + 20, p.cy + 14
    a = corte(p)
    t = Trazo().m(W, a).l(W, ya).q(W / 2, H + SOBRA, "v", p.kv, p.kh).q(0, ya, "h", p.kh, p.kv)
    t.l(0, za).q(W / 2, -SOBRA, "v", p.kv, p.kh).q(W, za, "h", p.kh, p.kv).l(W, y - d).q(W - c, y, "v", 0.6, 0.6).l(V, y, V, yb)
    boveda(t, p, V, x, yi).l(x, a).z()
    cuenco(t.m(V, zb, hueco=True), p, V, x, zi).l(x, y - T - p.iy).q(x - p.ix, y - T, "v").l(V, y - T)
    return t.z(), W


def siete(p):
    v = p.v
    W, T, g, x = p.w(270, 292), p.T, p.asta * v(80, 118), p.w(60, 58)
    return Trazo().poligono(x, 0, W - g, H - T, 0, H - T, 0, H, W, H, W, H - T - 6, x + g, 0), W


def ocho(p):
    v = p.v
    W, q = p.w(290, 312), v(8, 10)                      # la panza de arriba es q más estrecha por cada lado
    V, x, W1 = p.V, W - p.V, W - q
    _, ya, yi, yb = p.arriba
    _, za, zi, zb = p.abajo
    nx, y, m, r, s = v(38, 52), LINEA_ALTA, p.B * 0.42, p.ix, p.iy
    t = Trazo().m(0, za).l(0, y - v(80, 86)).c(0, y - v(36, 40), 0.44 * nx, y - v(9, 10), nx, y)
    t.c(q + 0.54 * (nx - q), y + v(15, 17), q, y + v(38, 42), q, y + v(82, 88)).l(q, ya)
    cima(t, p, q, W1).l(W1, y + v(82, 88)).c(W1, y + v(38, 42), W1 - 0.54 * (nx - q), y + v(15, 17), W - nx, y)
    fondo(t.c(W - 0.44 * nx, y - v(9, 10), W, y - v(36, 40), W, y - v(80, 86)).l(W, za), p, 0, W).z()
    cuenco(t.m(V, zb, hueco=True), p, V, x, zi).l(x, y - m - s).q(x - r, y - m, "v").l(V + r, y - m).q(V, y - m - s, "h").z()
    a, b = q + V, W1 - V
    r = min(r, 0.42 * (b - a))
    t.m(a, y + m + s, hueco=True).q(a + r, y + m, "v").l(b - r, y + m).q(b, y + m + s, "h").l(b, yb)
    return boveda(t, p, b, a, yi).z(), W


def nueve(p):
    """Un 6 del revés: las dos líneas de en medio están a la misma distancia del centro."""
    t, W = seis(p)
    return t.gira(W, H), W


CIFRAS = {"zero": cero, "one": uno, "two": dos, "three": tres, "four": cuatro, "five": cinco, "six": seis,
          "seven": siete, "eight": ocho, "nine": nueve}
