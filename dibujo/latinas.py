"""Las letras de otras lenguas que no se hacen con un acento: Æ, Œ, Ø, Þ, Ð, Ł, ẞ…

Siguen la regla de las dos líneas. La Æ tiene la barra de la A en la de abajo y la lengüeta de la E
en la de arriba, y la Ħ usa las dos a la vez.
"""
import math

from .cifras import corte, tres
from .letras import APERTURA, B, C, D, E, G, H_, I, K, L, N, O, T, U, Y, boveda, cima, cintura, cuenco, fondo
from .medidas import ALTO as H, CENTRO, LINEA_ALTA, LINEA_BAJA
from .trazo import Trazo


def _brazos(t, p, x, W, T_, y0=0):
    """El lado derecho de la E, desde la esquina de arriba hasta la de abajo: x, el borde del asta."""
    m, y, w2 = p.B / 2, LINEA_ALTA, W - p.v(4, 5)
    lengua = x + (W - x) * 0.70
    t.l(w2, H, w2, H - T_, x, H - T_, x, y + m, lengua, y + m, lengua, y - m, x, y - m)
    return t.l(x, T_, W, T_, W, 0) if y0 == 0 else t


def AE(p):
    """La A y la E comparten el asta de en medio."""
    v = p.v
    V, hueco, T_ = p.V * v(0.96, 0.92), v(128, 84), p.T * 0.98
    x1 = V + hueco                                   # el borde izquierdo del asta de en medio
    W, r = x1 + V + v(166, 150), p.ry
    a = (x1 + V) / 2                                 # donde acaba el arco
    t = Trazo().m(0, 0).l(0, H - r).q(a, H, "v", p.kv, p.kh)
    _brazos(t, p, x1 + V, W, T_)
    b0, b1 = LINEA_BAJA - p.B / 2, LINEA_BAJA + p.B / 2
    t.l(x1, 0, x1, b0, V, b0, V, 0).z()
    c = V + hueco * 0.5
    t.m(V, b1, hueco=True).l(x1, b1, x1, H - T_, c, H - T_)
    return t.q(V, H - T_ - p.ri, "h", p.kh, p.kv).z(), W


def OE(p):
    v = p.v
    V, hueco, T_ = p.V * v(0.96, 0.92), v(128, 84), p.T * 0.98
    x1 = V + hueco
    W, r = x1 + V + v(166, 150), p.ry
    a, c = (x1 + V) / 2, V + hueco * 0.5
    t = Trazo().m(0, r).l(0, H - r).q(a, H, "v", p.kv, p.kh)
    _brazos(t, p, x1 + V, W, T_).l(a, 0).q(0, r, "h", p.kh, p.kv).z()
    t.m(V, T_ + p.ri, hueco=True).q(c, T_, "v", p.kv, p.kh).l(x1, T_, x1, H - T_, c, H - T_)
    return t.q(V, H - T_ - p.ri, "h", p.kh, p.kv).z(), W


def raya_oblicua(x0, y0, x1, y1, e):
    """Una raya de grueso e, medido en horizontal, con los dos extremos cortados en horizontal."""
    return Trazo().poligono(x0 - e / 2, y0, x1 - e / 2, y1, x1 + e / 2, y1, x0 + e / 2, y0)


def Oslash(p):
    """La raya es más fina que el asta, para que el hueco no se ciegue."""
    t, W = O(p)
    s = p.v(18, 24)
    return t.mas(raya_oblicua(s, -52, W - s, H + 52, p.v(52, 62))), W


def Thorn(p):
    """La P con el ojo más abajo, para que asome el asta por arriba."""
    v = p.v
    W, V, m, a = p.w(286, 312), p.V, 0.66, v(112, 108)
    y0, techo = v(76, 82), H - a
    t = Trazo().redondeado((0, 0), (0, H), (V, H), (V, techo), (W, techo, p.cx, p.cy), (W, y0 + m * (W - V), 66, v(66, 72)), (V, y0), (V, 0))
    x, yb = W - V, y0 + p.L
    y1 = yb + m * (x - V)
    largo = math.hypot(x - V, y1 - yb)
    return t.redondeado((V, yb), (x, y1, 0.72 * largo, 64), (x, techo - p.T, p.iy, p.ix), (V, techo - p.T), hueco=True), W


