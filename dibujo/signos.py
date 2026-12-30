"""Puntuación, símbolos, monedas y flechas.

Los que llevan una letra dentro (©, ª, №…) la dibujan con sus propias medidas, más gruesa y más
ancha, y luego la encogen por igual en los dos sentidos. Así el trazo no se queda flaco ni la letra
se deforma.
"""
import math

from .cifras import CIFRAS, corte
from .acentos import onda
from .letras import APERTURA, A, B, C, G, M, N, O, P, R, S, S_redonda, T, W, Y, _ce, _ce_dentro, boveda, cima
from .medidas import ALTO as H, CENTRO, LINEA_ALTA, LINEA_BAJA, SOBRA
from .trazo import Trazo

caja = lambda x0, y0, x1, y1, hueco=False: Trazo().caja(x0, y0, x1, y1, hueco)
espejo = lambda f: lambda p: (lambda r: (r[0].espejo(r[1]), r[1]))(f(p))


# ---- puntos y comas
def punto(p):
    return caja(0, 0, p.pw, p.ph), p.pw


def _rabillo(w, y0, y1):
    """El rabillo de la coma y de las comillas, cortado en recto."""
    return w * 0.52, y1, w * 0.06, y1, w * 0.34, y0


def coma(p):
    w, h = p.pw, p.ph
    return Trazo().poligono(0, 0, 0, h, w, h, w, 0, *_rabillo(w, 0, -86)), w


def dospuntos(p):
    w, h = p.pw, p.ph
    return caja(0, 0, w, h).mas(caja(0, 400, w, 400 + h)), w


def puntoycoma(p):
    return coma(p)[0].mas(caja(0, 400, p.pw, 400 + p.ph)), p.pw


def puntos(p):
    w, h, s = p.pw, p.ph, p.pw + 66
    return caja(0, 0, w, h).mas(caja(s, 0, s + w, h), caja(2 * s, 0, 2 * s + w, h)), 2 * s + w


def volado(p):
    return caja(0, CENTRO - p.ph / 2, p.pw, CENTRO + p.ph / 2), p.pw


def bala(p):
    r = p.v(86, 104)
    return Trazo().ovalo(0, CENTRO - r * 1.06, 2 * r, CENTRO + r * 1.06, 0.58, 0.58), 2 * r


def exclama(p):
    w, h, k = p.pw, p.ph, p.v(12, 18)
    y = h + p.v(86, 96)
    return Trazo().poligono(k, y, -2, H, w + 2, H, w - k, y).mas(caja(0, 0, w, h)), w


def interroga(p):
    v = p.v
    W, V, a = p.w(270, 292), p.V, APERTURA[0]
    x, w, h = W - V, p.pw, p.ph
    _, ya, yi, yb = p.arriba
    xs, ys = v(104, 104), h + v(86, 96)
    xe = xs + V
    t = cima(Trazo().m(0, a).l(0, ya), p, 0, W).l(W, v(448, 452)).c(W, v(366, 372), xe, v(366, 372), xe, v(288, 296))
    t.l(xe, ys, xs, ys, xs, v(312, 306)).c(xs, v(400, 396), x, v(402, 398), x, v(476, 474)).l(x, yb)
    m = (xs + xe - w) / 2
    return boveda(t, p, x, V, yi).l(V, a).z().mas(caja(m, 0, m + w, h)), W


def del_reves(f):
    return lambda p: (lambda r: (r[0].gira(r[1], H), r[1]))(f(p))


# ---- rayas, barras y paréntesis
def _raya(n, g):
    def f(p):
        W, m = p.v(n, g), p.B / 2 + 4
        return caja(0, CENTRO - m, W, CENTRO + m), W
    return f


guion, raya, rayalarga = _raya(162, 176), _raya(316, 340), _raya(556, 600)


def subrayado(p):
    return caja(0, -130, 500, -130 + p.B), 500


def _extremos(p):
    return -p.v(60, 70), H + p.v(50, 60)


