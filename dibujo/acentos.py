"""Los acentos. Se dibujan centrados en x = 0 y a la altura que les toca sobre una mayúscula, o bajo
ella. fuente.py los lleva al eje de cada letra.
"""
from .medidas import ALTO as H, SOBRA
from .trazo import Trazo

AIRE = 40            # entre la letra y el acento
Y = H + AIRE

caja = lambda x0, y0, x1, y1: Trazo().caja(x0, y0, x1, y1)


def agudo(p, fino=1.0):
    """Más ancho por arriba que por abajo."""
    v = p.v
    a, b, s, h = v(26, 36) * fino, v(44, 62) * fino, v(62, 70), v(118, 124)
    x = -0.42 * s
    return Trazo().poligono(x - a, Y, x - b + s, Y + h, x + b + s, Y + h, x + a, Y)


def grave(p):
    return agudo(p).afin(a=-1)


def circunflejo(p, ancho=1.0):
    v = p.v
    w, h, m, g = v(108, 126) * ancho, v(110, 118), v(36, 50), v(54, 76)
    return Trazo().poligono(-w, Y, -m, Y + h, m, Y + h, w, Y, w - g, Y, 0, Y + h * 0.58, -w + g, Y)


def anticircunflejo(p, ancho=1.0):
    return circunflejo(p, ancho).afin(d=-1, f=2 * Y + p.v(110, 118))


def dieresis(p, ancho=1.0):
    v = p.v
    a, h = v(30, 28) * ancho, v(76, 92)
    b = a + v(66, 92)
    return caja(-b, Y + 4, -a, Y + 4 + h).mas(caja(a, Y + 4, b, Y + 4 + h))


def punto(p):
    a, h = p.v(37, 50), p.v(76, 92)
    return caja(-a, Y + 4, a, Y + 4 + h)


def anillo(p):
    v = p.v
    r, h, e, f, y = v(76, 86), v(148, 156), v(37, 49), v(34, 42), Y - 8
    return Trazo().ovalo(-r, y, r, y + h, 0.58, 0.58).ovalo(-r + e, y + f, r - e, y + h - f, 0.58, 0.58, hueco=True)


def macron(p, ancho=1.0):
    w, h = p.v(100, 114) * ancho, p.v(52, 64)
    return caja(-w, Y + 12, w, Y + 12 + h)


def breve(p, ancho=1.0):
    v = p.v
    w, h, e, g = v(104, 122) * ancho, v(104, 116), v(50, 64), v(48, 68)
    t = Trazo().m(-w, Y + h).q(0, Y, "v", 0.6, 0.55).q(w, Y + h, "h", 0.55, 0.6).l(w - g, Y + h)
    return t.q(0, Y + e, "v", 0.6, 0.55).q(-w + g, Y + h, "h", 0.55, 0.6).z()


def doble_agudo(p):
    v = p.v
    d = v(50, 68)
    a = agudo(p, 0.78)
    return Trazo().mas(a.mueve(-d), a.mueve(d))


def onda(w, e, a, y=0):
    """Una onda centrada: w, medio ancho; e, medio grueso; a, lo que sube y baja. Las puntas van
    cortadas a plomo y hay un punto en lo más alto y otro en lo más bajo de cada borde."""
    x, d, s = 0.47 * w, 0.055 * w, 0.52
    t = Trazo().m(-w, y - e - 0.45 * a)
    t.c(-0.86 * w, y - e + 0.5 * a, -(x + 0.24 * w) - d, y + a - e, -x - d, y + a - e)
    t.c(-x - d + s * w, y + a - e, x - d - s * w, y - a - e, x - d, y - a - e)
    t.c(x - d + 0.28 * w, y - a - e, 0.86 * w, y - e - 0.5 * a, w, y - e + 0.45 * a)
    t.l(w, y + e + 0.45 * a)
    t.c(0.86 * w, y + e - 0.5 * a, (x + 0.24 * w) + d, y - a + e, x + d, y - a + e)
    t.c(x + d - s * w, y - a + e, -x + d + s * w, y + a + e, -x + d, y + a + e)
    return t.c(-x + d - 0.28 * w, y + a + e, -0.86 * w, y + e + 0.5 * a, -w, y + e - 0.45 * a).z()


