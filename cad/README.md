# Noga — model do druku

Parametryczny model jednej nogi w OpenSCAD. Źródłem jest `leg.scad`; pliki
`stl/` i podglądy `preview/` są **generowane**, nie edytowane ręcznie.

```bash
./cad/build.sh          # potrzebuje: brew install --cask openscad
```

| część | co to jest |
|---|---|
| `coupon` | **wydrukuj to pierwsze** — próbka sprawdzająca dopasowanie serwa i tarczy |
| `adapter` | tarcza między orczykiem serwa a segmentem |
| `thigh` | oś uda → oś kolana, niesie serwo kolana |
| `calf` | oś kolana → łapa, z czopem na nakładkę |
| `hip` | orczyk serwa roll → korpus serwa uda, przesunięcie 25 mm |

Wymiary segmentów (110 + 110 mm, przesunięcie bioder 25 mm, promień łapy
12 mm) pochodzą **wprost z `cat.urdf.xacro` przy `scale 1.0`** — czyli z tego
samego modelu, na którym policzono chód i momenty. Zmiana ich tutaj bez
zmiany tam unieważnia wyniki symulacji.

## Czego ten model nie wie

**Producent nie publikuje dwóch rzeczy: rozstawu otworów montażowych serwa
i okręgu śrub na orczyku.** Znane są tylko wymiary korpusu (45,2 × 24,7 ×
35 mm) i wał (25T, ⌀5,9 mm, śruba M3×6).

Model omija to na dwa sposoby:

1. **Serwo nie jest przykręcane przez własne otwory** — siedzi w kołysce
   obejmującej korpus, dociśnięte opaską zaciskową. Do tego wystarczą wymiary
   zewnętrzne, które są znane.
2. **Wszystkie niepewne wymiary są w `adapter`** — tarczy o średnicy 30 mm,
   która drukuje się w kilka minut. Jeśli okrąg śrub nie trafi, przedrukowujesz
   tarczę, a nie 110-milimetrową belkę.

Wartości w bloku `MEASURE THESE ON THE REAL SERVO` to **rozsądne punkty
wyjścia, nie dane katalogowe**. Zmierz prawdziwe serwo i popraw je.

## Kolejność

1. Wydrukuj **`coupon`** — dwie rzeczy na jednej płytce: wlot kołyski i pełna
   tarcza. Sprawdź, czy korpus serwa wchodzi bez siłowania i czy tarcza pasuje
   do orczyka.
2. Popraw blok `MEASURE` i przedrukuj próbkę, jeśli trzeba.
3. Dopiero potem `thigh`, `calf`, `hip`.

Dokument montażowy mówi to samo o całych nogach: złóż jedną i sprawdź, zanim
powstaną pozostałe trzy. Błąd wykryty na próbce kosztuje kwadrans, na
czwartej nodze — cztery wydruki.

## Druk

Parametry z `docs/montaz.pdf`: PETG, 3–4 obrysy, wypełnienie 30–40%, warstwa
0,2 mm.

Segmenty są **płaskimi płytami w płaszczyźnie XZ** i tak trzeba je drukować —
płasko na stole, warstwami prostopadle do osi stawu. Zginanie podczas kroku
jest wtedy wzdłuż warstw, a nie w poprzek, więc nie rozwarstwia wydruku.

Nakrętki M3 wpadają w kieszenie od zewnętrznej strony piasty; śruby wchodzą od
strony serwa.

## Czego tu nie ma

Korpusu, głowy i mocowania nogi do korpusu. Noga jest tym, co dokument
montażowy nazywa minimum do ruszenia dalej — resztę można projektować, gdy
ta jedna okaże się pasować.