def parentesis(p):
    v = p.v
    W, V = v(178, 206), p.V * 0.96
    (y0, y1), r, e, u = _extremos(p), 180, v(68, 84), v(18, 16)
    t = Trazo().m(0, y0 + r).l(0, y1 - r).q(W, y1, "v", 0.6, 0.5).l(W, y1 - e).q(V, y1 - r - u, "h", 0.5, 0.6)
    return t.l(V, y0 + r + u).q(W, y0 + e, "v", 0.6, 0.5).l(W, y0).q(0, y0 + r, "h", 0.5, 0.6).z(), W


def corchete(p):
    W, V, e = p.v(166, 200), p.V * 0.96, p.v(68, 84)
    y0, y1 = _extremos(p)
    return Trazo().poligono(0, y0, 0, y1, W, y1, W, y1 - e, V, y1 - e, V, y0 + e, W, y0 + e, W, y0), W


def llave(p):
    v = p.v
    q, W, V, e, n, c = v(48, 52), v(188, 218), p.V * 0.92, v(68, 82), v(24, 30), CENTRO
    y0, y1 = _extremos(p)
    return Trazo().poligono(q, y0, q, c - 60, 0, c - n, 0, c + n, q, c + 60, q, y1, W, y1, W, y1 - e, q + V, y1 - e, q + V, c + 62,
                            q + V * 0.66, c, q + V, c - 62, q + V, y0 + e, W, y0 + e, W, y0), W


def angular(p):
    """⟨"""
    v = p.v
    W, g, c = v(196, 226), p.D * 0.98, CENTRO
    y0, y1 = _extremos(p)
    return Trazo().poligono(0, c, W - g, y1, W, y1, g, c, W, y0, W - g, y0), W


def barra(p):
    W, g = p.v(300, 330), p.D * 0.94
    return Trazo().poligono(0, -60, W - g, H + 60, W, H + 60, g, -60), W


def pleca(p):
    V = p.V * 0.86
    return caja(0, -100, V, H + 100), V


def pleca_partida(p):
    V = p.V * 0.86
    return caja(0, -100, V, CENTRO - 60).mas(caja(0, CENTRO + 60, V, H + 100)), V


def dobles_plecas(p):
    V = p.V * 0.86
    s = V + p.v(70, 78)
    return caja(0, -100, V, H + 100).mas(caja(s, -100, s + V, H + 100)), s + V


# ---- comillas
def _par(f, n, g):
    """El mismo signo, dos veces."""
    def dos(p):
        t, w = f(p)
        s = w + p.v(n, g)
        return Trazo().mas(t, t.mueve(s)), s + w
    return dos


def recta(p):
    V, k = p.V * 0.98, p.v(10, 14)
    return Trazo().poligono(k, H - 240, 0, H, V, H, V - k, H - 240), V


def cierra(p):
    w, h, g = p.pw, p.v(84, 104), p.v(180, 206)
    return Trazo().poligono(0, H - h, 0, H, w, H, w, H - h, *_rabillo(w, H - h, H - g)), w


def abre(p):
    t, w = cierra(p)
    return t.gira(w, 2 * H - p.v(180, 206)), w


def baja(p):
    t, w = cierra(p)
    return t.mueve(0, p.v(84, 104) - H), w


def angulo(p):
    W, g, h, c = p.v(138, 156), p.v(74, 100), 175, CENTRO
    return Trazo().poligono(0, c, W - g, c + h, W, c + h, g, c, W, c - h, W - g, c - h), W


rectas, cierran, abren, bajan = _par(recta, 52, 54), _par(cierra, 50, 52), _par(abre, 50, 52), _par(baja, 50, 52)


def angulos(p):
    t, W = angulo(p)
    s = p.v(122, 152)
    return Trazo().mas(t, t.mueve(s)), s + W


def prima(p):
    """′, de pies y minutos: inclinada, para no confundirla con el apóstrofo."""
    w, k, s = p.V * 0.9, p.v(34, 46), p.v(60, 70)
    return Trazo().poligono(0, H - 230, s, H, s + w, H, k, H - 230), s + w


# ---- cuentas. Todos miden lo mismo de ancho, para que las cuentas casen en columna
CUENTA = (316, 340)


def _e(p):
    return p.v(66, 92) / 2


