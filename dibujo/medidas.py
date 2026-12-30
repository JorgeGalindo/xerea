"""Las medidas de Xerea, en los dos gruesos que se dibujan: la Normal y la Gruesa.

Todo lo que cambia con el peso está aquí como una pareja (Normal, Gruesa). La Media y la
Semigruesa salen de mezclar las dos. Las letras de letras.py solo piden estas medidas; no llevan números sueltos de grosor.
"""
ALTO = 700          # la mayúscula
SOBRA = 9           # lo que las redondas pasan de la línea, arriba y abajo
LINEA_ALTA = 445    # 64 %: la E, la F, el 3, el 5, el 6, el 8, la & y el €
LINEA_BAJA = 255    # 36 %: la A, la B, la G, la H, la K, la P, la R, la Y, el 4 y el 9
CENTRO = 352        # la S, la X, el guion y los demás signos
ASTA = (76, 112)    # el trazo de pie, que da nombre a los dos gruesos
MEDIA, SEMIGRUESA = 86, 98      # los de en medio: de un grueso al siguiente el trazo engorda lo mismo, alrededor de un 14 %


class Medidas:
    """peso: 0, la Normal; 1, la Gruesa.

    ancho, asta y brazo multiplican los anchos, los trazos de pie y los tumbados. Sirven para dibujar
    las letras que van en pequeño dentro de un signo, que necesitan más grueso para no verse flacas.
    """

    def __init__(self, peso, ancho=1.0, asta=1.0, brazo=1.0):
        self.peso, self.ancho, self.asta, self.brazo = peso, ancho, asta, brazo
        v = self.v
        # trazos
        self.V = v(*ASTA) * asta              # astas
        self.D = v(74, 108) * asta            # diagonales, medidas en horizontal
        self.T = v(68, 92) * brazo            # brazos: los trazos de arriba y de abajo
        self.C = v(70, 94) * brazo            # el lomo de las redondas
        self.B = v(64, 84) * brazo            # barras y lengüetas de en medio
        self.L = v(71, 92) * brazo            # el cierre inclinado de la P, la R y la B, en vertical
        # anchos y aire
        self.X = self.w(294, 316)             # la H
        self.aire = v(92, 72)                 # el blanco entre dos astas seguidas
        # curvas: la misma tensión por fuera y por dentro
        self.kv, self.kh = 0.618, v(0.65, 0.66)
        self.ry = 116                         # alto del arco de fuera
        self.ri = v(54, 48)                   # y del de dentro
        self.cx, self.cy = 90, 84             # esquina de fuera de la B, la P y la R
        self.ix, self.iy = 36, 47             # y la de dentro
        # el punto
        self.pw, self.ph = v(82, 118), v(78, 96)

    def v(self, normal, gruesa):
        return normal + (gruesa - normal) * self.peso

    def w(self, normal, gruesa):
        """Un ancho, que además se estira en las letras pequeñas."""
        return self.v(normal, gruesa) * self.ancho

    def chica(self, ancho=1.0, asta=1.0, brazo=None):
        return Medidas(self.peso, ancho, asta, asta if brazo is None else brazo)

    # ---- alturas de las redondas: fuera y dentro, arriba y abajo
    @property
    def arriba(self):
        """(lo más alto, donde empieza el arco, lo más alto de dentro, donde empieza el de dentro)"""
        y = ALTO + SOBRA
        return y, y - self.ry, y - self.C, y - self.C - self.ri

    @property
    def abajo(self):
        return -SOBRA, self.ry - SOBRA, self.C - SOBRA, self.C - SOBRA + self.ri


NORMAL, GRUESA = Medidas(0.0), Medidas(1.0)
