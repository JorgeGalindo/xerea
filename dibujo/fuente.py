"""Del dibujo a los archivos de partida: dos UFO, uno por grueso. construye.py los une en el designspace.

Los UFO se pueden abrir y corregir en cualquier programa de tipografía (Glyphs, RoboFont, FontForge…).
Esta parte pone lo que no es dibujo: los laterales, las anclas de los acentos, las letras compuestas,
los grupos de kerning, los nombres y los puntos bien puestos.
"""
import math
import unicodedata

import ufoLib2
from fontTools.agl import UV2AGL
from fontTools.misc.bezierTools import splitCubicAtT
from ufoLib2.objects import Anchor, Component, Contour, Point

from . import espaciado as esp
from .acentos import ACENTOS
from .cifras import CIFRAS
from .latinas import LATINAS, raya_oblicua
from .letras import ALFABETO, S_redonda, W_cruzada
from .medidas import ALTO as H, ASTA, CENTRO, GRUESA, MEDIA, NORMAL, SOBRA
from .signos import SIGNOS, _pequena, dolar_redondo
from .trazo import Trazo

VERSION = "2.010"
DERECHOS = "Copyright 2026 The Xerea Project Authors (https://github.com/JorgeGalindo/xerea)"   # quiénes son, en AUTHORS.txt
FAMILIA = "Xerea"
# Los gruesos que se eligieron son tres. El 600 es una parada más de la variable, porque Google Fonts las pide todas.
ESTILOS = [("Regular", 400, ASTA[0]), ("Medium", 500, MEDIA), ("SemiBold", 600, (MEDIA + ASTA[1]) / 2), ("Bold", 700, ASTA[1])]
ASCENDENTE, DESCENDENTE = 950, -250          # 1200 en total, con las mayúsculas en el centro

MARCAS = {0x300: "gravecomb", 0x301: "acutecomb", 0x303: "tildecomb", 0x323: "dotbelowcomb"}
nombre_de_marca = lambda u: MARCAS.get(u, f"uni{u:04X}")


def nombre(c):
    """El nombre de un glifo, según la lista de Adobe."""
    return UV2AGL.get(ord(c), f"uni{ord(c):04X}")


ACENTUADAS = ("ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝŸĀĂĄĆĈĊČĎĒĔĖĘĚĜĞĠĢĤĨĪĬĮİĴĶĹĻĽŃŅŇŌŎŐŔŖŘŚŜŞŠŢŤŨŪŬŮŰŲŴŶŹŻŽȘȚẀẂẄỲ"
              "ẼỸṼḤḶǍǏǑǓǦǨǪǮȦȮȲḂḊḞṀṄṖṠṪẌǸḾǼǾẠẸỊỌỤỴḄḌḲṂṆṚṢṬṾẒḆḎḴḺṈṞṮȞ")
CON_COMA = "ĢĶĻŅŖ"                           # en Unicode llevan cedilla, pero en letón se escribe una coma
SUELTOS = {"`": 0x300, "´": 0x301, "ˆ": 0x302, "˜": 0x303, "¯": 0x304, "˘": 0x306, "˙": 0x307, "¨": 0x308, "˚": 0x30A,
           "˝": 0x30B, "ˇ": 0x30C, "¸": 0x327, "˛": 0x328}
VOLADAS, BAJAS = "⁰¹²³⁴⁵⁶⁷⁸⁹", "₀₁₂₃₄₅₆₇₈₉"
FRACCIONES = {"½": (1, 2), "⅓": (1, 3), "⅔": (2, 3), "¼": (1, 4), "¾": (3, 4), "⅕": (1, 5), "⅖": (2, 5), "⅗": (3, 5), "⅘": (4, 5),
              "⅙": (1, 6), "⅚": (5, 6), "⅛": (1, 8), "⅜": (3, 8), "⅝": (5, 8), "⅞": (7, 8)}
MISMO_GLIFO = {"Đ": "Ð", "ʼ": "’", "Ꞌ": "'", "ꞌ": "'", "ʹ": "′", "ʻ": "‘", "‐": "-", "‑": "-", "∕": "⁄", "∙": "·"}
DIGITOS = list(CIFRAS)


