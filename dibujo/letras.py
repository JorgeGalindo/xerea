"""Las letras de Xerea. Cada función recibe las medidas y devuelve (trazo, ancho).

Las reglas que siguen todas:
- Los trazos de en medio van solo a dos alturas, a la misma distancia del centro (medidas.py).
- Los trazos tumbados son más finos que los de pie, porque a igual grosor se ven más gordos.
- Las redondas pasan 9 unidades de la línea, arriba y abajo, para verse igual de altas.
- Las diagonales y las astas de la M y la N adelgazan, para que la unión no se vea más negra.
- Las esquinas de dentro acaban en punta, sin truncar.
"""
import math

from .medidas import ALTO as H, LINEA_ALTA, LINEA_BAJA, SOBRA
from .trazo import Trazo

APERTURA = (502, 206)  # hasta dónde bajan y suben las puntas de la C, la G, la J y las cifras


# ---- piezas que comparten varias letras
def cima(t, p, x0, x1, y=H + SOBRA):
    """El arco de fuera de arriba, de izquierda a derecha."""
    return t.q((x0 + x1) / 2, y, "v", p.kv, p.kh).q(x1, y - p.ry, "h", p.kh, p.kv)


def fondo(t, p, x0, x1, y=-SOBRA):
    """El arco de fuera de abajo, de derecha a izquierda."""
    return t.q((x0 + x1) / 2, y, "v", p.kv, p.kh).q(x0, y + p.ry, "h", p.kh, p.kv)


def boveda(t, p, x0, x1, y):
    """El arco de dentro de arriba, de x0 a x1."""
    return t.q((x0 + x1) / 2, y, "v", p.kv, p.kh).q(x1, y - p.ri, "h", p.kh, p.kv)


def cuenco(t, p, x0, x1, y):
    """El arco de dentro de abajo, de x0 a x1."""
    return t.q((x0 + x1) / 2, y, "v", p.kv, p.kh).q(x1, y + p.ri, "h", p.kh, p.kv)


def cintura(t, p, W1, W, xn, yn, hasta):
    """El lado derecho de la B, la R y el 3: la panza de arriba baja hasta la muesca (xn, yn) y de
    ahí sale la de abajo o la pata."""
    v = p.v
    t.l(W1, yn + v(82, 88))
    t.c(W1, yn + v(38, 42), xn + 0.46 * (W1 - xn), yn + v(15, 17), xn, yn)
    t.c(xn + 0.56 * (W - xn), yn - v(9, 10), W, yn - v(36, 40), W, yn - v(80, 86))
    return t.l(W, hasta)


def ojo(p, t, W, y0, m, techo):
    """El hueco de la P, la R y la mitad de arriba de la B. El lado de abajo sube en diagonal desde
    el asta, con pendiente m."""
    V = p.V
    x = W - V
    y1 = y0 + m * (x - V)
    largo = math.hypot(x - V, y1 - y0)
    return t.redondeado((V, y0), (x, y1, 0.72 * largo, 70), (x, H - techo, p.iy, p.ix), (V, H - techo),
                        hueco=True)


# ---- A – Z
def A(p, W=None):
    """Acaba en arco, como en las placas. Es una H con techo."""
    W = W or p.w(290, 314)
    V = p.V
    _, ya, yi, yb = p.arriba
    b0, b1 = LINEA_BAJA - p.B / 2, LINEA_BAJA + p.B / 2
    t = cima(Trazo().m(0, 0).l(0, ya), p, 0, W).l(W, 0, W - V, 0, W - V, b0, V, b0, V, 0).z()
    t.m(V, b1, hueco=True).l(W - V, b1, W - V, yb)
    return boveda(t, p, W - V, V, yi).z(), W


def B(p):
    v = p.v
    W = p.w(301, 323)
    W1, V, x, T, m = W - v(8, 10), p.V, W - p.V, p.T * 0.94, 0.62
    xn, yn, y0 = W - v(40, 56), v(305, 290), v(176, 179)
    t = Trazo().m(0, 0).l(0, H, W1 - p.cx, H).q(W1, H - p.cy, "h")
    cintura(t, p, W1, W, xn, yn, p.cy).q(W - p.cx, 0, "v").z()
    ojo(p, t, W1, y0 + p.L, m, T)
    return t.redondeado((V, T), (x, T, p.ix, p.iy), (x, y0 + m * (x - V), v(36, 40), v(36, 42)), (V, y0),
                        hueco=True), W


