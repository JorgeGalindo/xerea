# Xerea

[English](README.md) · [Probarla y descargarla](https://jorgegalindo.eu/xerea/) · [Las láminas](https://jorgegalindo.eu/xerea/laminas/)

![La palabra Xerea en contorno, con sus puntos, sus tiradores y su curvatura](documentation/xerea.svg)

Xerea es una tipografía libre de mayúsculas, sacada de las placas azules de cerámica de las calles de València. Sale de la letra de A redonda, la más repetida: la llevan 33 de las 53 placas que fotografiamos. La Xerea es un barrio de Ciutat Vella.

Tiene cuatro gruesos y una fuente variable con todos los de en medio.

**Hecha con IA.** Claude, el modelo de IA de Anthropic, escribió el programa que dibuja las letras y les pone el espaciado. Jorge Galindo hizo las fotos y tomó las decisiones principales del diseño.

![Los cuatro gruesos, el abecedario y las cifras](documentation/muestra.png)

| Archivo | Qué es |
|---|---|
| `fonts/variable/Xerea[wght].ttf` | La variable, de 300 a 700 |
| `fonts/ttf/` | Light (Fina), Regular (Normal), Medium (Media) y Bold (Gruesa), en TrueType |
| `fonts/otf/` | Las mismas cuatro en OpenType, con curvas PostScript y hinting |
| `fonts/webfonts/` | Las cinco en WOFF2. La variable ocupa 21 KB |
| `sources/` | Los dos dibujos en UFO y el designspace |

Para instalarla basta con una de las tres carpetas, `fonts/ttf/`, `fonts/otf/` o `fonts/variable/`. Las fuentes se llaman igual en las tres, así que no hay que instalar más de una.

## Qué trae

- 438 dibujos y 588 caracteres. Las minúsculas salen en mayúscula.
- 667 lenguas, según [Shaperglot](https://github.com/googlefonts/shaperglot). Entre ellas están todas las oficiales de la Unión Europea que se escriben con el alfabeto latino, el guaraní, el quechua, el aimara, el hausa, el yoruba y el bambara. También se pueden escribir todas las de España.
- Diez flechas, signos matemáticos y doce monedas.

| Función OpenType | Qué hace |
|---|---|
| `ss01` | S redonda |
| `ss02` | W cruzada |
| `ss03` | Ñ con onda. La de siempre lleva una barrita, como la de la placa de la calle de la Leña |
| `tnum` | Cifras de tabla, todas del mismo ancho |
| `frac`, `numr`, `dnom` | Fracciones. `frac` solo cambia las cifras que tienen una barra al lado, así que se puede dejar puesta en todo un texto |
| `sups`, `subs`, `sinf`, `ordn` | Voladas, subíndices y ordinales |
| `zero` | Cero con raya |
| `locl`, `ccmp`, `mark`, `mkmk` | La ela geminada, la `i` turca, las `Ș Ț` rumanas, la `Ñ` guaraní y los acentos que se enganchan a cualquier letra |

## Cómo está dibujada

El dibujo es un programa en Python. Cada letra es una función que recibe un grueso y devuelve su contorno en curvas cúbicas.

| Archivo | Qué contiene |
|---|---|
| `dibujo/medidas.py` | Las medidas que comparten todas las letras |
| `dibujo/letras.py`, `cifras.py`, `signos.py`, `acentos.py`, `latinas.py` | Las letras, las cifras, los signos, los acentos y las letras de otras lenguas |
| `dibujo/espaciado.py` | El blanco de cada lado y los ajustes entre parejas |
| `dibujo/rasgos.fea` | Las funciones OpenType |
| `dibujo/fuente.py` | Junta todo en dos UFO |

Todos los trazos de en medio van en una de dos líneas, a 445 o a 255 unidades de la base, con la mayúscula a 700. La E, la F, el 3, el 5, el 6 y el 8 usan la de arriba. La A, la B, la G, la H, la K, la P, la R, la Y, el 4 y el 9 usan la de abajo. Cualquier letra nueva tiene que seguir esa regla. El resto de las medidas está en [las láminas](https://jorgegalindo.eu/xerea/laminas/), que también se descargan en [PDF](documentation/Xerea-laminas.pdf).

## Cómo se construye

Hace falta Python 3.10 o más nuevo.

```
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python construye.py
python pruebas.py
```

`construye.py` dibuja las letras, escribe `sources/` y compila `fonts/`. Tarda unos segundos, y el mismo dibujo da siempre los mismos archivos. Quien prefiera corregir los UFO a mano, en un programa de tipografía, los compila con `python construye.py --desde-ufo`. También se construyen con la herramienta de Google Fonts: `gftools builder sources/config.yaml`.

`pruebas.py` comprueba las lenguas, las funciones OpenType, que no choque ninguna pareja y que los cuatro gruesos casen con la variable. Las fuentes se revisan también con [Fontspector](https://github.com/fonttools/fontspector) y los requisitos de Google Fonts. Se deja fuera una comprobación, `alt_caron`: aquí las minúsculas salen en mayúscula, así que la `ď` y la `ť` llevan el anticircunflejo de la `Ď` y la `Ť`. En la variable se dejan fuera otras dos, `fvar_instances` y `compulsory_axis_values`, porque piden una parada con nombre en 600 y Xerea pasa de la Media (500) a la Gruesa (700). `gftools builder` la añade solo.

## Para colaborar

Se agradecen las correcciones, como aviso o como propuesta de cambio. Las del dibujo van en `dibujo/`, porque los UFO se vuelven a escribir cada vez que se construye la fuente.

## Licencia

Copyright 2026 The Xerea Project Authors (https://github.com/JorgeGalindo/xerea). Los autores están en [AUTHORS.txt](AUTHORS.txt).

[SIL Open Font License 1.1](OFL.txt), sin nombre reservado. Se puede usar en cualquier trabajo, también comercial, y se puede modificar y compartir con la misma licencia. Los programas de este repositorio llevan la misma.

Hecha por Jorge Galindo con Claude. València, diciembre de 2026.