# ---- anclas: el eje de cada letra
def eje(c, p, W):
    """Dónde va el acento de arriba. En casi todas, en el centro."""
    v = p.v
    return {"L": p.V / 2, "J": W - p.V / 2 - v(8, 10), "R": W / 2 - v(4, 5), "P": W / 2 - v(4, 5), "Æ": W * 0.53, "Ø": W / 2 - v(26, 22),
            "Þ": p.V / 2, "Ł": v(44, 40) + p.V / 2, "Ð": W / 2 + v(20, 18), "Ǥ": W / 2 - v(20, 18),
            "Ɓ": W / 2 + v(57, 67), "Ɗ": W / 2 + v(57, 67), "Ɲ": W / 2 + v(50, 46), "Ƙ": W / 2 - v(46, 52), "Ƴ": W / 2 - v(46, 52)}.get(c, W / 2)


def cola(c, p, W):
    """Dónde se pega el ogonek."""
    if c in "AHIKMNRX":                                  # las que acaban en asta, en el pie de la derecha
        return W - p.V * 0.5
    return W - p.v(64, 74) if c in "ELZÆŒ" else W / 2 + 6


# ---- puntos
def extremos(a, b):
    """Parte las curvas que tienen en medio el punto más alto, más bajo o más saliente, para que ahí
    haya un punto. a y b son el mismo contorno en los dos gruesos y se parten a la vez."""
    def raices(s):
        r = []
        for eje_ in (0, 1):
            p0, p1, p2, p3 = (q[eje_] for q in s)
            A, B, C = p3 - 3 * p2 + 3 * p1 - p0, 2 * (p2 - 2 * p1 + p0), p1 - p0
            if abs(A) < 1e-9:
                t = [-C / B] if abs(B) > 1e-9 else []
            else:
                d = B * B - 4 * A * C
                t = [(-B - math.sqrt(d)) / (2 * A), (-B + math.sqrt(d)) / (2 * A)] if d > 0 else []
            for u in t:
                if 0.03 < u < 0.97:
                    r.append((u, eje_))
        return sorted(r)

    salida = ([a[0]], [b[0]])
    pa, pb = a[0][1], b[0][1]
    for oa, ob in zip(a[1:], b[1:]):
        ra, rb = ([], []) if oa[0] != "c" else (raices((pa, *oa[1:])), raices((pb, *ob[1:])))
        if ra and [e for _, e in ra] == [e for _, e in rb]:
            for ini, o, r, s in ((pa, oa, ra, salida[0]), (pb, ob, rb, salida[1])):
                s += [("c", *t[1:]) for t in splitCubicAtT(ini, *o[1:], *[u for u, _ in r])]
        else:
            salida[0].append(oa)
            salida[1].append(ob)
        pa, pb = oa[-1], ob[-1]
    return salida


def _entero(p):
    return math.floor(p[0] + 0.5), math.floor(p[1] + 0.5)


