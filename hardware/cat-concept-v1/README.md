> Archiwum projektu. Aktualne zakupy w Botlandzie i status konstrukcji: [PDF v6B](../../output/pdf/Robot_kot_v6_dokumentacja_zakupow_i_montazu.pdf).
> Podgląd uruchamiaj według [instrukcji v6](../cat-graphite-v6/README.md); stare skróty lokalne nie są dołączone.

# Kot — głowa, elektronika i podgląd ruchu

Stan: 9 września 2026. Pierwsza koncepcja przestrzenna na bazie WAVEGO
z repozytorium syskaseb (0f16a45).

## Otwieranie

- `Otworz kota.command` uruchamia FreeCAD oraz panel ruchu na tym Macu.
- **Play trot / Pause** uruchamia i zatrzymuje podgląd nóg.
- **Poruszaj głową** dodaje obracanie i pochylanie głowy.
- **Pokaż elektronikę (prześwietlenie)** odsłania wnętrze.
- **Stand** przywraca pozycję spoczynkową nóg; suwak fazy pozwala oglądać kolejne pozy.
- `ruch-kota.gif` działa bez FreeCAD. To animacja przegubów, nie symulacja chodzenia po podłożu.

Plik roboczy otwierany przez skrót znajduje się w
`/Users/alenagler/Library/Application Support/Catbot/Kot_glowa_elektronika_v1.FCStd`.
Ten katalog omija problem dostępu FreeCAD do synchronizowanego Pulpitu.
Plik FCStd w tym folderze projektu jest kopią przekazaną 9 września;
późniejsze zapisy w FreeCAD zmieniają plik roboczy, nie aktualizują automatycznie tej kopii.

## Układ elektroniki

| Miejsce | Elementy | Uzasadnienie |
|---|---|---|
| Dolna, środkowa komora | Bateria: rezerwa 114 × 38 × 28 mm | Niska masa skupiona w środku; konkretny pakiet do potwierdzenia |
| Środek nad ramą | Pi 4/5, nad nim miejsce na HAT i chłodzenie | Fabryczna pokrywa ma tylko 54 mm szerokości; Pi wymaga szerszej nadbudowy |
| Tył nad ramą | Dwie przetwornice, rezerwa na listwę i bezpieczniki | Oddzielenie zasilania od głowy i dostęp przez zdejmowany grzbiet |
| Przód nad ramą | Adapter magistrali serw, IMU, dotyk, audio, głośnik | Krótkie połączenia; głośnik nie obciąża szyi |
| Głowa | Kamera, ToF, rezerwa mikrofonów i serwa pochylenia | Przednia skorupa, tylna pokrywa, osobne uszy i pysk |
| Szyja | Rezerwa serwa obrotu i przelotu przewodów | Dwie osie; model serw i mocowania wymagają doboru |

Nowy grzbiet ma obwiednię 214 × 96 × 68 mm i ściany nominalnie 2 mm.
Bateria zostaje pod oryginalną pokrywą; jej wymiana wymaga dostępu od dołu
lub demontażu tej pokrywy. Mechanizm szybkiego wyjmowania nie jest jeszcze zaprojektowany.
Rozdzielacz i bezpieczniki są wspólną rezerwą miejsca — po wyborze modeli trzeba
rozmieścić każdą oprawkę, wyłącznik i złącze oddzielnie. Napęd ogona, ostateczny
moduł mikrofonowy i wiązki nie mają jeszcze dopasowanych uchwytów.

Głowa ma jedną kamerę zgodnie z aktualną listą części. Drugie oko jest dekoracyjne.
Pierścienie, okna optyczne, śruby pokryw i prowadzenie taśmy kamery wymagają
opracowania przed drukiem. Obwiednie serw nie oznaczają potwierdzonego udźwigu.

## Wyniki sprawdzenia

- Nowe bryły są poprawne geometrycznie i każda ma jedną bryłę stałą.
- W pozycji neutralnej sprawdzone obwiednie elektroniki nie przecinają się
  ze sobą ani z nowymi skorupami (wyniki w `validation.json`).
- Wstępna kontrola poprzedniego dnia nie wykazała przecięć obwiedni z częściami ramy.
- Animacja zawiera 32 klatki i korzysta z istniejącego sterowania 12 przegubami WAVEGO.
- Pełny test MCP wykrył 15 narzędzi i potwierdził działający serwer FreeCAD.

Przy przyjętej gęstości PLA 1,24 g/cm³ skorupa grzbietu ma około **133 g**,
a obie skorupy głowy, pysk, uszy i pierścienie oczu razem około **66 g**.
To masa samej geometrii, bez śrub, elektroniki, serw, przewodów i ustawień slicera.
Następna iteracja powinna odchudzić grzbiet i zweryfikować masę całego robota.

Nie sprawdzono sił, momentów, równowagi, chłodzenia, pełnej bezkolizyjności ruchu,
zasięgu optyki ani tolerancji montażu. To model do oceny układu i wyglądu;
nie jest jeszcze gotowym projektem produkcyjnym.

Źródła wymiarów i decyzji: `ZALOZENIA.md` oraz ADR-0001 w katalogu docs/adr.

## Odtworzenie

Skopiuj bazowy plik WAVEGO do `Kot_glowa_elektronika_v1.FCStd`, otwórz kopię
w FreeCAD i uruchom `tools/freecad/Cat_Concept.FCMacro`. Generator nie nadpisuje
istniejącej koncepcji. `Cat_Preview.FCMacro` oraz `WAVEGO_Motion.FCMacro` muszą
leżeć obok roboczego pliku modelu przy uruchamianiu podglądu.