def mas(p):
    W, e, f, h, y = p.v(*CUENTA), _e(p), p.V * 0.48, 170, CENTRO
    c = W / 2
    return Trazo().poligono(c - f, y - h, c - f, y - e, 0, y - e, 0, y + e, c - f, y + e, c - f, y + h, c + f, y + h, c + f, y + e,
                            W, y + e, W, y - e, c + f, y - e, c + f, y - h), W


def menos(p):
    W, e = p.v(*CUENTA), _e(p)
    return caja(0, CENTRO - e, W, CENTRO + e), W


def igual(p):
    W, e, d = p.v(*CUENTA), _e(p), p.v(74, 82)
    return caja(0, CENTRO - d - e, W, CENTRO - d + e).mas(caja(0, CENTRO + d - e, W, CENTRO + d + e)), W


def distinto(p):
    t, W = igual(p)
    g, s = p.D * 0.66, p.v(118, 124)
    return t.mas(Trazo().poligono(W / 2 - s / 2 - g / 2, CENTRO - 205, W / 2 + s / 2 - g / 2, CENTRO + 205,
                                  W / 2 + s / 2 + g / 2, CENTRO + 205, W / 2 - s / 2 + g / 2, CENTRO - 205)), W


def por(p):
    W, f, y, h, k = p.v(*CUENTA), p.V * 0.7, CENTRO, 160, p.v(39, 50)
    c = W / 2
    return Trazo().poligono(0, y - h, c - f * 0.72, y, 0, y + h, f, y + h, c, y + k, W - f, y + h, W, y + h, c + f * 0.72, y,
                            W, y - h, W - f, y - h, c, y - k, f, y - h), W


def entre(p):
    t, W = menos(p)
    w, d, y = p.V * 1.02, p.v(90, 78), CENTRO
    x = (W - w) / 2
    return t.mas(caja(x, y + d, x + w, y + 172), caja(x, y - 172, x + w, y - d)), W


def masmenos(p):
    t, W = mas(p)
    return t.mueve(0, 48).mas(caja(0, 58, W, 58 + 2 * _e(p))), W


def menor(p):
    W, y, e, h = p.v(*CUENTA), CENTRO, p.v(72, 96), 178
    return Trazo().poligono(0, y - e * 0.5, 0, y + e * 0.5, W, y + h, W, y + h - e, W * 0.36, y, W, y - h + e, W, y - h), W


def menorigual(p):
    t, W = menor(p)
    e = 2 * _e(p)
    return t.mueve(0, 62).mas(caja(0, 58 - e * 0.1, W, 58 + e * 0.9)), W


def virgulilla(p):
    W = p.v(*CUENTA)
    return onda(W / 2, p.v(33, 45), p.v(32, 32), CENTRO).mueve(W / 2), W


def casi(p):
    W, d = p.v(*CUENTA), p.v(72, 82)
    e, a = p.v(30, 39), p.v(27, 26)
    return Trazo().mas(*[onda(W / 2, e, a, CENTRO + y).mueve(W / 2) for y in (d, -d)]), W


def negacion(p):
    W, e, f, y = p.v(*CUENTA), _e(p), p.V * 0.96, CENTRO
    return Trazo().poligono(0, y - e, 0, y + e, W, y + e, W, y - 150, W - f, y - 150, W - f, y - e), W


def angulillo(p):
    v = p.v
    W, a, h = v(296, 326), p.D + v(4, 6), 250
    q, c, y = a * 0.42, W / 2, H - h
    return Trazo().poligono(0, y, c - q, H, c + q, H, W, y, W - a, y, c, y + h * (c - a) / (c - q), a, y), W


def infinito(p):
    """Dos óvalos que se pisan, con la tensión de la O."""
    v = p.v
    a, h, e, f = v(236, 270), v(128, 138), p.V * 0.82, p.C * 0.86
    t = Trazo()
    for x in (0, a - e * 1.02):
        t.ovalo(x, CENTRO - h, x + a, CENTRO + h, 0.6, 0.6)
    for x in (0, a - e * 1.02):
        t.ovalo(x + e, CENTRO - h + f, x + a - e, CENTRO + h - f, 0.6, 0.6, hueco=True)
    return t, 2 * a - e * 1.02


