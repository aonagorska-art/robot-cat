> Archiwum projektu. Aktualne zakupy w Botlandzie i status konstrukcji: [PDF v6B](../../output/pdf/Robot_kot_v6_dokumentacja_zakupow_i_montazu.pdf).
> Podgląd uruchamiaj według [instrukcji v6](../cat-graphite-v6/README.md); stare skróty lokalne nie są dołączone.

> Przegląd przed zakupami (2026-09-09): [aktualne rozbieżności i status produkcyjny](../preproduction-v4/README.md). Wcześniejsze modele/raporty nie stanowią kompletnej dokumentacji montażowej.

# Czarny kot v3 — segmentowy ogon i większa głowa

Uruchom `Otworz kota v3.command`. W panelu „Kotek — czynności” wybieraj spacer,
odpoczynek, zaciekawienie, zabawę i sen. Model roboczy znajduje się w
`/Users/alenagler/Library/Application Support/Catbot/Kot_czarny_segmenty_v3.FCStd`.
Plik w tym folderze jest kopią przekazanego stanu. Wersje v1 i v2 są zachowane.

## Zmiany

- Czarne wykończenie głowy, uszu, grzbietu, ogona i konstrukcji nóg.
- Głowa powiększona o 25% liniowo; rzeczywiste wymiary obwiedni elektroniki
  zachowane. Kamera, ToF i mikrofony przesunięte do nowej skorupy.
- Ogon: 12 zwężających się członów po 15 mm między środkami przegubów,
  łącznie 180 mm. Puste skorupy długości 13,5 mm i sferyczne obwiednie połączeń
  pokazują proponowane gięcie. Ruch rozkłada się wzdłuż ogona i zależy od czynności.
- Większa pokrywa grzbietu z v2 pozostaje. Geometria napędów nóg nie zmienia się.

## Co przedstawia mechanizm

To koncepcja kinematyczna, nie gotowy projekt do wydruku i montażu.
Proponujemy bierne segmenty z elastycznymi połączeniami i napęd cięgnami.
Widoczne kuliste połączenia są obwiedniami przegubów: nie mają jeszcze gniazd,
retencji, ograniczników ani zaprojektowanych prowadnic cięgien. Rezerwy napędów
przy nasadzie pochodzą z v2; nie potwierdzono ich przydatności do nowego mechanizmu.
Nie ma osobnego serwa w każdym segmencie. Animowane kąty nie stanowią rozwiązania
kinematyki odwrotnej cięgien ani komend dla sprzętu. ROS i sterowanie głosem nie są
jeszcze połączone z tym podglądem.

Powiększona głowa wymaga ponownego doboru momentu napędu szyi i mocowań.
Skalowanie skorupy powiększa również jej grubość. Otwory i mocowania wymagają
weryfikacji pod konkretne podzespoły. Zewnętrzne nogi nadal mają robotyczną formę;
anatomiczna sylwetka łap wymaga osobnego projektu osłon z zachowaniem ich ruchu.

## Źródła i sprawdzenie

Generator: `tools/freecad/Cat_Upgrade_v3.FCMacro` uruchamiany na v2.
Panel: `Cat_Preview_v3.FCMacro`, moduły `cat_segmented_tail.py`, `cat_tail_motion.py`
i `WAVEGO_Motion.FCMacro` obok roboczego modelu.

Sprawdzono stałą długość wszystkich członów w 505 pozycjach pięciu zachowań.
Raport `validation-v3.json` dokumentuje sprawdzone bryły i próbki prześwitów
względem pokrywy. Nie jest to pełna analiza kolizji, wytrzymałości ani równowagi.
