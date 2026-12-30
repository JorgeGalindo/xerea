"""Construye Xerea: python construye.py

1. Dibuja las letras y guarda los UFO y el designspace en sources/.
2. Compila con fontmake la fuente variable y los cuatro gruesos sueltos, y pone el hinting de los OTF.
3. Pone los nombres en los dos idiomas y las tablas que fontmake no escribe.
4. Guarda TTF, OTF y WOFF2 en fonts/.

Con --desde-ufo se salta el paso 1 y compila los UFO tal como estén, por si alguien los ha
corregido a mano en un programa de tipografía.
"""
import argparse
import concurrent.futures
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

import cffsubr
import pathops
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, InstanceDescriptor, SourceDescriptor
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram

AQUI = pathlib.Path(__file__).resolve().parent
FUENTES, SALIDA = AQUI / "sources", AQUI / "fonts"
DESIGNSPACE = FUENTES / "Xerea.designspace"
ES, EN = 0x0C0A, 0x0409
EN_ESPANOL = {"Light": "Fina", "Regular": "Normal", "Medium": "Media", "Bold": "Gruesa"}
PESOS = {"Light": 300, "Regular": 400, "Medium": 500, "Bold": 700}
IDIOMAS = "Latn"


def dibujar():
    from dibujo import fuente
    P = fuente.construir()
    rasgos = (AQUI / "dibujo" / "rasgos.fea").read_text()
    FUENTES.mkdir(exist_ok=True)
    doc = DesignSpaceDocument()
    eje = AxisDescriptor(tag="wght", name="Weight", minimum=300, default=300, maximum=700,
                         map=[(peso, asta) for _, peso, asta in fuente.ESTILOS])
    eje.labelNames = {"en": "Weight", "es": "Peso"}
    doc.addAxis(eje)
    for i, u in enumerate(P.ufos):
        estilo, _, asta = fuente.ESTILOS[-i]
        ruta = FUENTES / f"Xerea-{estilo}.ufo"
        u.features.text = rasgos
        u.save(ruta, overwrite=True)
        doc.addSource(SourceDescriptor(path=str(ruta), filename=ruta.name, name=f"Xerea {estilo}", familyName="Xerea", styleName=estilo,
                                       location={"Weight": asta}, copyInfo=i == 0, copyFeatures=i == 0, copyGroups=i == 0, copyLib=i == 0))
    for estilo, _, asta in fuente.ESTILOS:
        doc.addInstance(InstanceDescriptor(
            familyName="Xerea", styleName=estilo, name=f"Xerea {estilo}", postScriptFontName=f"Xerea-{estilo}",
            filename=f"instances/Xerea-{estilo}.ufo", location={"Weight": asta},       # el archivo solo lo hace gftools
            styleMapFamilyName="Xerea" if estilo in ("Regular", "Bold") else f"Xerea {estilo}", styleMapStyleName="bold" if estilo == "Bold" else "regular"))
    doc.write(DESIGNSPACE)


def compilar(tmp):
    """La variable, los TTF y los OTF, a la vez."""
    base = [sys.executable, "-m", "fontmake", "-m", str(DESIGNSPACE), "--no-production-names", "--flatten-components", "--conversion-error", "0.0005"]
    tareas = [
        base + ["-o", "variable", "--output-path", str(tmp / "Xerea[wght].ttf")],
        base + ["-o", "ttf", "-i", "--output-dir", str(tmp / "ttf")],
        base + ["-o", "otf", "-i", "--output-dir", str(tmp / "otf"), "--optimize-cff", "1"],
    ]
    def corre(t):
        r = subprocess.run(t, capture_output=True, text=True, cwd=tmp)
        if r.returncode:
            sys.exit(r.stdout[-3000:] + r.stderr[-6000:])
    with concurrent.futures.ThreadPoolExecutor() as ex:
        list(ex.map(corre, tareas))


def ajustar(ruta):
    """El hinting de los OTF, con el programa de Adobe: le dice al sistema dónde están las astas."""
    programa = shutil.which("otfautohint", path=str(pathlib.Path(sys.executable).parent)) or shutil.which("otfautohint")
    if programa:
        subprocess.run([programa, "-o", str(ruta.with_suffix(".h.otf")), str(ruta)], check=True, capture_output=True)
        ruta.with_suffix(".h.otf").replace(ruta)
    else:
        print("Falta afdko: los OTF salen sin hinting.")


# ---- lo que fontmake no escribe
def nombres(f, estilo):
    """Los nombres en español, al lado de los ingleses."""
    n, es = f["name"], EN_ESPANOL[estilo]
    pon = lambda texto, i: n.setName(texto, i, 3, 1, ES)
    if estilo in ("Light", "Medium"):                    # en los programas viejos cada una es una familia aparte
        pon(f"Xerea {es}", 1)
        pon("Normal", 2)
        pon("Xerea", 16)
        pon(es, 17)
    else:
        pon("Xerea", 1)
        pon(es, 2)
    pon(f"Xerea {es}", 4)
    n.setName(f"Xerea {estilo}", 4, 3, 1, EN)
    for r in list(n.names):                              # los de Mac OS 9 ya no hacen falta
        if r.platformID == 1:
            n.names.remove(r)