def raiz(p):
    v = p.v
    e, g, W = p.T * 0.92, p.D * 0.86, v(372, 420)
    return Trazo().poligono(0, 330, 0, 330 + e, g * 1.05, 330 + e, v(142, 168), 190, W * 0.62, H + 40, W + 40, H + 40, W + 40, H + 40 - e,
                            W * 0.62 + g * 0.72, H + 40 - e, v(142, 168) + g * 0.42, 0, v(142, 168) - g * 0.42, 0, g * 0.36, 330), W + 40


# ---- signos que llevan letras o cifras
def _pequena(f, p, escala, ancho, asta, brazo=None):
    t, w = f(p.chica(ancho, asta, brazo))
    return t.escala(escala), w * escala


def ordinal(f):
    """ª, º: la letra a media altura, sobre una raya."""
    def g(p):
        t, w = _pequena(f, p, 0.5, p.v(1.10, 1.22), p.v(1.5, 1.36), p.v(1.42, 1.34))
        e = p.v(38, 48)
        y = H - 0.5 * (H + SOBRA)
        return t.mueve(0, y).mas(caja(0, y - e - p.v(48, 44), w, y - p.v(48, 44))), w
    return g


ordinal_a, ordinal_o = ordinal(A), ordinal(O)


def grado(p):
    r, a, e, f = p.v(94, 106), p.v(98, 106), p.v(40, 54), p.v(39, 50)
    y = H + SOBRA - a
    t = Trazo().ovalo(0, y - a, 2 * r, y + a, 0.58, 0.58)
    return t.ovalo(e, y - a + f, 2 * r - e, y + a - f, 0.58, 0.58, hueco=True), 2 * r


def asterisco(p):
    """Seis brazos iguales, a 60 grados."""
    r, e = p.v(142, 150), p.v(24, 33)
    y, t = H - r, Trazo()
    c = r * math.cos(math.radians(30)) + e * 0.5
    for g in (90, 30, 150):
        u, s = math.cos(math.radians(g)), math.sin(math.radians(g))
        t.poligono(*[q for a, b in ((-r, -e), (-r, e), (r, e), (r, -e)) for q in (c + a * u - b * s, y + a * s + b * u)])
    return t, 2 * c


def almohadilla(p):
    v = p.v
    W, f, e, s = v(404, 440), v(61, 82), v(60, 80), v(32, 34)
    x1 = v(88, 96)
    x2, t = W - x1 - f - s, Trazo()
    for x in (x1, x2):
        t.poligono(x, 40, x + s, H - 40, x + s + f, H - 40, x + f, 40)
    return t.mas(caja(0, 204, W - s * 0.6, 204 + e), caja(s * 0.6, H - 204 - e, W, H - 204)), W


def _tanto(p):
    """El cero del % y del ‰."""
    return _pequena(CIFRAS["zero"], p, 0.52, p.v(1.16, 1.24), p.v(1.46, 1.32), p.v(1.36, 1.28))


def porcien(p):
    t, w = _tanto(p)
    v = p.v
    W, g, s = 2 * w + v(118, 128), p.D * 0.78, v(100, 112)
    c, y = W / 2, H * 0.48
    r = Trazo().mas(t.mueve(0, y), t.mueve(W - w, 0))
    return r.poligono(c - s - g / 2, 0, c + s - g / 2, H, c + s + g / 2, H, c - s + g / 2, 0), W


def pormil(p):
    t, W = porcien(p)
    o, w = _tanto(p)
    s = w + p.v(48, 44)
    return t.mas(o.mueve(W - w + s, 0)), W + s


def ampersand(p):
    """La de los rotulistas: una épsilon con un rabillo arriba y otro abajo."""
    t, W = CIFRAS["three"](p)
    f, c, h = p.V * 0.44, W / 2, 66
    return t.espejo(W).mas(caja(c - f, H - p.T * 0.5, c + f, H + h), caja(c - f, -h, c + f, p.T * 0.5)), W