def _atravesada(f, y, sale, entra):
    """Una letra con una raya más: lo que sale por la izquierda y hasta dónde entra."""
    def g(p):
        t, W = f(p)
        a, m = p.v(*sale), p.B * 0.92 / 2
        return t.mueve(a).mas(Trazo().caja(0, y - m, a + entra(p, W), y + m)), W + a
    return g


Eth = _atravesada(D, LINEA_ALTA, (40, 36), lambda p, W: p.V + p.v(74, 52))


def Hbar(p):
    t, W = H_(p)
    a, m = p.v(34, 32), p.B * 0.92 / 2
    return t.mueve(a).mas(Trazo().caja(0, LINEA_ALTA - m, W + 2 * a, LINEA_ALTA + m)), W + 2 * a


def Tbar(p):
    t, W = T(p)
    m, s = p.B * 0.92 / 2, p.v(52, 46)
    return t.mas(Trazo().caja(s, LINEA_BAJA - m, W - s, LINEA_BAJA + m)), W


def Lslash(p):
    t, W = L(p)
    v = p.v
    a, V, y, d, e = v(44, 40), p.V, LINEA_ALTA - 25, v(50, 48), v(66, 84) / 2
    x0, x1 = 0, a + V + v(62, 58)
    y0, y1 = y - d * (a + V / 2) / (a + V / 2), y + d * (x1 - a - V / 2) / (a + V / 2)
    return t.mueve(a).mas(Trazo().poligono(x0, y0 - e, x0, y0 + e, x1, y1 + e, x1, y1 - e)), W + a


def _cola(p, W):
    """El gancho que baja del asta que acaba en W."""
    v = p.v
    V, g, y, x = p.asta * v(70, 101), p.T * 0.92, -v(158, 166), W - v(170, 192)
    r = Trazo().m(W - V, 40).l(W, 40, W, y + 96).q(W - v(104, 118), y, "v", p.kv, p.kh).l(x, y, x, y + g, W - V - v(26, 22), y + g)
    return r.q(W - V, y + g + v(34, 30), "h", 0.6, 0.6).z()


def Eng(p):
    """La N con un gancho en el asta de la derecha."""
    t, W = N(p)
    return t.mas(_cola(p, W)), W


def Nhook(p):
    """Ɲ: el mismo gancho, en el asta de la izquierda."""
    t, W = N(p)
    s = p.v(100, 91)
    return t.mueve(s).mas(_cola(p, s + p.asta * p.v(70, 101))), W + s


def _gancho(p, x, ancho):
    """El gancho de arriba: sale del trazo en x hacia la derecha, dobla y baja."""
    v = p.v
    V, g, y = p.V * v(0.86, 0.82), p.T * 0.92, H - v(168, 176)
    X = x + ancho
    t = Trazo().m(x, H).l(X - v(74, 78), H).q(X, H - v(76, 80), "h", p.kh, p.kv).l(X, y, X - V, y, X - V, H - g - v(30, 26))
    return t.q(X - V - v(30, 22), H - g, "v", 0.6, 0.6).l(x, H - g).z()


def _con_gancho_a_la_izquierda(f):
    """Ɓ, Ɗ."""
    def g(p):
        t, W = f(p)
        s = p.v(114, 134)
        return t.mueve(s).mas(_gancho(p, 0, s + p.V / 2).espejo(s + p.V / 2)), W + s
    return g


def _con_gancho_a_la_derecha(f, a):
    """Ƙ, Ƴ."""
    def g(p):
        t, W = f(p)
        x, s = W - p.v(60, 84), p.v(*a)
        return t.mas(_gancho(p, x, W + s - x)), W + s
    return g


def Obar(p):
    t, W = O(p)
    m = p.B * 0.9 / 2
    return t.mas(Trazo().caja(p.V / 2, CENTRO - m, W - p.V / 2, CENTRO + m)), W