def redondear(contorno):
    """A coordenadas enteras sin torcer las uniones suaves: el tirador de una curva que sale de una
    recta inclinada se lleva al punto entero que mejor sigue la dirección de la recta."""
    n = len(contorno)
    nodos = [_entero(o[-1]) for o in contorno]
    cierre = nodos[-1] != nodos[0]
    r = [("m", nodos[0])]

    def tirador(nodo, exacto, tira, otro, otro_exacto):
        """nodo, ya entero; exacto, antes de redondear; tira, el tirador; otro, el nodo del que viene la recta."""
        x, y = _entero(tira)
        if abs(tira[0] - exacto[0]) < 0.02:
            return nodo[0], y
        if abs(tira[1] - exacto[1]) < 0.02:
            return x, nodo[1]
        if otro is None:
            return x, y
        u = (nodo[0] - otro[0], nodo[1] - otro[1])
        v = (exacto[0] - otro_exacto[0], exacto[1] - otro_exacto[1])
        w = (tira[0] - exacto[0], tira[1] - exacto[1])
        if abs(_angulo(v, w)) > 2:                      # no era una unión suave
            return x, y
        cerca = [(x + i, y + j) for i in range(-3, 4) for j in range(-3, 4)]
        return min(cerca, key=lambda q: abs(_angulo(u, (q[0] - nodo[0], q[1] - nodo[1]))) * 6 + math.dist(q, tira))

    for i in range(1, n):
        o = contorno[i]
        if o[0] == "l":
            r.append(("l", nodos[i]))
            continue
        # la recta anterior y la siguiente, si las hay
        j, k = i - 1, (i + 1) if i + 1 < n else None
        previa = (nodos[j - 1], contorno[j - 1][-1]) if j > 0 and contorno[j][0] == "l" else (
            (nodos[-1], contorno[-1][-1]) if j == 0 and cierre else ((nodos[-2], contorno[-2][-1]) if j == 0 and contorno[-1][0] == "l" else (None, None)))
        if k is not None:
            sigue = (nodos[k], contorno[k][-1]) if contorno[k][0] == "l" else (None, None)
        else:
            sigue = (nodos[0], contorno[0][-1]) if cierre else ((nodos[1], contorno[1][-1]) if contorno[1][0] == "l" else (None, None))
        t1 = tirador(nodos[j], contorno[j][-1], o[1], *previa)
        t2 = tirador(nodos[i], o[-1], o[2], *sigue)
        r.append(("c", t1, t2, nodos[i]))
    return r


def _angulo(u, w):
    """Los grados que se tuerce el camino al pasar de la dirección u a la w."""
    return math.degrees(math.atan2(u[0] * w[1] - u[1] * w[0], u[0] * w[0] + u[1] * w[1]))


def a_ufo(contorno):
    """Un contorno en el formato de UFO, con las uniones suaves marcadas."""
    if contorno[-1][-1] == contorno[0][1]:
        contorno = [(contorno[-1][0], *contorno[-1][1:-1], contorno[0][1])] + contorno[1:-1]
    else:
        contorno = [("l", contorno[0][1])] + contorno[1:]
    puntos = []
    for o in contorno:
        puntos += [[*q, None] for q in o[1:-1]] + [[*o[-1], "curve" if o[0] == "c" else "line"]]
    n, c = len(puntos), Contour()
    for i, (x, y, tipo) in enumerate(puntos):
        suave = False
        if tipo:
            a, b = puntos[i - 1], puntos[(i + 1) % n]
            if a[2] is None or b[2] is None:
                suave = abs(_angulo((x - a[0], y - a[1]), (b[0] - x, b[1] - y))) < 1.2
        c.points.append(Point(x, y, tipo, smooth=suave))
    return c


# ---- los dos gruesos a la vez
class Pareja:
    """La Regular y la Bold. Todo se pone en las dos, para que siempre casen."""

    def __init__(self):
        self.medidas = (NORMAL, GRUESA)
        self.ufos = (ufoLib2.Font(), ufoLib2.Font())
        self.base = {}                                   # de qué letra sale cada glifo, para el kerning
        self.orden = []

    def glifo(self, n, unicodes=()):
        self.orden.append(n)
        gs = tuple(u.newGlyph(n) for u in self.ufos)
        for g in gs:
            g.unicodes = list(unicodes)
        return gs

    def dibuja(self, n, f, lados=None, unicodes=(), avance=None, mueve=None):
        """Un glifo con contornos. lados: su entrada en la tabla de laterales, o una pareja de centésimas."""
        t = [f(p) for p in self.medidas]
        gs = self.glifo(n, unicodes)
        pares = [q[0].orientado().contornos for q in t]
        for a, b in zip(*pares, strict=True):
            assert [o[0] for o in a] == [o[0] for o in b], f"{n}: los dos gruesos no casan"
        pares = [extremos(a, b) for a, b in zip(*pares)]
        for i, (g, p) in enumerate(zip(gs, self.medidas)):
            W = t[i][1]
            if lados is None:
                a = mueve(p) if mueve else 0
                g.width = round(avance(p))
            else:
                if isinstance(lados, str):
                    a, b = esp.lateral(lados, p.peso)
                else:
                    a, b = (x * (esp.LATERAL[0] + (esp.LATERAL[1] - esp.LATERAL[0]) * p.peso) / 100 for x in lados)
                a, b = round(a), round(b)
                g.width = a + round(W) + b
            g.lib["xerea.ancho"] = [a, W]
            for par in pares:
                c = [(o[0], *((x + a, y) for x, y in o[1:])) for o in par[i]]
                g.contours.append(a_ufo(redondear(c)))
        return gs

    def compone(self, n, piezas, unicodes=(), avance=None):
        """Un glifo hecho con otros. piezas(i, ufo) devuelve [(glifo, x, y)…]."""
        gs = self.glifo(n, unicodes)
        for i, (g, u) in enumerate(zip(gs, self.ufos)):
            q = piezas(i, u)
            g.components = [Component(b, (1, 0, 0, 1, round(x), round(y))) for b, x, y in q]
            g.width = round(avance(i, u)) if avance else u[q[0][0]].width
        return gs

    def ancla(self, n, ancla):
        return [next(a for a in u[n].anchors if a.name == ancla) for u in self.ufos]