def arroba(p):
    """La A de Xerea dentro de un aro con las curvas de la O."""
    v = p.v
    a, w = _pequena(A, p, 0.54, v(1.24, 1.34), v(1.42, 1.28), v(1.34, 1.24))
    e, f, g = v(58, 78), v(52, 64), v(48, 50)
    W, y0, y1, yb = w + 2 * (e + g), -78, H + 30, 150
    r, i, x = v(172, 176), v(126, 122), e + g + w
    t = a.mueve(e + g, yb)
    t.m(x - 4, yb).l(W, yb, W, y1 - r).q(W / 2, y1, "v", p.kv, p.kh).q(0, y1 - r, "h", p.kh, p.kv)
    t.l(0, y0 + r).q(W / 2, y0, "v", p.kv, p.kh).l(W * 0.86, y0, W * 0.86, y0 + f, W / 2, y0 + f)
    t.q(e, y0 + f + i, "h", p.kh, p.kv).l(e, y1 - f - i).q(W / 2, y1 - f, "v", p.kv, p.kh).q(W - e, y1 - f - i, "h", p.kh, p.kv)
    return t.l(W - e, yb + f, x - 4, yb + f).z(), W


def _en_aro(f):
    """©, ®, ℗: la letra, entera y sin deformar, en un aro a la altura de las mayúsculas."""
    def g(p):
        v = p.v
        t, w = _pequena(f, p, 0.52, v(1.20, 1.30), v(1.30, 1.16), v(1.26, 1.14))
        W, e, d = v(540, 560), v(48, 62), v(46, 58)
        y0, y1 = -SOBRA, H + SOBRA
        r = Trazo().ovalo(0, y0, W, y1, 0.58, 0.58).ovalo(e, y0 + d, W - e, y1 - d, 0.58, 0.58, hueco=True)
        return r.mas(t.mueve((W - w) / 2, (H - 0.52 * H) / 2)), W
    return g


copyright_, registrada, fonograma = _en_aro(C), _en_aro(R), _en_aro(P)


def marca(p):
    v = p.v
    a, w = _pequena(T, p, 0.46, v(1.10, 1.16), v(1.42, 1.22), v(1.34, 1.18))
    b, z = _pequena(M, p, 0.46, v(1.10, 1.16), v(1.42, 1.22), v(1.34, 1.18))
    y, s = H - 0.46 * H, w + v(38, 34)
    return Trazo().mas(a.mueve(0, y), b.mueve(s, y)), s + z


def numero(p):
    """№"""
    n, w = N(p)
    o, z = _pequena(O, p, 0.5, p.v(1.10, 1.22), p.v(1.5, 1.36), p.v(1.42, 1.34))
    y, x, e = H - 0.5 * (H + SOBRA), w + p.v(58, 48), p.v(38, 48)
    return n.mas(o.mueve(x, y), caja(x, y - e - p.v(48, 44), x + z, y - p.v(48, 44))), x + z