def _ce(p, W, punta):
    """El recorrido de fuera de la C y la G, desde la punta de arriba hasta el pie de la derecha."""
    y, ya, _, _ = p.arriba
    z, za, _, _ = p.abajo
    t = Trazo().m(W, punta).l(W, ya).q(W / 2, y, "v", p.kv, p.kh).q(0, ya, "h", p.kh, p.kv)
    return t.l(0, za).q(W / 2, z, "v", p.kv, p.kh).q(W, za, "h", p.kh, p.kv)


def _ce_dentro(p, t, W, punta):
    """Y el de dentro, de vuelta."""
    V = p.V
    _, _, yi, yb = p.arriba
    _, _, zi, zb = p.abajo
    cuenco(t.l(W - V, zb), p, W - V, V, zi)
    return boveda(t.l(V, yb), p, V, W - V, yi).l(W - V, punta).z()


def C(p, punta=APERTURA[0]):
    W = p.w(282, 304)
    b = APERTURA[1]
    return _ce_dentro(p, _ce(p, W, punta).l(W, b, W - p.V, b), W, punta), W


def D(p):
    W = p.w(290, 314)
    V, x, a, b = p.V, W - p.V, p.cx + 8, p.cy + 12
    t = Trazo().redondeado((0, 0), (0, H), (W, H, a, b), (W, 0, b, a))
    return t.redondeado((V, p.T), (x, p.T, p.ix, p.iy), (x, H - p.T, p.iy, p.ix), (V, H - p.T),
                        hueco=True), W


def E(p, W=None, efe=False):
    W = W or p.w(262, 280)
    V, y, m = p.V, LINEA_ALTA, p.B / 2
    lengua, w2 = V + (W - V) * 0.69, W - p.v(4, 5)
    t = Trazo().m(0, 0).l(0, H, w2, H, w2, H - p.T, V, H - p.T, V, y + m, lengua, y + m, lengua, y - m, V, y - m)
    return (t.l(V, 0) if efe else t.l(V, p.T, W, p.T, W, 0)).z(), W


def F(p):
    return E(p, p.w(254, 272), efe=True)


def G(p):
    W = p.w(290, 312)
    V, punta, alto = p.V, APERTURA[0], LINEA_BAJA + p.B / 2
    espolon = W - p.v(134, 144)
    t = _ce(p, W, punta).l(W, alto, espolon, alto, espolon, alto - p.B, W - V, alto - p.B)
    return _ce_dentro(p, t, W, punta), W


def H_(p):
    W, V = p.X, p.V
    a = LINEA_BAJA - p.B / 2
    b = LINEA_BAJA + p.B / 2
    return Trazo().poligono(
        0, 0, 0, H, V, H, V, b,
        W - V, b, W - V, H, W, H,
        W, 0, W - V, 0, W - V, a,
        V, a, V, 0), W


def I(p):
    """Un poco más gruesa que las demás astas, porque está sola."""
    V = p.V + p.v(1, 2)
    return Trazo().caja(0, 0, V, H), V


def J(p):
    """El gancho es más fino que el asta, para que el hueco no se cierre."""
    W = p.w(252, 288)
    V, g, b = p.V, p.V * p.v(0.97, 0.93), APERTURA[1] + 46
    _, za, zi, zb = p.abajo
    t = fondo(Trazo().m(W - V, H).l(W, H, W, za), p, 0, W).l(0, b, g, b, g, zb)
    return cuenco(t, p, g, W - V, zi).z(), W


def K(p):
    v = p.v
    W, V, w2 = p.w(306, 330), p.V, p.w(306, 330) - v(8, 10)
    a, b = p.D + v(1, 2), p.D + v(10, 6)
    xm, ym = W - v(183, 144), v(259, 279)
    return Trazo().poligono(0, 0, 0, H, V, H, V, v(307, 323), w2 - a, H, w2, H, xm, ym, W, 0, W - b, 0, V, v(207, 177), V, 0), W


def L(p):
    W, V = p.w(246, 264), p.V
    return Trazo().poligono(0, 0, 0, H, V, H, V, p.T, W, p.T, W, 0), W


def M(p):
    """La punta baja hasta la línea. Las astas son más finas que las de la H y las diagonales más
    finas que las astas: en las dos esquinas de arriba se juntan tres trazos."""
    v = p.v
    W, c = p.w(386, 416), p.w(386, 416) / 2
    V, a, th, pico = p.asta * v(70, 99), p.asta * v(67, 94), p.asta * v(65, 91), v(22, 33)
    s = (th - a + c - pico) / H                      # lo que se tumba la diagonal
    yn, yv = (c - pico - V) / s, H - (c - a) / s
    return Trazo().poligono(0, 0, 0, H, a, H, c, yv, W - a, H, W, H, W, 0, W - V, 0, W - V, yn,
                            c + pico, 0, c - pico, 0, V, yn, V, 0), W