def medir(ufo, n):
    """La caja de un glifo."""
    b = ufo[n].getBounds(ufo)
    return b.xMin, b.yMin, b.xMax, b.yMax


def construir():
    P = Pareja()
    ufos = P.ufos

    # .notdef y espacios
    def sin_letra(p):
        W, e = p.X, p.V * 0.5
        return Trazo().caja(0, 0, W, H).caja(e, e, W - e, H - e, hueco=True), W
    P.dibuja(".notdef", sin_letra, (100, 100))
    espacio = lambda p: p.v(168, 180)
    vacio = lambda p: (Trazo(), 0)
    P.dibuja("space", vacio, unicodes=[0x20, 0xA0], avance=espacio)

    # letras. Las minúsculas llevan a la misma mayúscula
    def cajas(c):
        u = [ord(c)]
        if len(c.lower()) == 1 and c.lower() != c:
            u.append(ord(c.lower()))
        return u
    for c, f in {**ALFABETO, **LATINAS}.items():
        if c in MISMO_GLIFO:
            continue
        u = cajas(c) + [x for k, d in MISMO_GLIFO.items() if d == c for x in cajas(k)]
        if c == "I":
            u = [0x49, 0x131]                            # la i va aparte, por el turco
        u += {"J": [0x237], "S": [0x17F]}.get(c, [])     # la j sin punto y la s larga
        P.dibuja(nombre(c), f, c, u)
        P.base[nombre(c)] = c
    for n, f, lados in (("S.ss01", S_redonda, "S.ss01"), ("W.ss02", W_cruzada, "W.ss02")):
        P.dibuja(n, f, lados)
        P.base[n] = n

    # anclas
    for c in {**ALFABETO, **LATINAS}:
        if c in MISMO_GLIFO:
            continue
        for u, p in zip(ufos, P.medidas):
            g = u[nombre(c)]
            a, W = g.lib["xerea.ancho"]
            g.anchors.append(Anchor(round(a + eje(c, p, W)), H + (44 if c == "Ø" else 0), "top"))
            g.anchors.append(Anchor(round(a + W / 2), 0, "bottom"))
            g.anchors.append(Anchor(round(a + W / 2), 0, "cedilla"))
            g.anchors.append(Anchor(round(a + cola(c, p, W)), -SOBRA if c in "UOQØ" else 0, "ogonek"))
            if c == "L":
                g.anchors.append(Anchor(round(a + p.V + p.v(78, 84)), H, "caron"))
    P.compone("i", lambda i, u: [("I", 0, 0)], [0x69])
    P.dibuja("dollar.ss01", dolar_redondo, "S.ss01")
    for u in ufos:
        for x in u["I"].anchors:
            u["i"].anchors.append(Anchor(x.x, x.y, x.name))
    for n in ("S.ss01", "W.ss02"):
        for u in ufos:
            g = u[n]
            a, W = g.lib["xerea.ancho"]
            for y, ancla in ((H, "top"), (0, "bottom"), (0, "cedilla"), (0, "ogonek")):
                g.anchors.append(Anchor(round(a + W / 2), y, ancla))

    # acentos sueltos, sin ancho
    for n, (f, ancla) in ACENTOS.items():
        u = [int(n[3:7], 16)] if n[:3] == "uni" and "." not in n else [k for k, x in MARCAS.items() if x == n]
        P.dibuja(n, lambda p, f=f: (f(p), 0), unicodes=u, avance=lambda p: 0)
        for ufo in ufos:
            _, y0, _, y1 = medir(ufo, n)
            g = ufo[n]
            g.anchors.append(Anchor(0, H if ancla in ("top", "caron") else 0, "_" + ancla))
            if ancla in ("top", "bottom"):               # y encima, sitio para otro acento
                g.anchors.append(Anchor(0, round(y1 if ancla == "top" else y0), ancla))

    # letras con acento
    def acentuada(n, base, marca, unicodes=()):
        ancla = ACENTOS[marca][1]
        def piezas(i, u):
            a = next(x for x in u[base].anchors if x.name == ancla)
            b = next(x for x in u[marca].anchors if x.name == "_" + ancla)
            return [(base, 0, 0), (marca, a.x - b.x, a.y - b.y)]
        gs = P.compone(n, piezas, unicodes)
        for g, u in zip(gs, ufos):
            for x in u[base].anchors:
                y = x.y
                if x.name == ancla and ancla in ("top", "bottom"):
                    y = next(z.y for z in u[marca].anchors if z.name == ancla)
                g.anchors.append(Anchor(x.x, y, x.name))
        P.base[n] = P.base[base]

    for c in ACENTUADAS:
        base, *m = unicodedata.normalize("NFD", c)
        marca = {"Ñ": "tildecomb.ss03", "Ľ": "uni030C.alt"}.get(c) or ("uni0326" if c in CON_COMA else nombre_de_marca(ord(m[0])))
        if base == "I" and marca + ".i" in ACENTOS:
            marca += ".i"
        u = [ord(c)] + ([ord(c.lower())] if len(c.lower()) == 1 else [])
        acentuada(nombre(c), nombre(base), marca, u)
        for suf, letra in ((".ss01", "S"), (".ss02", "W")):
            if base == letra:
                acentuada(nombre(c) + suf, base + suf, marca)
    acentuada("Ntilde.ss03", "N", "tildecomb")
    for c, con_punto in (("Ệ", "Ẹ"), ("Ộ", "Ọ")):
        acentuada(nombre(c), nombre(con_punto), "uni0302", [ord(c), ord(c.lower())])
    P.compone(nombre("Ĳ"), lambda i, u: [("I", 0, 0), ("J", u["I"].width, 0)], [0x132, 0x133], avance=lambda i, u: u["I"].width + u["J"].width)
    P.compone("i.loclTRK", lambda i, u: [("Idotaccent", 0, 0)])

    # signos
    for c, f in SIGNOS.items():
        P.dibuja(nombre(c), f, c, [ord(c)] + [ord(k) for k, d in MISMO_GLIFO.items() if d == c])
        P.base[nombre(c)] = c
    for u in ufos:
        g = u["uni25CC"]
        for y, ancla in ((H, "top"), (0, "bottom"), (150, "cedilla"), (150, "ogonek")):
            g.anchors.append(Anchor(round(g.width / 2), y, ancla))

    # cifras: las de texto, las de tabla (todas del mismo ancho) y el cero con raya
    for k, (n, f) in enumerate(CIFRAS.items()):
        P.dibuja(n, f, str(k), [0x30 + k])
        P.base[n] = str(k)
    def cero_rayado(p):
        t, W = CIFRAS["zero"](p)
        x0, x1, y, e = p.V - 4, W - p.V + 4, p.v(92, 74), p.v(74, 84) / 2
        return t.mas(Trazo().poligono(x0, CENTRO - y - e, x0, CENTRO - y + e, x1, CENTRO + y + e, x1, CENTRO + y - e)), W
    P.dibuja("zero.zero", cero_rayado, "0")
    P.base["zero.zero"] = "0"
    tabla = lambda i: (352, 372)[i]
    for n in DIGITOS + ["zero.zero"]:
        def piezas(i, u, n=n):
            x0, _, x1, _ = medir(u, n)
            return [(n, (tabla(i) - x0 - x1) / 2, 0)]
        P.compone("zero.tf.zero" if n == "zero.zero" else n + ".tf", piezas, avance=lambda i, u: tabla(i))

    # cifras pequeñas: se dibujan una vez, más gruesas y más anchas, y se colocan a cuatro alturas
    escala = 0.52
    for k, (n, f) in enumerate(CIFRAS.items()):
        chica = lambda p, f=f: _pequena(f, p, escala, p.v(1.16, 1.24), p.v(1.46, 1.32), p.v(1.36, 1.28))
        P.dibuja(n + ".dnom", chica, tuple(x * 0.62 for x in esp.LATERALES[str(k)]))
    alto = H * (1 - escala)
    for k, n in enumerate(DIGITOS):
        de = lambda y, n=n: lambda i, u: [(n + ".dnom", 0, y)]
        P.compone(n + ".numr", de(alto))
        P.compone(nombre(VOLADAS[k]), de(alto + 20), [ord(VOLADAS[k])])
        P.compone(nombre(BAJAS[k]), de(-120), [ord(BAJAS[k])])
    hueco = lambda p: p.v(80, 94)                        # el avance de la barra de quebrado
    P.dibuja("fraction", lambda p: (raya_oblicua(0, 0, 210, H, p.v(54, 72)), 210), unicodes=[0x2044, 0x2215],
             avance=hueco, mueve=lambda p: (hueco(p) - 210) / 2)
    for c, (a, b) in FRACCIONES.items():
        a, b = DIGITOS[a] + ".numr", DIGITOS[b] + ".dnom"
        def piezas(i, u, a=a, b=b):
            x = u[a].width
            return [(a, 0, 0), ("fraction", x, 0), (b, x + u["fraction"].width, 0)]
        P.compone(nombre(c), piezas, [ord(c)], avance=lambda i, u, a=a, b=b: u[a].width + u["fraction"].width + u[b].width)

    # la ele geminada: el punto va dentro de la primera L y apenas abre la palabra
    def punto_geminado(p):
        w, h = p.v(80, 104), p.v(78, 92)
        return Trazo().caja(0, CENTRO - h / 2, w, CENTRO + h / 2), w
    abre = lambda p: p.v(8, 20)
    def centro_del_hueco(p):
        izq, der = esp.lateral("L", p.peso)
        return ((round(p.w(246, 264)) - p.V + der) * -1 + abre(p) + izq) / 2 - p.v(80, 104) / 2
    P.dibuja("periodcentered.loclCAT", punto_geminado, avance=abre, mueve=centro_del_hueco)
    P.compone("Ldot", lambda i, u: [("L", 0, 0), ("periodcentered.loclCAT", u["L"].width, 0)], [0x13F, 0x140],
              avance=lambda i, u: u["L"].width + u["periodcentered.loclCAT"].width)

    # los acentos como signos, pegados a la altura de las mayúsculas
    for c, u_ in SUELTOS.items():
        m = nombre_de_marca(u_)
        def piezas(i, u, m=m):
            x0, _, x1, y1 = medir(u, m)
            return [(m, 24 - x0, 0 if m in ("uni0327", "uni0328") else H - y1)]
        P.compone(nombre(c), piezas, [ord(c)], avance=lambda i, u, m=m: medir(u, m)[2] - medir(u, m)[0] + 48)

    # más espacios
    for u_, ancho in ((0x2002, 500), (0x2003, 1000), (0x2009, 90), (0x200A, 40), (0x202F, 90)):
        P.dibuja(f"uni{u_:04X}", vacio, unicodes=[u_], avance=lambda p, a=ancho: a)
    P.dibuja("uni2028", vacio, unicodes=[0x2028, 0x2029], avance=lambda p: 0)   # los saltos de línea y de párrafo
    P.dibuja("uni2007", vacio, unicodes=[0x2007], avance=lambda p: tabla(round(p.peso)))
    P.dibuja("uni2008", vacio, unicodes=[0x2008], avance=lambda p: ufos[round(p.peso)]["period"].width)

    kerning(P)
    for i, u in enumerate(ufos):
        informacion(u, i, P)
    return P