def parrafo(p):
    """§: dos eses enlazadas, que dejan un hueco cerrado en medio. Las dos mitades son la misma,
    girada, así que solo se dibuja una."""
    v = p.v
    W, V, T_, e = p.w(276, 300), p.V * v(0.92, 0.84), p.T * v(0.90, 0.80), v(68, 86)
    y1, c, m, d = H, (H - 70) / 2, 0.62, v(94, 104)        # lo alto, el centro, la pendiente y lo que se aparta cada diagonal
    x, w2 = W - V, W - v(8, 9)
    borde = lambda s: lambda x: c + d + s * e / 2 - m * (x - W / 2)
    f, g = borde(-1), borde(1)                             # el borde de abajo y el de arriba de la diagonal alta
    f2, g2 = (lambda x: f(x) - 2 * d), (lambda x: g(x) - 2 * d)
    r, r2, r3 = v(74, 78), v(48, 40), v(30, 34)
    # la muesca de la izquierda: donde se separan el gancho de arriba y el hueco de en medio
    nx, h = v(30, 40), v(14, 18)
    ny = f(nx) + 2
    mitad = lambda t: (t.l(0, f(0) + r + h).c(0, f(0) + r * 0.45 + h, nx * 0.42, ny + r * 0.34, nx, ny)
                       .c(nx * 0.40, ny - r * 0.30, 0, ny - r * 0.62, 0, ny - r * 1.05)
                       .l(0, f2(0) + r).c(0, f2(0) + r * 0.40, r * 0.40, f2(r * 0.40), r * 0.92, f2(r * 0.92)))
    vuelta = lambda q: (W - q[0], 2 * c - q[1])
    t = Trazo().m(w2, y1).l(v(112, 118), y1).q(0, y1 - v(100, 102), "h")
    mitad(t)                                               # media silueta. La otra media es la misma, girada
    # el lado de dentro del gancho de abajo, hasta su punta
    t.l(x - r2 * 0.86, f2(x - r2 * 0.86)).c(x - r2 * 0.42, f2(x - r2 * 0.42), x, f2(x) - r2 * 0.40, x, f2(x) - r2)
    t.l(x, 2 * c - y1 + T_ + r3).q(x - r3, 2 * c - y1 + T_, "v").l(W - w2, 2 * c - y1 + T_)
    media = t.contornos[0]
    t.contornos[0] = media + [tuple([("l" if o[0] == "m" else o[0]), *map(vuelta, o[1:])]) for o in media]
    t.z()
    # el hueco
    return t.redondeado((V, f(V), r3, r3), (x, f(x), r2, r2), (x, g2(x), r3, r3), (V, g2(V), r2, r2), hueco=True), W


def calderon(p):
    """¶"""
    v = p.v
    V, W, T_ = p.V * 0.84, v(392, 430), p.T * 0.9
    x2, x1 = W - V, W - 2 * V - v(64, 58)
    t = Trazo().redondeado((x1 + V, H), (0, H, v(150, 160), v(150, 158)), (0, 330, v(150, 158), v(150, 160)), (x1 + V, 330))
    return t.mas(caja(x1, -70, x1 + V, H), caja(x2, -70, x2 + V, H), caja(x1, H - T_, W, H)), W


def daga(p, doble=False):
    W, V, e = p.v(290, 316), p.V * 0.92, p.T * 0.94
    x, y = (W - V) / 2, 500
    t = caja(x, -70, x + V, H).mas(caja(0, y - e / 2, W, y + e / 2))
    return (t.mas(caja(0, 130 - e / 2, W, 130 + e / 2)) if doble else t), W


def doble_daga(p):
    return daga(p, True)


# ---- monedas
def euro(p):
    """La C con dos barras, una a cada lado de la línea de la E."""
    v = p.v
    W, a, d = p.w(282, 304), corte(p), v(54, 60)
    x, m, g, y = d + W * 0.72, v(40, 44), v(46, 44) / 2, LINEA_ALTA
    t = _ce(p, W, a).l(W, APERTURA[1], W - p.V, APERTURA[1])
    return _ce_dentro(p, t, W, a).mueve(d).mas(caja(0, y + g, x, y + g + m), caja(0, y - g - m, x - v(10, 12), y - g)), W + d


def libra(p):
    v = p.v
    W, V, Vr = v(300, 330), p.V, p.V * v(0.96, 0.88)
    _, ya, yi, yb = p.arriba
    x, a, w, y = v(44, 40), APERTURA[0] + 13, W - 4, CENTRO - 14
    t = Trazo().m(0, 0).l(0, p.T, x, p.T, x, ya).q((x + w) / 2, H + SOBRA, "v", p.kv, p.kh).q(w, ya, "h", p.kh, p.kv)
    t.l(w, a, w - Vr, a, w - Vr, yb)
    boveda(t, p, w - Vr, x + V, yi).l(x + V, p.T, W, p.T, W, 0).z()
    return t.mas(caja(0, y - p.B / 2, W * 0.8, y + p.B / 2)), W


def _palito(f, alto=84):
    """Un palo de arriba abajo por el centro, que solo asoma por fuera: $, ¢, ₲, ₵."""
    def g(p):
        t, W = f(p)
        h, c = p.V * 0.42, W / 2
        return t.mas(caja(c - h, H - p.T * 0.5, c + h, H + alto), caja(c - h, -alto, c + h, p.T * 0.5)), W
    return g