def N(p):
    v = p.v
    W = p.w(306, 336)
    V, a, th = p.asta * v(70, 101), p.asta * v(65, 96), p.asta * v(71, 102)
    h = H / (1 + (th + V - a) / (W - a - V))
    return Trazo().poligono(0, 0, 0, H, a, H, W - V, H - h, W - V, H, W, H, W, 0, W - a, 0, V, h, V, 0), W


def O(p, W=None):
    W = W or p.w(286, 308)
    V = p.V
    _, ya, yi, yb = p.arriba
    _, za, zi, zb = p.abajo
    t = fondo(cima(Trazo().m(0, za).l(0, ya), p, 0, W).l(W, za), p, 0, W).z()
    cuenco(t.m(V, zb, hueco=True), p, V, W - V, zi).l(W - V, yb)
    return boveda(t, p, W - V, V, yi).z(), W


def P(p):
    """El ojo se cierra en diagonal contra el asta. La inclinación es la de las placas."""
    v = p.v
    W, V, m = p.w(286, 312), p.V, 0.66
    y0 = v(155, 160)
    t = Trazo().redondeado((0, 0), (0, H), (W, H, p.cx, p.cy), (W, y0 + m * (W - V), 66, v(66, 72)), (V, y0), (V, 0))
    return ojo(p, t, W, y0 + p.L, m, p.T), W


def Q(p):
    t, W = O(p)
    v = p.v
    e = v(72, 100) / 2
    x0, y0, x1, y1 = W * 0.60 + v(14, 8), v(43, 77), W + v(14, 18), -v(62, 46)
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / n * e, (y1 - y0) / n * e
    return t.poligono(x0 - uy, y0 + ux, x1 - uy, y1 + ux, x1 + uy, y1 - ux, x0 + uy, y0 - ux), W


def R(p):
    v = p.v
    W = p.w(294, 320)
    W1, V, x, m = W - v(4, 5), p.V, W - p.V, 0.62
    xn, yn, y0 = W - v(40, 56), v(303, 284), v(175, 174)
    t = Trazo().m(0, 0).l(0, H, W1 - p.cx, H).q(W1, H - p.cy, "h")
    cintura(t, p, W1, W, xn, yn, 0).l(x, 0)
    # el arranque de la pata, redondo por dentro
    yq, a, b, k = y0 + m * (x - V), v(36, 40), v(36, 42) / math.hypot(1, m), 0.38
    t.l(x, yq - a).c(x, yq - a * k, x - b * k, yq - b * m * k, x - b, yq - b * m).l(V, y0, V, 0).z()
    return ojo(p, t, W1, y0 + p.L, m, p.T), W


def _espina(W, e, y=370):
    """Los dos bordes de la diagonal de la S, a 45 grados, como funciones de x. e, su grueso."""
    n = e / 2 / math.sqrt(2)
    c = W / 2
    return (lambda x: y - n - (x - c + n)), (lambda x: y + n - (x - c - n))


def S(p):
    """La de las placas: brazos rectos y una diagonal en medio, que es el trazo más grueso."""
    v = p.v
    W = p.w(280, 304)
    V, T, x, w2 = p.V, p.T * 1.05, W - p.V, W - v(8, 9)
    f, g = _espina(W, p.asta * v(80, 117))
    fuera, dentro, r, rx, ry = v(98, 96), v(80, 70), v(34, 36), v(120, 124), 108
    return Trazo().redondeado(
        (w2, H), (0, H, rx, ry), (0, f(0), fuera, fuera), (x, f(x), dentro, dentro), (x, T, r, r), (0, T),
        (0, 0), (W, 0, rx, ry), (W, g(W), fuera, fuera), (V, g(V), dentro, dentro), (V, H - T, r, r), (w2, H - T)), W


def T(p):
    W = p.w(280, 300)
    V = p.V + p.v(0, 1)
    x = (W - V) / 2
    return Trazo().poligono(x, 0, x, H - p.T, 0, H - p.T, 0, H, W, H, W, H - p.T, x + V, H - p.T, x + V, 0), W


def U(p):
    W, V = p.w(290, 312), p.V
    _, za, zi, zb = p.abajo
    t = cuenco(Trazo().m(0, H).l(V, H, V, zb), p, V, W - V, zi).l(W - V, H, W, H, W, za)
    return fondo(t, p, 0, W).z(), W


def _uve(x0, x1, W, a, pie, y):
    """Una V entre x0 y x1: a, lo que mide de ancho cada brazo arriba; pie, la punta de abajo; y, a
    qué altura llega el hueco."""
    c = (x0 + x1) / 2
    return Trazo().poligono(c - pie / 2, 0, x0, H, x0 + a, H, c, y, x1 - a, H, x1, H, c + pie / 2, 0)