def ejes(f):
    """STAT y los nombres de los gruesos de la variable, en los dos idiomas."""
    valor = lambda estilo, **k: dict(value=PESOS[estilo], name={"en": estilo, "es": EN_ESPANOL[estilo]}, **k)
    buildStatTable(f, [dict(tag="wght", name={"en": "Weight", "es": "Peso"}, ordering=0, values=[
        valor("Light"), valor("Regular", flags=2, linkedValue=700), valor("Medium"), valor("Bold")])], elidedFallbackName=2, macNames=False)
    if "fvar" in f:
        n = f["name"]
        f["fvar"].axes[0].axisNameID = n.addMultilingualName({"en": "Weight", "es": "Peso"}, ttFont=f, mac=False)
        for x, estilo in zip(f["fvar"].instances, PESOS, strict=True):
            sale = estilo == "Light"                     # la que se ve donde no entienden las variables
            x.subfamilyNameID = 17 if sale else n.addMultilingualName(
                {"en": estilo, "es": EN_ESPANOL[estilo]}, ttFont=f, mac=False, minNameID=256)
            x.postscriptNameID = 6 if sale else n.addMultilingualName({"en": f"Xerea-{estilo}"}, ttFont=f, mac=False, minNameID=256)
        n.setName("Xerea", 25, 3, 1, EN)
        for r in n.names:                                # fontTools pone el código de español de antes, que Windows no usa
            r.langID = ES if r.langID == 0x040A else r.langID


def pantalla(f):
    """Sin instrucciones de ajuste a la rejilla: se pide suavizado en todos los tamaños y que no se
    pierdan los trazos finos."""
    g = f["gasp"] = newTable("gasp")
    g.version, g.gaspRange = 1, {0xFFFF: 0x000F}
    p = f["prep"] = newTable("prep")
    p.program = ttProgram.Program()
    p.program.fromAssembly(["PUSHW[]", "511", "SCANCTRL[]", "PUSHB[]", "4", "SCANTYPE[]"])
    f["maxp"].maxZones, f["maxp"].maxStackElements = 2, max(f["maxp"].maxStackElements, 1)
    f["head"].flags |= 1 << 3                            # el tamaño, en píxeles enteros


def se_pisa(glifos, n):
    """Si las piezas de un dibujo se pisan: juntas ocupan menos que por separado."""
    suelto = pathops.Path()
    glifos[n].draw(suelto.getPen(glyphSet=glifos))
    junto = pathops.Path(suelto)
    junto.simplify()
    return abs(suelto.area - junto.area) > 1


def solapes(f):
    """Las piezas que se pisan siguen sueltas en la variable y en las letras con cedilla u ogonek. Esta
    marca hace que se pinten como una."""
    glifos = f["glyf"]
    pesos = [f.getGlyphSet(location={"wght": w}) for w in (300, 700)] if "fvar" in f else [f.getGlyphSet()]
    for n in f.getGlyphOrder():
        g = glifos[n]
        if not any(se_pisa(p, n) for p in pesos):
            continue
        if g.isComposite():
            g.components[0].flags |= 0x0400
        else:
            g.flags[0] |= 0x40


def acabar(origen, destino, estilo, variable=False):
    f = TTFont(origen)
    nombres(f, estilo)
    f["OS/2"].panose.bWeight = {"Light": 3, "Regular": 5, "Medium": 6, "Bold": 8}[estilo]
    if variable:
        ejes(f)
    if "glyf" in f:
        solapes(f)
        pantalla(f)
    else:
        cffsubr.subroutinize(f)                          # los trozos que se repiten se guardan una vez
    f["head"].fontRevision = round(f["head"].fontRevision, 3)
    m = f["meta"] = newTable("meta")
    m.data = {"dlng": IDIOMAS, "slng": IDIOMAS}
    destino.parent.mkdir(parents=True, exist_ok=True)
    f.save(destino)
    if destino.suffix == ".ttf":
        f = TTFont(destino)
        f.flavor = "woff2"
        w = SALIDA / "webfonts" / (destino.stem + ".woff2")
        w.parent.mkdir(parents=True, exist_ok=True)
        f.save(w)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--desde-ufo", action="store_true", help="compila los UFO de sources/ sin volver a dibujar")
    a.add_argument("--solo-ufo", action="store_true", help="dibuja y guarda los UFO, sin compilar")
    o = a.parse_args()
    os.environ.setdefault("SOURCE_DATE_EPOCH", "1798502400")  # la misma fecha siempre: el mismo dibujo da el mismo archivo
    if not o.desde_ufo:
        dibujar()
    if o.solo_ufo:
        return
    with tempfile.TemporaryDirectory() as d:
        tmp = pathlib.Path(d)
        compilar(tmp)
        with concurrent.futures.ThreadPoolExecutor() as ex:
            list(ex.map(ajustar, sorted((tmp / "otf").glob("*.otf"))))
        shutil.rmtree(SALIDA, ignore_errors=True)
        acabar(tmp / "Xerea[wght].ttf", SALIDA / "variable" / "Xerea[wght].ttf", "Light", True)
        for estilo in PESOS:
            for t in ("ttf", "otf"):
                acabar(tmp / t / f"Xerea-{estilo}.{t}", SALIDA / t / f"Xerea-{estilo}.{t}", estilo)
    for r in sorted(SALIDA.rglob("*.*")):
        print(f"{r.relative_to(AQUI)}  {r.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
