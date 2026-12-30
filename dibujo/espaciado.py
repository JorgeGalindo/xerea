"""El blanco entre letras.

Todo se mide con una sola unidad: el blanco que hay entre dos haches. Los laterales van en
centésimas del lateral de la H, y los ajustes entre parejas, en centésimas del blanco entre dos
haches. Por eso la misma tabla sirve para los dos gruesos.

Los laterales salen de comparar con otras tipografías condensadas libres. Una curva pide menos aire
que un asta, y una letra abierta como la L o la T, mucho menos.
"""
LATERAL = (46, 36)          # el de la H, en la Normal y en la Gruesa
HUECO = (92, 72)            # entre dos haches

RECTA, REDONDA = 100, 88

# lado izquierdo y lado derecho
LATERALES = {
    "A": (95, 95), "B": (100, 72), "C": (88, 70), "D": (100, 88), "E": (100, 50), "F": (100, 34), "G": (88, 80), "H": (100, 100),
    "I": (100, 100), "J": (38, 96), "K": (100, 20), "L": (100, 24), "M": (100, 100), "N": (100, 100), "O": (88, 88), "P": (100, 54),
    "Q": (88, 88), "R": (100, 80), "S": (50, 50), "T": (20, 20), "U": (92, 92), "V": (34, 34), "W": (38, 38), "X": (32, 32),
    "Y": (22, 22), "Z": (46, 42),
    # cifras
    "0": (86, 86), "1": (38, 100), "2": (72, 50), "3": (66, 72), "4": (42, 34), "5": (72, 68), "6": (84, 74), "7": (50, 44),
    "8": (74, 74), "9": (74, 84),
    # otras formas
    "S.ss01": (62, 62), "W.ss02": (38, 38),
    # otras lenguas
    "Æ": (94, 50), "Œ": (88, 50), "Ø": (84, 84), "Þ": (100, 58), "Ð": (26, 88), "Đ": (26, 88), "Ħ": (30, 30), "Ŧ": (20, 20),
    "Ł": (10, 24), "Ŋ": (100, 100), "ẞ": (100, 74), "Ə": (74, 88), "Ʒ": (50, 72), "Ǥ": (88, 24), "Ɨ": (30, 30), "Ʉ": (30, 30), "Ɔ": (70, 88),
    "Ɛ": (72, 66), "Ǝ": (50, 100), "Ɵ": (88, 88), "Ɲ": (-50, 100), "Ɓ": (50, 72), "Ɗ": (50, 88), "Ƙ": (100, 54), "Ƴ": (22, 54),
    # puntuación
    ".": (80, 80), ",": (80, 80), ":": (94, 94), ";": (94, 94), "…": (80, 80), "·": (90, 90), "•": (100, 100), "!": (96, 96),
    "¡": (96, 96), "?": (64, 66), "¿": (66, 64), "-": (64, 64), "–": (66, 66), "—": (56, 56), "_": (0, 0),
    "(": (86, 50), "[": (98, 56), "{": (62, 54), "⟨": (60, 44), "/": (30, 30), "|": (110, 110), "¦": (110, 110), "‖": (110, 110),
    "'": (76, 76), '"': (76, 76), "’": (76, 76), "‘": (76, 76), "”": (76, 76), "“": (76, 76), "‚": (76, 76), "„": (76, 76),
    "‹": (56, 70), "«": (56, 90), "′": (60, 10), "″": (60, 10),
    # cuentas
    "+": (66, 66), "−": (66, 66), "=": (66, 66), "≠": (66, 66), "×": (66, 66), "÷": (66, 66), "±": (66, 66), "<": (66, 66),
    "≤": (66, 66), "~": (66, 66), "≈": (66, 66), "¬": (66, 66), "^": (56, 56), "∞": (66, 66), "√": (30, 0),
    # símbolos
    "°": (84, 84), "ª": (80, 80), "º": (80, 80), "*": (54, 54), "#": (60, 60), "%": (84, 84), "‰": (84, 84), "&": (72, 66),
    "@": (84, 84), "©": (72, 72), "®": (72, 72), "℗": (72, 72), "™": (66, 90), "№": (100, 80), "§": (62, 62), "¶": (72, 100),
    "†": (54, 54), "‡": (54, 54),
    # monedas
    "€": (36, 66), "$": (56, 56), "¢": (86, 66), "£": (52, 46), "¥": (26, 26), "₹": (54, 62), "₿": (100, 72), "₲": (86, 80), "₱": (40, 40),
    "₩": (24, 24), "₦": (24, 24), "₽": (30, 54),
    # flechas
    "→": (84, 64), "↑": (64, 64), "↓": (64, 64), "↔": (64, 64), "↕": (64, 64), "↗": (70, 70), "↖": (70, 70), "↙": (70, 70),
    "↘": (70, 70), "◌": (80, 80),
}
# los que son otro del revés
for a, b in {")": "(", "]": "[", "}": "{", "⟩": "⟨", "\\": "/", "›": "‹", "»": "«", ">": "<", "≥": "≤", "←": "→"}.items():
    LATERALES[a] = LATERALES[b][::-1]