def V(p):
    W = p.w(306, 330)
    return _uve(0, W, W, p.D + p.v(2, 4), p.asta * p.v(66, 98), p.v(162, 208)), W


def W(p):
    v = p.v
    ancho, c = p.w(462, 506), p.w(462, 506) / 2
    a, b, f, e = v(69, 104), v(64, 96), v(62, 93), v(88, 92)     # brazo, pie, pico de en medio y desplome
    d = e + b / 2 + 1
    return Trazo().poligono(0, H, a, H, d, v(202, 210), c - f / 2, H, c + f / 2, H, ancho - d, v(202, 210), ancho - a, H,
                            ancho, H, ancho - e, 0, ancho - e - b, 0, c, v(494, 484), e + b, 0, e, 0), ancho


def X(p):
    v = p.v
    W = p.w(310, 336)
    c, g, f, e, m = W / 2, p.D + v(4, 5), p.D, v(9, 11), v(38, 58)
    return Trazo().poligono(0, 0, c - m, 368, e, H, e + f, H, c, v(448, 474), W - e - f, H, W - e, H, c + m, 368, W, 0,
                            W - g, 0, c, v(280, 248), g, 0), W


def Y(p):
    W = p.w(300, 324)
    a, x = p.D + 2, (W - p.V) / 2
    return Trazo().poligono(x, 0, x, LINEA_BAJA, 0, H, a, H, W / 2, p.v(354, 398), W - a, H, W, H, x + p.V, LINEA_BAJA, x + p.V, 0), W


def Z(p):
    v = p.v
    W = p.w(280, 300)
    T, w2, g, q = p.T, W - v(4, 5), v(78, 120), v(7, 8)
    return Trazo().poligono(0, 0, 0, T + 6, w2 - g, H - T, q, H - T, q, H, w2, H, w2, H - T - 6, g, T, W, T, W, 0), W


# ---- las otras formas
def S_redonda(p):
    """ss01: acaba en dos puntas, como la C, y se cierra menos que ella."""
    v = p.v
    W = p.w(280, 304)
    V, x, w2 = p.V, W - p.V, W - v(8, 9)
    f, g = _espina(W, p.asta * v(79, 116))
    fuera, dentro, k, r2 = v(98, 96), v(80, 65), 0.38, math.sqrt(2)
    _, ya, yi, yb = p.arriba
    z, za, zi, zb = p.abajo
    a, b = APERTURA[0] + 18, APERTURA[1] - 13
    t = Trazo().m(w2, a).l(w2, ya).q(w2 / 2, H + SOBRA, "v", p.kv, p.kh).q(0, ya, "h", p.kh, p.kv)

    def baja(x0, y0, d0, x1, y1, d1, s):
        """De un costado al otro por un borde de la espina."""
        t.l(x0, y0 + s * d0)
        t.c(x0, y0 + s * d0 * k, x0 + s * d0 / r2 * k, y0 - s * d0 / r2 * k, x0 + s * d0 / r2, y0 - s * d0 / r2)
        t.l(x1 - s * d1 / r2, y1 + s * d1 / r2)
        t.c(x1 - s * d1 / r2 * k, y1 + s * d1 / r2 * k, x1, y1 - s * d1 * k, x1, y1 - s * d1)

    baja(0, f(0), fuera, x, f(x), dentro, 1)
    cuenco(t.l(x, zb), p, x, V, zi).l(V, b, 0, b, 0, za).q(W / 2, z, "v", p.kv, p.kh).q(W, za, "h", p.kh, p.kv)
    baja(W, g(W), fuera, V, g(V), dentro, -1)
    return boveda(t.l(V, yb), p, V, w2 - V, yi).l(w2 - V, a).z(), W


def W_cruzada(p):
    """ss02: dos uves que se cruzan, como en la placa de Doctor Waksman."""
    v = p.v
    w, d = p.w(296, 324), p.w(146, 146)
    t = Trazo()
    for x in (0, d):
        t.mas(_uve(x, x + w, w, v(60, 77), v(56, 75), v(141, 184)))
    return t, w + d


ALFABETO = {"A": A, "B": B, "C": C, "D": D, "E": E, "F": F, "G": G, "H": H_, "I": I, "J": J, "K": K, "L": L, "M": M,
            "N": N, "O": O, "P": P, "Q": Q, "R": R, "S": S, "T": T, "U": U, "V": V, "W": W, "X": X, "Y": Y, "Z": Z}