dolar, dolar_redondo, centavo, guarani = _palito(S), _palito(S_redonda), _palito(C, 74), _palito(G, 74)


def yen(p):
    t, W = Y(p)
    m, k = p.v(46, 56), p.v(26, 28)
    return t.mas(caja(k, 220, W - k, 220 + m), caja(k, 104, W - k, 104 + m)), W


def rupia(p):
    """La R sin asta, con dos palos. El segundo va en la línea de la E, y el ojo se cierra en la de la R."""
    v = p.v
    W, V, h = p.w(292, 316), p.V, v(96, 136)              # h, lo que mide la pata tumbada
    x, y0, y1, r = W - v(36, 30), LINEA_BAJA - p.B / 2, LINEA_BAJA + p.B / 2, H - p.T
    t = Trazo().m(0, H).l(W, H, W, r, x - 14, r).c(x - 5, r - 22, x, r - 46, x, r - 74).l(x, y0 + p.cy)
    t.q(x - p.cx, y0, "v", p.kv, p.kh).l(h, y0, W, 0, W - h, 0, 0, y0, 0, y1, x - V - p.ix, y1)
    t.q(x - V, y1 + p.iy, "h", p.kh, p.kv).l(x - V, r - p.iy).q(x - V - p.ix, r, "v", p.kv, p.kh).l(0, r).z()
    return t.mas(caja(0, LINEA_ALTA - p.B / 2, W, LINEA_ALTA + p.B / 2)), W


def _barras(f, *ys, sale=30, n=46, g=54, hasta=None):
    """Una letra atravesada por rayas a las alturas que se digan: ₦, ₩, ₱… Por la derecha salen lo
    mismo que por la izquierda, o llegan hasta donde se diga."""
    def h(p):
        t, W = f(p)
        m, fin = p.v(n, g), sale + (hasta(p) if hasta else W + sale)
        return t.mueve(sale).mas(*[caja(0, y - m / 2, fin, y + m / 2) for y in ys]), max(W + sale, fin)
    return h


def bitcoin(p):
    t, W = B(p)
    f, h, x = p.V * 0.36, 70, p.V + p.v(8, 4)
    s = x + 2 * f + p.v(38, 26)
    return t.mas(*[caja(q, y0, q + 2 * f, y1) for q in (x - f, s - f) for y0, y1 in ((H - 40, H + h), (-h, 40))]), W


# ---- flechas: la de la placa redonda de dirección única. El asta es tan gruesa como la de las letras
def _saeta(p, L, h, punta, pluma, muesca, s):
    """Tumbada y con la punta a la derecha. Las plumas levantan dos tercios de la punta."""
    e, k = p.V / 2, h * 0.64
    return [(0, k), (pluma, k), (pluma + s, e), (L - punta, e), (L - punta - 18, h), (L, 0), (L - punta - 18, -h), (L - punta, -e),
            (pluma + s, -e), (pluma, -k), (0, -k), (muesca, 0)]


def _flecha(p):
    L = p.v(536, 572)
    return _saeta(p, L, 176, p.v(156, 172), p.v(66, 74), p.v(31, 34), 20), L


def flecha_derecha(p):
    q, L = _flecha(p)
    return Trazo().poligono(*[v for x, y in q for v in (x, CENTRO + y)]), L


def flecha_arriba(p):
    h = p.v(182, 200)
    q = _saeta(p, H, h, p.v(172, 186), p.v(74, 82), p.v(35, 38), 22)
    return Trazo().poligono(*[v for x, y in q for v in (h - y, x)]), 2 * h


def flecha_abajo(p):
    t, W = flecha_arriba(p)
    return t.gira(W, H), W