def Eszett(p):
    """El arco de la A, la cintura del 3 y el pie de la S."""
    v = p.v
    W = p.w(318, 356)
    W1, V, canal = W - v(10, 12), p.V, v(86, 62)
    _, ya, yi, yb = p.arriba
    x, x1, xn, yn, m, r = W - V, W1 - V, W - v(44, 60), LINEA_ALTA, p.B / 2, v(30, 34)
    xs = V + canal                                   # donde empiezan la lengüeta y el pie
    t = cima(Trazo().m(0, 0).l(0, ya), p, 0, W1)
    cintura(t, p, W1, W, xn, yn, 108).q(W - v(112, 118), 0, "v", 0.5523, 0.5523).l(xs, 0, xs, p.T, x - v(32, 38), p.T)
    t.q(x, p.T + v(32, 38), "h").l(x, yn - m - r).q(x - r, yn - m, "v").l(xs, yn - m, xs, yn + m, x1 - r, yn + m)
    t.q(x1, yn + m + r, "h").l(x1, yb).q((V + x1) / 2, yi, "v", p.kv, p.kh).q(V, yb, "h", p.kh, p.kv)
    return t.l(V, 0).z(), W


def Schwa(p):
    """Ə: el 6 en un espejo, con la esquina de la barra en punta."""
    W, V, T_ = p.w(284, 306), p.V, p.T * 0.9
    x, y, a = W - V, LINEA_ALTA + T_ / 2, corte(p)
    _, ya, yi, yb = p.arriba
    _, za, zi, zb = p.abajo
    t = fondo(cima(Trazo().m(0, a).l(0, ya), p, 0, W).l(W, za), p, 0, W).l(0, y, x, y, x, yb)
    boveda(t, p, x, V, yi).l(V, a).z()
    return cuenco(t.m(V, zb, hueco=True), p, V, x, zi).l(x, y - T_, V, y - T_).z(), W


def Ezh(p):
    """Ʒ: el brazo y la diagonal de la Z, y la panza de abajo del 3."""
    v = p.v
    W, V, m, r, b = p.w(280, 304), p.V, p.B / 2, v(34, 40), H - APERTURA[0] - 12
    x, w2, yn = W - V, W - v(8, 10), LINEA_ALTA - 10
    _, za, zi, zb = p.abajo
    xw, xn = v(92, 84), v(196, 206)                    # la punta de la lengüeta y donde la diagonal toca la panza
    t = Trazo().m(0, H).l(w2, H, w2, H - p.T - 4, xn, yn + m)
    t.c(xn + 0.62 * (W - xn), yn + m - 2, W, yn - v(26, 24), W, yn - v(82, 90))
    fondo(t.l(W, za), p, 0, W).l(0, b, V, b, V, zb)
    cuenco(t, p, V, x, zi).l(x, yn - m - r).q(x - r, yn - m, "v").l(xw, yn - m)
    d = v(82, 120)
    return t.l(w2 - d, H - p.T, 0, H - p.T).z(), W


def Gbar(p):
    """Ǥ: la G con una raya en el pie."""
    t, W = G(p)
    y, m = 148, p.B * 0.31
    return t.mas(Trazo().caja(W - p.V - p.v(40, 32), y - m, W + p.v(40, 36), y + m)), W + p.v(40, 36)


def _partida(f, a):
    """Una letra atravesada por una raya en el centro: Ɨ, Ʉ."""
    def g(p):
        t, W = f(p)
        s, m = p.v(*a), p.B * 0.86 / 2
        return t.mueve(s).mas(Trazo().caja(0, CENTRO - m, W + 2 * s, CENTRO + m)), W + 2 * s
    return g


Ibar, Ubar = _partida(I, (56, 50)), _partida(U, (34, 32))
espejo = lambda f: lambda p: (lambda r: (r[0].espejo(r[1]), r[1]))(f(p))


LATINAS = {"Æ": AE, "Œ": OE, "Ø": Oslash, "Þ": Thorn, "Ð": Eth, "Đ": Eth, "Ħ": Hbar, "Ŧ": Tbar, "Ł": Lslash, "Ŋ": Eng, "ẞ": Eszett,
           "Ə": Schwa, "Ʒ": Ezh, "Ǥ": Gbar, "Ɨ": Ibar, "Ʉ": Ubar, "Ɔ": espejo(C), "Ɛ": espejo(tres), "Ǝ": espejo(E), "Ɵ": Obar,
           "Ɲ": Nhook, "Ɓ": _con_gancho_a_la_izquierda(B), "Ɗ": _con_gancho_a_la_izquierda(D),
           "Ƙ": _con_gancho_a_la_derecha(K, (92, 104)), "Ƴ": _con_gancho_a_la_derecha(Y, (92, 104))}