# ---- ajustes entre parejas
# Los grupos juntan los glifos que tienen el mismo lado. Las letras con acento entran con su letra.
PRIMERA = {                 # por el lado derecho
    "A": "A", "B": "B ẞ", "C": "C", "D": "D Ð Đ Ɔ Ə Ɗ", "E": "E Æ Œ", "F": "F", "G": "G", "K": "K", "L": "L Ł", "O": "O Ø", "P": "P", "Q": "Q",
    "R": "R", "S": "S", "T": "T Ŧ", "V": "V", "W": "W W.ss02", "X": "X", "Y": "Y", "Z": "Z", "2": "2", "4": "4", "5": "5", "7": "7",
    "punto": ". , …", "guion": "- – —", "comilla": "’ ” ' \"", "abre": "‘ “ „ ‚", "barra": "/",
    "Î": "Î Ï Ĩ Ī Ĭ Ǐ", "Í": "Í", "(": "( [ {",
}
SEGUNDA = {                 # por el lado izquierdo
    "A": "A Æ", "J": "J", "O": "O C G Q Œ Ø", "S": "S", "T": "T Ŧ", "U": "U", "V": "V", "W": "W W.ss02", "X": "X", "Y": "Y", "Z": "Z",
    "1": "1", "4": "4", "7": "7", "punto": ". , … ‚ „", "guion": "- – —", "comilla": "’ ” ' \" ‘ “", "barra": "/",
    "Î": "Î Ï Ĩ Ī Ĭ Ǐ", "Ì": "Ì", ")": ") ] }",
}
AJUSTES = {
    "A": dict(T=-6, Y=-5),
    "B": dict(T=-5, V=-5, X=-6, Y=-9),
    "C": dict(O=-4, guion=-8),
    "D": dict(T=-6, V=-4, X=-8, Y=-8),
    "E": dict(O=-5, guion=-6),
    "F": dict(A=-7, J=-40, O=-6, S=-4, punto=-56, guion=-8),
    "G": dict(T=-4, Y=-5),
    "K": dict(J=-8, O=-10, S=6, guion=-16),
    "L": dict(O=-6, T=-50, U=-6, V=-36, W=-28, Y=-42, comilla=-92, guion=-26, **{"1": -26, "4": -20, "7": -20}),
    "O": dict(T=-6, V=-4, X=-8, Y=-8),
    "P": dict(A=-5, J=-40, X=-8, Z=-8, punto=-72),
    "Q": dict(T=-6, V=-5, Y=-8, S=10, X=14, Z=14, punto=10, barra=10, **{")": 26}),
    "R": dict(T=-5, V=-4, Y=-7),
    "S": dict(S=-5),
    "T": dict(A=-6, J=-30, O=-6, T=10, V=8, W=6, Y=9, punto=-46, guion=-38, **{"4": -20}),
    "V": dict(J=-26, O=-4, S=-4, T=8, Y=8, punto=-42, guion=-16, **{"4": -14}),
    "W": dict(J=-20, T=6, Y=6, punto=-34, guion=-10, **{"4": -10}),
    "X": dict(O=-8, guion=-16),
    "Y": dict(A=-5, J=-36, O=-8, S=-6, T=9, V=8, W=6, Y=8, punto=-56, guion=-24, **{"4": -20}),
    "Z": dict(O=-4, guion=-10),
    "2": {"4": -12},
    "4": dict(guion=12, **{"1": -10, "7": -8}),
    "5": {"1": -8},
    "7": dict(J=-30, punto=-44, guion=-14, **{"4": -18}),
    "punto": dict(T=-34, V=-34, W=-28, Y=-44, comilla=-40, **{"1": -20, "7": -30}),
    "guion": dict(J=-26, T=-30, V=-14, W=-8, X=-14, Y=-22, Z=-8, **{"1": -10, "7": -20}),
    "comilla": dict(A=-8, J=-40, O=-6, S=-10, punto=-50, **{"4": -30}),
    "abre": dict(J=-34),
    "barra": dict(J=-24, barra=-24, Î=34, **{"4": -20}),
    # los acentos anchos de dos íes seguidas, que en kikuyu se dan en «ĩĩ»
    "Î": dict(Î=66, Ì=34, **{")": 20}),
    "Í": dict(Î=30, Ì=26),
    "(": dict(Î=20),
}


def lateral(nombre, peso):
    """El blanco de cada lado, en unidades de la fuente."""
    izquierda, derecha = LATERALES[nombre]
    lado = LATERAL[0] + (LATERAL[1] - LATERAL[0]) * peso
    return izquierda * lado / 100, derecha * lado / 100


def ajuste(centesimas, peso):
    return centesimas * (HUECO[0] + (HUECO[1] - HUECO[0]) * peso) / 100