def flecha_diagonal(grados):
    """Las cuatro diagonales: la misma flecha, girada."""
    def f(p):
        # algo más larga, porque la diagonal del cuadro lo es, y con la punta a 45 grados: así sus dos
        # bordes quedan uno a plomo y el otro a nivel
        L2 = p.v(640, 660)
        q = _saeta(p, L2, 176, 176 - 18, p.v(66, 74), p.v(31, 34), 20)
        a, b = math.cos(math.radians(grados)), math.sin(math.radians(grados))
        r = [((x - L2 / 2) * a - y * b, (x - L2 / 2) * b + y * a) for x, y in q]
        x0, x1 = min(x for x, _ in r), max(x for x, _ in r)
        y0, y1 = min(y for _, y in r), max(y for _, y in r)
        return Trazo().poligono(*[v for x, y in r for v in (x - x0, y - (y0 + y1) / 2 + CENTRO)]), x1 - x0
    return f


def _doble(p, L, h, punta):
    e = p.V / 2
    return [(0, 0), (punta + 18, h), (punta, e), (L - punta, e), (L - punta - 18, h), (L, 0), (L - punta - 18, -h), (L - punta, -e),
            (punta, -e), (punta + 18, -h)]


def flecha_doble(p):
    L = p.v(600, 640)
    return Trazo().poligono(*[v for x, y in _doble(p, L, 176, p.v(156, 172)) for v in (x, CENTRO + y)]), L


def flecha_doble_vertical(p):
    h = p.v(182, 200)
    return Trazo().poligono(*[v for x, y in _doble(p, H, h, p.v(172, 186)) for v in (h - y, x)]), 2 * h


def circulo_de_puntos(p):
    """◌, el hueco donde los programas enseñan un acento suelto."""
    r, t = p.v(17, 21), Trazo()
    for i in range(12):
        a = math.radians(30 * i)
        x, y = 150 + 140 * math.cos(a), CENTRO + 176 * math.sin(a)
        t.ovalo(x - r, y - r, x + r, y + r)
    return t, 300


SIGNOS = {
    ".": punto, ",": coma, ":": dospuntos, ";": puntoycoma, "…": puntos, "·": volado, "•": bala, "!": exclama, "¡": del_reves(exclama),
    "?": interroga, "¿": del_reves(interroga), "-": guion, "–": raya, "—": rayalarga, "_": subrayado, "(": parentesis, ")": espejo(parentesis),
    "[": corchete, "]": espejo(corchete), "{": llave, "}": espejo(llave), "⟨": angular, "⟩": espejo(angular), "/": barra, "\\": espejo(barra),
    "|": pleca, "¦": pleca_partida, "‖": dobles_plecas, "'": recta, '"': rectas, "’": cierra, "‘": abre, "”": cierran, "“": abren, "‚": baja,
    "„": bajan, "‹": angulo, "›": espejo(angulo), "«": angulos, "»": espejo(angulos), "′": prima, "″": _par(prima, 4, 0), "+": mas, "−": menos,
    "=": igual, "≠": distinto, "×": por, "÷": entre, "±": masmenos, "<": menor, ">": espejo(menor), "≤": menorigual, "≥": espejo(menorigual),
    "~": virgulilla, "≈": casi, "¬": negacion, "^": angulillo, "∞": infinito, "√": raiz, "°": grado, "ª": ordinal_a, "º": ordinal_o,
    "*": asterisco, "#": almohadilla, "%": porcien, "‰": pormil, "&": ampersand, "@": arroba, "©": copyright_, "®": registrada, "℗": fonograma,
    "™": marca, "№": numero, "§": parrafo, "¶": calderon, "†": daga, "‡": doble_daga, "€": euro, "$": dolar, "¢": centavo, "£": libra,
    "¥": yen, "₹": rupia, "₿": bitcoin, "₲": guarani, "₱": _barras(P, 560, 460), "₩": _barras(W, 400, 290, sale=14), "₦": _barras(N, 424, 286),
    "₽": _barras(P, 100, sale=50, n=54, g=66, hasta=lambda p: p.V + p.v(92, 84)), "→": flecha_derecha, "←": espejo(flecha_derecha), "↑": flecha_arriba, "↓": flecha_abajo,
    "↔": flecha_doble, "↕": flecha_doble_vertical, "↗": flecha_diagonal(45), "↖": flecha_diagonal(135), "↙": flecha_diagonal(225),
    "↘": flecha_diagonal(315), "◌": circulo_de_puntos,
}