def kerning(P):
    """Los grupos y las parejas de la tabla, en unidades de cada grueso."""
    sin = {"Lcaron", "Ldot"}                             # tienen ocupado el hueco de la L
    for i, u in enumerate(P.ufos):
        grupos = {}
        for lado, tabla in (("public.kern1", esp.PRIMERA), ("public.kern2", esp.SEGUNDA)):
            for k, v in tabla.items():
                piden = set(v.split())
                propios = {nombre(c) for c in piden if c in ACENTUADAS}
                miembros = [n for n in P.orden if (P.base.get(n) in piden or n in propios) and not (n in sin and lado.endswith("1"))]
                grupos[f"{lado}.{nombre_de_grupo(k)}"] = miembros
        u.groups.update(grupos)
        for a, pares in esp.AJUSTES.items():
            for b, x in pares.items():
                u.kerning[f"public.kern1.{nombre_de_grupo(a)}", f"public.kern2.{nombre_de_grupo(b)}"] = round(esp.ajuste(x, i))


def nombre_de_grupo(k):
    return DIGITOS[int(k)] if k.isdigit() else k if k.isascii() and k.isalpha() else nombre(k)


def informacion(u, i, P):
    p, f = P.medidas[i], u.info
    f.familyName, f.styleName = FAMILIA, ESTILOS[-i][0]
    f.styleMapFamilyName, f.styleMapStyleName = FAMILIA, ("regular", "bold")[i]
    f.versionMajor, f.versionMinor = (int(x) for x in VERSION.split("."))
    f.unitsPerEm, f.capHeight, f.xHeight = 1000, H, H
    f.ascender, f.descender = ASCENDENTE, DESCENDENTE
    f.openTypeHheaAscender = f.openTypeOS2TypoAscender = f.openTypeOS2WinAscent = ASCENDENTE
    f.openTypeHheaDescender = f.openTypeOS2TypoDescender = DESCENDENTE
    f.openTypeOS2WinDescent = -DESCENDENTE
    f.openTypeHheaLineGap = f.openTypeOS2TypoLineGap = 0
    f.openTypeOS2Selection = [7, 8]                      # las alturas son las tipográficas, y la familia solo cambia de grueso
    f.openTypeOS2Type = []                               # se puede incrustar sin límites
    f.openTypeOS2WeightClass, f.openTypeOS2WidthClass = (400, 700)[i], 3
    f.openTypeOS2VendorID = "NONE"
    f.openTypeOS2Panose = [2, 11, (5, 8)[i], 6, 2, 2, 2, 2, 2, 4]
    f.openTypeOS2StrikeoutPosition, f.openTypeOS2StrikeoutSize = CENTRO, round(p.B)
    f.postscriptUnderlinePosition, f.postscriptUnderlineThickness = -130, 72   # el mismo en toda la familia
    f.postscriptBlueValues, f.postscriptOtherBlues = [-SOBRA, 0, H, H + SOBRA], []
    f.postscriptBlueFuzz, f.postscriptBlueScale = 0, 0.037
    f.postscriptStemSnapV, f.postscriptStemSnapH = [round(p.V)], sorted({round(p.B), round(p.T)})
    f.copyright = DERECHOS
    f.openTypeNameDesigner = "Jorge Galindo, con Claude"
    f.openTypeNameDesignerURL = "https://jorgegalindo.eu/xerea"
    f.openTypeNameManufacturer = "Jorge Galindo"
    f.openTypeNameManufacturerURL = "https://jorgegalindo.eu"
    f.openTypeNameDescription = ("Una tipografía de mayúsculas sacada de las placas azules de cerámica de las calles de València. "
                                 "An all-caps typeface drawn from the blue ceramic street plates of València.")
    f.openTypeNameLicense = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
                             "This license is available with a FAQ at: https://openfontlicense.org")
    f.openTypeNameLicenseURL = "https://openfontlicense.org"
    f.openTypeNameSampleText = "CARRER DE LA XEREA"
    u.glyphOrder = P.orden
    u.lib["public.openTypeCategories"] = {n: "mark" if n in ACENTOS else "base" for n in P.orden}
    for g in u:
        g.lib.pop("xerea.ancho", None)
