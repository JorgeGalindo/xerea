# Xerea

[Español](LEEME.md) · [Try it and download it](https://jorgegalindo.eu/xerea/) · [Construction plates](https://jorgegalindo.eu/xerea/laminas/)

![The word Xerea in outline, with its nodes, handles and curvature](documentation/xerea.svg)

Xerea is a free, open-source, all-caps typeface drawn from the blue ceramic street plates of València. It comes from the letter with a round A, the most common one: 33 of the 53 plates we photographed carry it. La Xerea is one of the neighbourhoods of the old town.

It has four weights, from Light to Bold, and a variable font that covers everything in between.

**Made with AI.** Claude, Anthropic’s AI model, wrote the program that draws and spaces the letters. Jorge Galindo took the photographs and made the main design decisions.

![The four weights, the alphabet and the figures](documentation/muestra.png)

| File | Contents |
|---|---|
| `fonts/variable/Xerea[wght].ttf` | Variable font, 300 to 700 |
| `fonts/ttf/` | Light, Regular, Medium and Bold, TrueType |
| `fonts/otf/` | The same four in OpenType, with PostScript curves and hinting |
| `fonts/webfonts/` | All five in WOFF2. The variable font is 21 KB |
| `sources/` | Two UFO masters and the designspace |

To install it, use only one of `fonts/ttf/`, `fonts/otf/` or `fonts/variable/`. They share the same name.

## What is in it

- 438 glyphs and 588 characters. Lowercase code points give capitals.
- 667 languages, as counted by [Shaperglot](https://github.com/googlefonts/shaperglot). Among them are every official language of the European Union written in the Latin alphabet, Guarani, Quechua, Aymara, Hausa, Yoruba and Bambara. All the languages of Spain can be written with it.
- Ten arrows, mathematical signs and twelve currency signs.

| OpenType feature | What it does |
|---|---|
| `ss01` | Round S |
| `ss02` | Crossed W |
| `ss03` | Ñ with a wavy tilde. By default it has a straight bar, like the one on the plate of Calle de la Leña |
| `tnum` | Tabular figures |
| `frac`, `numr`, `dnom` | Fractions. `frac` only changes figures next to a slash, so it can stay on for a whole text |
| `sups`, `subs`, `sinf`, `ordn` | Superiors, inferiors and ordinals |
| `zero` | Slashed zero |
| `locl`, `ccmp`, `mark`, `mkmk` | Catalan `l·l`, Turkish `i`, Romanian `Ș Ț`, Guarani `Ñ`, and accents that attach to any letter |

## How it is drawn

The drawing is a Python program. Each letter is a function that takes a weight and returns its outline in cubic curves.

| File | Contents |
|---|---|
| `dibujo/medidas.py` | The measurements every letter shares |
| `dibujo/letras.py`, `cifras.py`, `signos.py`, `acentos.py`, `latinas.py` | The letters, figures, signs, accents and extra letters |
| `dibujo/espaciado.py` | Side bearings and kerning |
| `dibujo/rasgos.fea` | OpenType features |
| `dibujo/fuente.py` | Puts it all together into two UFO masters |

Code and comments are in Spanish.

Every middle stroke sits on one of two lines, 445 or 255 units high in a cap height of 700. E, F, 3, 5, 6 and 8 use the upper one, and A, B, G, H, K, P, R, Y, 4 and 9 the lower one. Any new letter has to follow this rule. The [plates](https://jorgegalindo.eu/xerea/laminas/) show the rest of the measurements, and there is a [PDF](documentation/Xerea-laminas.pdf) with one plate per page. Both are in Spanish.

## Building

You need Python 3.10 or newer.

```
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python construye.py
python pruebas.py
```

`construye.py` draws the letters, writes `sources/` and builds `fonts/`. It takes a few seconds, and the same drawing always gives the same files. If you prefer to edit the UFOs by hand in a font editor, build them with `python construye.py --desde-ufo`. They also build with Google Fonts’ own tool: `gftools builder sources/config.yaml`.

`pruebas.py` checks language coverage, OpenType features, collisions between letters, and that the static fonts match the variable one. The fonts are also checked with [Fontspector](https://github.com/fonttools/fontspector) and the Google Fonts profile. One check is left out, `alt_caron`: lowercase code points give capitals here, so `ď` and `ť` take the regular caron of `Ď` and `Ť`. Two more are left out for the variable font, `fvar_instances` and `compulsory_axis_values`, because they ask for a named SemiBold (600) and Xerea goes from Medium (500) to Bold (700). `gftools builder` adds that name by itself.

## Contributing

Corrections are welcome, as an issue or as a pull request. Changes to the outlines go in `dibujo/`, because the UFOs are written again on every build.

## Licence

Copyright 2026 The Xerea Project Authors (https://github.com/JorgeGalindo/xerea). The authors are listed in [AUTHORS.txt](AUTHORS.txt).

This Font Software is licensed under the [SIL Open Font License, Version 1.1](OFL.txt), with no reserved font name. You can use Xerea in any work, including commercial work, and you can modify it and share it under the same licence. The programs in this repository have the same licence.

Designed by Jorge Galindo with Claude. València, December 2026.
