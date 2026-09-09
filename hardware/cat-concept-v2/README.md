> Archiwum projektu. Aktualne zakupy w Botlandzie i status konstrukcji: [PDF v6B](../../output/pdf/Robot_kot_v6_dokumentacja_zakupow_i_montazu.pdf).
> Podgląd uruchamiaj według [instrukcji v6](../cat-graphite-v6/README.md); stare skróty lokalne nie są dołączone.

# Kotek v2 — ruchomy ogon i większy grzbiet

Osobna wersja koncepcji z 9 września 2026. V1 pozostaje zachowana.

## Oglądanie

Uruchom `Otworz kota v2.command`. W panelu **Kotek — czynności** wybierz:

| Czynność | Ogon | Nogi w podglądzie |
|---|---|---|
| Spacer | Łagodne kołysanie, lekko uniesiony | Istniejąca animacja WAVEGO |
| Odpoczynek | Niżej, powolne kołysanie | Pozycja neutralna |
| Zaciekawienie | Uniesiony, niewielki ruch na boki | Pozycja neutralna |
| Zabawa | Szybsze machanie na boki | Szybsza animacja WAVEGO |
| Sen | Opuszczony, prawie nieruchomy | Pozycja neutralna |

**Pauza / Wznów** zatrzymuje cały podgląd. **Zajrzyj do środka** pokazuje elektronikę.
Zachowania są powiązane z wybraną czynnością w FreeCAD. Nie podłączono ich jeszcze
do głosowego planisty ani sterowania fizycznym robotem w ROS.

## Zmiana obudowy

Zamiast prostokątnego pudełka jest gładki grzbiet wykonany przez kolejne przekroje,
szerszy pośrodku i zwężony przy głowie i ogonie. Jego nominalne stacje obejmują
238 mm długości, około 112 mm szerokości i wysokość do około 121 mm nad początkiem
układu CAD. Spód znajduje się na z=40 mm. Rzeczywistą obwiednię loftu zapisuje raport.
V1 miała 214 × 96 × 68 mm; v2 jest dłuższa i szersza oraz ma łagodniejszy profil.

Ścianka jest modelowana przez odsunięcie wymiarów przekrojów o 1,6 mm —
nie jest to idealnie stała grubość mierzona prostopadle do każdej powierzchni.
Dodano otwory wokół stałych mocowań szyi i ogona. Adapter serw przesunięto
nieznacznie do środka. Osie i geometria nóg WAVEGO pozostają bez zmian.

## Konstrukcja ogona

Dwie osie przy nasadzie: obrót na boki i uniesienie. Zakrzywiony, pusty w środku
człon ma nominalnie około 1,4 mm ścianki i bierną końcówkę. Nie zakładamy silnika
w każdym segmencie. Obie obwiednie napędów umieszczono przy tylnej ramie;
most mocujący jest nieruchomy, niezależny od napędów nóg.

Zastosowano limit prędkości zmiany kąta 60°/s przy przełączaniu czynności,
z obcięciem długiego kroku czasowego po zatrzymaniu aplikacji.
To ustawienia podglądu. Konkretne serwa, przełożenia, łożyskowanie, ograniczniki,
śruby, przelot wiązki i przeniesienie napędu na dwie osie wymagają projektu.
Nie jest to gotowy do zbudowania mechanizm ani kalibracja limitów fizycznych serw.

## Pliki i odtwarzanie

Plik roboczy znajduje się w:
`/Users/alenagler/Library/Application Support/Catbot/Kot_ogon_obudowa_v2.FCStd`.
Kopia w tym folderze dokumentuje przekazany stan. Zapis w FreeCAD zmienia plik roboczy;
nie aktualizuje automatycznie kopii w repozytorium.

Generator zmiany: `tools/freecad/Cat_Upgrade_v2.FCMacro` (uruchamiany na v1).
Panel: `Cat_Preview_v2.FCMacro`, `cat_tail_motion.py` i `WAVEGO_Motion.FCMacro`
muszą znajdować się obok modelu v2. Generator odmówi nadpisania istniejącej v2.

Sprawdzono zakresy wszystkich pięciu zachowań oraz ograniczenie prędkości przejść
(4 testy). Kontrole geometrii i obwiedni są kontrolami koncepcji, nie analizą
równowagi, udźwigu, trwałości wydruku ani pełnego zakresu kolizji rzeczywistego robota.

## Wynik końcowy v2

Zmierzona obwiednia pokrywy: **238,0 × 112,8 × 81,3 mm**.
Szacowana masa samej pokrywy przy 1,24 g/cm³: **158,4 g**, czyli około 25 g
więcej niż w v1. Ogon (pusta skorupa, końcówka, pierścień) ma około **10,4 g**
przy tej samej gęstości; napędy i mocowania nie są w tej liczbie.

Sprawdzono poprawność brył oraz 60 próbek pozycji ogona we wszystkich pięciu
czynnościach względem pokrywy. Szczegóły w `validation-v2.json`.
To nie zastępuje sprawdzenia ruchomych nóg, wiązek, tolerancji i sił w realnym robocie.
