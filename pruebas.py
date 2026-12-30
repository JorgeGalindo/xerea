"""Comprueba las fuentes de fonts/: python pruebas.py

Acaba con un error si algo no está bien. Mira las letras de cada lengua, las funciones OpenType,
que ninguna pareja se toque, que los cuatro gruesos casen con la variable y los datos de la licencia.
"""
import concurrent.futures
import itertools
import pathlib
import sys

import numpy as np
import uharfbuzz as hb
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FUENTES = pathlib.Path(__file__).resolve().parent / "fonts"
VARIABLE = FUENTES / "variable" / "Xerea[wght].ttf"
ESTILOS = {"Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700}

LENGUAS = {
    "castellano": "ABCDEFGHIJKLMNÑOPQRSTUVWXYZÁÉÍÓÚÜ¿?¡!«»—",
    "valenciano y catalán": "ÀÇÈÉÍÏÒÓÚÜ·",
    "gallego, euskera, asturiano y aragonés": "ÑÁÉÍÓÚÏÜḤḶ",
    "guaraní, quechua, aimara y mapudungun": "ÃẼG̃ĨÑÕŨỸʼÄÏÜṈḺṮ",
    "portugués, francés e italiano": "ÃÕÂÊÔÇÀÈÉËÎÏÙÛŒÆŸÌÒ",
    "alemán y nórdicas": "ÄÖÜẞÅÆØÐÞÝ",
    "polaco, checo, eslovaco y húngaro": "ĄĆĘŁŃŚŹŻČĎĚŇŘŠŤŮŽĽĹŔŐŰ",
    "bálticas, turco, rumano y maltés": "ĀĒĢĪĶĻŅŪĖĮŲĞİŞĂÂÎȘȚĊĠĦŻ",
    "croata, albanés, galés e irlandés": "ĐŠŽČĆËÇŴŶẀẂẄḂĊḊḞĠṀṖṠṪ",
    "sami, azerí y esperanto": "ŊŦƷǮǤǦǨƏĈĜĤĴŜŬ",
    "hausa, bambara, fula, yoruba e igbo": "ƁƊƘƳƝƐƆẸỌṢỊỤṄ",
}
CIFRAS = "0123456789"
SIGNOS = "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~¡¢£¥¦§¨©ª«¬®¯°±´¶·¸º»¿×÷–—‘’‚“”„†‡•…‰‹›€₹₿™−≈≠≤≥←↑→↓↗↘↙↖½¼¾"
CERCA = 7                                                # lo mínimo entre dos letras, en unidades de la fuente
fallos = []


def afirma(bien, que):
    if not bien:
        fallos.append(que)


class Fuente:
    def __init__(self, f):
        self.f, self.mapa, self.orden = f, f.getBestCmap(), f.getGlyphOrder()
        self.glifos = f.getGlyphSet()
        self.hb = None

    def abre(self, ruta):
        self.hb = hb.Font(hb.Face(pathlib.Path(ruta).read_bytes()))
        return self

    def compone(self, texto, rasgos=None, lengua=None):
        b = hb.Buffer()
        b.add_str(texto)
        b.guess_segment_properties()
        if lengua:
            b.language = lengua
        hb.shape(self.hb, b, rasgos or {})
        return [(self.orden[i.codepoint], p.x_advance, p.x_offset, p.y_offset) for i, p in zip(b.glyph_infos, b.glyph_positions)]

    def contorno(self, n, pasos=8):
        """Los tramos del dibujo, con las curvas hechas segmentos."""
        pen, S, p, ini = DecomposingRecordingPen(self.glifos), [], None, None
        self.glifos[n].draw(pen)
        for op, a in pen.value:
            if op == "moveTo":
                p = ini = a[0]
            elif op == "lineTo":
                S.append((p, a[0]))
                p = a[0]
            elif op == "qCurveTo":
                for i, c in enumerate(a[:-1]):
                    f = a[-1] if i == len(a) - 2 else ((c[0] + a[i + 1][0]) / 2, (c[1] + a[i + 1][1]) / 2)
                    q = [tuple((1 - t) ** 2 * p[k] + 2 * t * (1 - t) * c[k] + t * t * f[k] for k in (0, 1)) for t in np.linspace(0, 1, pasos + 1)]
                    S += zip(q, q[1:])
                    p = f
            elif op == "closePath" and p != ini:
                S.append((p, ini))
        return np.array(S, float)


def bordes(S, alturas):
    """Hasta dónde llega la tinta por cada lado, a cada altura."""
    izq, der = np.full(len(alturas), np.inf), np.full(len(alturas), -np.inf)
    (xa, ya), (xb, yb) = S[:, 0].T, S[:, 1].T
    for j, y in enumerate(alturas):
        k = (np.minimum(ya, yb) <= y) & (np.maximum(ya, yb) > y)
        if k.any():
            x = xa[k] + (y - ya[k]) / (yb[k] - ya[k]) * (xb[k] - xa[k])
            izq[j], der[j] = x.min(), x.max()
    return izq, der


def letras(F, nombre):
    for lengua, cs in LENGUAS.items():
        for c in (cs + cs.lower().replace("ß", "")):
            afirma(ord(c) in F.mapa, f"{nombre}: falta {c} ({lengua})")
    for c in CIFRAS + SIGNOS:
        afirma(ord(c) in F.mapa, f"{nombre}: falta {c}")


def funciones(F, nombre):
    g = lambda *a, **k: [x[0] for x in F.compone(*a, **k)]
    afirma(g("L·L")[1] == "periodcentered.loclCAT", f"{nombre}: la ele geminada no junta el punto")
    afirma(sum(x[1] for x in F.compone("L·L")) < sum(x[1] for x in F.compone("L-L")), f"{nombre}: la ele geminada ocupa demasiado")
    afirma(g("i", lengua="tr") != g("i"), f"{nombre}: la i turca no lleva punto")
    afirma(g("Ş", lengua="ro") == g("Ș"), f"{nombre}: la Ș rumana lleva cedilla")
    afirma(g("3/4", rasgos={"frac": True}) == ["three.numr", "fraction", "four.dnom"], f"{nombre}: no hace fracciones")
    afirma(g("1.234", rasgos={"frac": True}) == g("1.234"), f"{nombre}: frac cambia números que no son fracciones")
    afirma(len({x[1] for x in F.compone(CIFRAS, rasgos={"tnum": True})}) == 1, f"{nombre}: las cifras de tabla no miden lo mismo")
    for r, a in (("ss01", "S"), ("ss02", "W"), ("ss03", "Ñ"), ("zero", "0"), ("ordn", "2A")):
        afirma(g(a, rasgos={r: True}) != g(a), f"{nombre}: {r} no hace nada")
    q = F.compone("Q\u0301")                             # un acento suelto cae centrado sobre la letra
    afirma(len(q) == 2 and q[1][1] == 0 and q[1][2] != 0, f"{nombre}: los acentos sueltos no se enganchan")


def parejas(F, nombre):
    """Letras, cifras y acentos, todas con todas."""
    alturas = np.arange(-240, 960, 8.0)
    todas = "ABCDEFGHIJKLMNÑOPQRSTUVWXYZÁÈÍÌÎÏĨÓÖÚÜÇÅŁŠŤŽ" + CIFRAS + ".,-’()"
    B = {c: bordes(F.contorno(F.mapa[ord(c)]), alturas) for c in todas}
    for a, b in itertools.product(todas, repeat=2):
        hueco = (F.compone(a + b)[0][1] - B[a][1] + B[b][0]).min()
        afirma(hueco >= CERCA, f"{nombre}: {a}{b} quedan a {hueco:.0f}")


def datos(f, nombre):
    n = f["name"]
    afirma("Open Font License" in n.getDebugName(13) and n.getDebugName(14) == "https://openfontlicense.org", f"{nombre}: licencia")
    afirma(n.getDebugName(0) == (FUENTES.parent / "OFL.txt").read_text().splitlines()[0], f"{nombre}: los derechos no son los de OFL.txt")
    afirma(f["OS/2"].fsType == 0, f"{nombre}: no deja incrustarla")
    h, o = f["hhea"], f["OS/2"]
    afirma((h.ascent, h.descent, h.lineGap) == (o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap) == (950, -250, 0), f"{nombre}: alturas de línea")
    con_dibujo = [g for g in (f["glyf"][x] for x in f.getGlyphOrder()) if g.numberOfContours]
    afirma(max(g.yMax for g in con_dibujo) <= o.usWinAscent, f"{nombre}: algo se sale del renglón por arriba")
    afirma(min(g.yMin for g in con_dibujo) >= -o.usWinDescent, f"{nombre}: algo se sale del renglón por abajo")


def grueso(estilo):
    """Un grueso entero. Devuelve lo que falla y una línea con lo que trae."""
    fallos.clear()
    peso, ruta = ESTILOS[estilo], FUENTES / "ttf" / f"Xerea-{estilo}.ttf"
    f = TTFont(ruta)
    F = Fuente(f).abre(ruta)
    letras(F, estilo)
    funciones(F, estilo)
    parejas(F, estilo)
    datos(f, estilo)
    afirma(f["OS/2"].usWeightClass == peso, f"{estilo}: el grueso no es {peso}")
    v = instantiateVariableFont(TTFont(VARIABLE), {"wght": peso})
    for g in f.getGlyphOrder():
        a, b = f["hmtx"][g][0], v["hmtx"][g][0]
        afirma(abs(a - b) <= 1, f"{estilo}: {g} mide {a} suelta y {b} en la variable")
    t = TTFont(FUENTES / "otf" / f"Xerea-{estilo}.otf")
    afirma(t.getGlyphOrder() == f.getGlyphOrder(), f"{estilo}: el OTF no tiene los mismos dibujos")
    return list(fallos), f"{estilo}: {len(f.getGlyphOrder())} dibujos, {len(F.mapa)} caracteres"


def main():
    v = TTFont(VARIABLE)
    paradas = [i.coordinates["wght"] for i in v["fvar"].instances]
    afirma(paradas == list(ESTILOS.values()), f"variable: las paradas son {paradas}")
    datos(v, "variable")
    with concurrent.futures.ProcessPoolExecutor() as ex:     # los cuatro a la vez
        for mal, linea in ex.map(grueso, ESTILOS):
            fallos.extend(mal)
            print(linea)
    for x in fallos[:60]:
        print("  mal:", x)
    print("Todo bien." if not fallos else f"{len(fallos)} cosas mal.")
    sys.exit(bool(fallos))


if __name__ == "__main__":
    main()