def tilde(p, ancho=1.0):
    v = p.v
    e, a = v(27, 36), v(22, 21)
    return onda(v(124, 140) * ancho, e, a, Y + e + a)


def barrita(p):
    """La de la Ñ de la placa de la calle de la Leña: una barra inclinada."""
    v = p.v
    w, k, h = v(160, 176), v(28, 34), v(64, 84)
    x = -(w + k) / 2
    return Trazo().poligono(x, Y, x + k, Y + h, x + k + w, Y + h, x + w, Y)


# ---- por debajo
def cedilla(p):
    v = p.v
    a, b, s, y = v(30, 42), v(24, 33), v(44, 50), -SOBRA + 6
    return Trazo().poligono(-a + s * 0.2, y, a + s * 0.2, y, b - s * 0.9, y - 150, -b - s * 0.9, y - 150)


def coma(p):
    """La de la Ș y la Ț del rumano y la Ģ, la Ķ, la Ļ y la Ņ del letón: la cedilla, suelta."""
    v = p.v
    a, b, s, y, h = v(32, 45), v(23, 32), v(40, 46), -46, v(124, 132)
    return Trazo().poligono(-a + s * 0.4, y, a + s * 0.4, y, b - s * 0.6, y - h, -b - s * 0.6, y - h)


def ogonek(p):
    """La cola de la Ą, la Ę, la Į y la Ų. El origen es el sitio donde se pega a la letra."""
    v = p.v
    e, x, y, r, f = v(50, 68), -v(62, 78), v(-150, -160), v(52, 60), v(46, 58)
    t = Trazo().m(-v(22, 30), 6).c(-v(44, 58), -20, x, -48, x, -86).c(x, -122, x + 34, y, x + 78, y)
    t.l(r, y, r, y + f, x + e + 40, y + f).c(x + e + 14, y + f, x + e, y + f + 10, x + e, y + f + 26)
    return t.c(x + e, -52, v(8, 10), -24, v(36, 48), 6).z()


def punto_bajo(p):
    a, h = p.v(37, 50), p.v(76, 88)
    return caja(-a, -48 - h, a, -48)


def macron_bajo(p):
    w, h = p.v(100, 114), p.v(52, 64)
    return caja(-w, -56 - h, w, -56)


def palo_bajo(p):
    w = p.v(26, 36)
    return caja(-w, -56 - p.v(120, 126), w, -56)


def apostrofo(p):
    """El caron de la Ľ, que en imprenta es una coma a la derecha del asta."""
    v = p.v
    a, b, h, s = v(33, 46), v(20, 28), v(170, 184), v(18, 22)
    return Trazo().poligono(-b - s, H - h, -a, H, a, H, b - s, H - h)


# nombre: (función, ancla)
ACENTOS = {
    "gravecomb": (grave, "top"), "acutecomb": (agudo, "top"), "uni0302": (circunflejo, "top"), "tildecomb": (tilde, "top"),
    "uni0304": (macron, "top"), "uni0306": (breve, "top"), "uni0307": (punto, "top"), "uni0308": (dieresis, "top"),
    "uni030A": (anillo, "top"), "uni030B": (doble_agudo, "top"), "uni030C": (anticircunflejo, "top"),
    "uni030C.alt": (apostrofo, "caron"), "dotbelowcomb": (punto_bajo, "bottom"), "uni0331": (macron_bajo, "bottom"), "uni0329": (palo_bajo, "bottom"),
    "uni0326": (coma, "bottom"),
    "uni0327": (cedilla, "cedilla"), "uni0328": (ogonek, "ogonek"), "tildecomb.ss03": (barrita, "top"),
}

# Los de la I son más estrechos, para que no choquen con el acento de la letra de al lado
DE_LA_I = {"uni0302": (circunflejo, 0.82), "tildecomb": (tilde, 0.80), "uni0304": (macron, 0.84), "uni0306": (breve, 0.86),
           "uni0308": (dieresis, 0.68), "uni030C": (anticircunflejo, 0.82)}
ACENTOS |= {n + ".i": (lambda p, f=f, k=k: f(p, k), "top") for n, (f, k) in DE_LA_I.items()}
