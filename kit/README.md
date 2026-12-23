# Stavebnice postav

Jedno tělo, jedna kostra, výměnné díly. Postava = jeden řádek v `characters.json`.
Celá postava má zhruba 2 000 až 3 500 trojúhelníků. Detaily jsou namalované v textuře.

## Nová postava

1. V `characters.json` zkopíruj řádek a změň hodnoty.
2. Spusť `blender -b parts.blend -P export.py -- jmeno`.
3. Hotový soubor najdeš v `glb/jmeno.glb`.

## Co jde měnit

| Položka | Možnosti |
|---|---|
| `outfit` | `stillsuit`, `tunic`, `uniform` |
| `palette` | `pousti`, `pisek`, `tmavy`, `arena`, `namornik` (další přidáš v `paint.py`) |
| `hair` | `hair_curly`, `hair_short`, `hair_braids`, nebo vynech |
| `turban` | barva, nebo vynech |
| `beard` | `goatee`, `stubble`, nebo vynech |
| `scarf.parts` | `scarf_cowl`, `scarf_wrap`, `scarf_tail_long`, `scarf_tail_short`, `scarf_stream` |
| `gear` | `belt_pouches`, `sheath`, `knife`, `hooks`, `coat_skirt` |
| `skin` | barva kůže |
| `brow` | tloušťka obočí, 1.0 = základ, 0 = bez obočí |
| `slope` | sklon obočí, 0 = klidné, 1 = zamračené |
| `scale`, `slim` | výška a šířka, 1.0 = základ |
| `pose` | `stoj`, `souboj`, `strazi`, `jizda`, `chuze` (úhly jsou v `poses.json`) |

## Obličej

`face` mění rysy. Hodnoty jsou zhruba od -1 do 1, 0 = základ.

`jaw` šířka čelisti, `long` délka obličeje, `nose` velikost nosu, `nosew` šířka nosu,
`chin` brada, `cheek` lícní kosti, `brow` nadočnicový oblouk, `skull` šířka hlavy

## Soubory

- `parts.blend`: tělo a všechny díly
- `glb/`: hotové postavy, 17 kostí, 6 póz, zavírání pěstí (`fist_L`, `fist_R`)
- `base.py` vyrobí díly, `paint.py` maluje textury, `assemble.py` skládá a renderuje, `export.py` ukládá GLB, `lineup.py` vyrenderuje hotové soubory

Základní holé tělo: Blender Human Base Meshes (CC0). Ostatní díly a textury jsou vyrobené tady.
