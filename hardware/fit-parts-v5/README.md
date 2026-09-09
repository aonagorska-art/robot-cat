# Próby pasowania v5 — ogon i akumulator

**Aktualizacja zakupowa:** zakupy planujemy w Botlandzie. Pakiet Gens ace poniżej
jest historycznym wzorcem tacy, nie zatwierdzonym zamówieniem. Dobór nowego
pakietu jest otwarty; zobacz [PDF v6B](../../output/pdf/Robot_kot_v6_dokumentacja_zakupow_i_montazu.pdf).

**Stan posiadania:** tylko Raspberry Pi; pozostałe części dobieramy do zakupu
albo druku. **Ten pakiet jest do ręcznego testu pasowania, nie do montażu
kompletnego robota ani prób z zasilonymi napędami.**

## Pliki do druku

Każdy plik STL ma jednostki mm, jedną zamkniętą bryłę i spód na z=0.
STEP służy do edycji w CAD. Model zestawu: `Kot_probki_pasowania_v5.FCStd`.

| Para | Pliki STL | Luz boczny na stronę | Średnica otworu osi |
|---|---|---:|---:|
| A | `Fork_20.stl`, `Tongue_20.stl` | 0,20 mm | 2,20 mm |
| B | `Fork_30.stl`, `Tongue_30.stl` | 0,30 mm | 2,30 mm |
| C | `Fork_40.stl`, `Tongue_40.stl` | 0,40 mm | 2,40 mm |
| Taca | `BatteryTrayFit.stl` | 2 mm wokół obwiedni pakietu | — |

Oznaczenia 20/30/40 wynikają z nazw plików, nie są wygrawerowane w próbkach.
Po wydruku oznaczyć je markerem, żeby nie pomylić par. Jednostka luzu w tabeli
jest milimetrem, a nie procentem skalowania slicera.

## Ustawienia startowe i wykonanie próbki

Propozycja do sprawdzenia na docelowej drukarce: PETG, dysza 0,4 mm,
warstwa 0,2 mm, 4 obrysy. Parametry temperatury i chłodzenia zgodne z konkretnym
filamentem. To ustawienia próbne, nie zatwierdzona technologia części nośnej.
Nie skalować modeli. Skurcz i kompensację otworów zanotować w wyniku.

Drukować w orientacji eksportu. Otwory osi w próbkach są poziome; obejrzeć je
w slicerze i usunąć nitki po wydruku. Jeżeli wymagają rozwiercenia, zapisać
użyte wiertło — wynik nie będzie wtedy testem otworu prosto z drukarki.
Taca ma szczeliny 20 × 2 mm w bocznych ściankach: mostkowanie długości 20 mm
może wymagać podpór lub ustawień mostów. Podpory muszą dać się całkowicie usunąć.

Sześć próbek przegubu ma łącznie ok. 5,98 cm³ objętości materiału CAD.
Cały pakiet z tacą ma 19,55 cm³. Zużycie filamentu i czas odczytać w slicerze;
nie są równe automatycznie objętości CAD z powodu ścieżek, wypełnienia i podpór.

## Przegub: złożenie bez napędu

Do próby potrzebna jest oś o rzeczywistej średnicy około 2 mm. Gładki sworzeń
jest lepszym sprawdzianem łożyskowania niż gwint. Można wstępnie sprawdzić
zestawienie ręcznie śrubą M2 × 16, dwiema podkładkami M2 i nakrętką
samohamowną M2; to oprzyrządowanie próby, nie zatwierdzony zestaw osi ogona.
Długość musi pozwalać na pełne zazębienie nakrętki dla kupionych elementów.
Nie zaciskać nakrętką widełek na języku. Nie uruchamiać serwa na tej próbce.

1. Zmierzyć otwór, grubość języka i szczelinę widełek po druku.
2. Wsunąć język, przełożyć oś i sprawdzić brak pęknięć lub rozpychania widełek.
3. Sprawdzić ręcznie ruch od −60° do +60°, bez używania siły do przełamania oporu.
4. Wybrać najmniejszy luz, który daje płynny ruch bez klinowania w całym zakresie.
5. Zanotować luz, opór i ślady zużycia po kilkudziesięciu ręcznych ruchach.

75 próbek położeń CAD (3 pary × 25 kątów) nie wykazało przecięć brył.
Ta kontrola nie obejmuje tolerancji wydruku, odkształcenia, tarcia ani trwałości.
Próbki nie są jeszcze pełnymi segmentami ogona: nie mają cięgien, ograniczników,
retencji osi docelowej, osłon ani połączenia z następnym przegubem.

## Akumulator i taca

Kandydat wybrany do projektu: **Gens ace GEA223S60X6SGT, Adventure, 3S
2200 mAh 60C z XT60**. Bieżąca strona producenta podaje około
**90 × 43 × 19 mm, 158 g**. Używać dokładnego SKU; starsze warianty o podobnej
nazwie mają inne wymiary. Strona zawiera też ogólny opis T-Plug, podczas gdy
nazwa i specyfikacja wskazują XT60 — przed zakupem potwierdzić wariant u sprzedawcy.
Dane zachowano jako opis wcześniejszej obwiedni CAD.

Taca ma wymiar zewnętrzny 98 × 51 × 7,2 mm, wnętrze 94 × 47 mm i dno 2,2 mm.
Rezerwa na podkładkę ochronną wynosi 3 mm. Dwie pary szczelin są pod pasy 20 mm;
rzeczywista grubość pasa musi mieścić się w szczelinie po druku. Pasy mają
trzymać pakiet bez jego zgniatania. Ta taca nie ma jeszcze mocowania do ramy.

Najpierw sprawdzić pasowanie nieprzewodzącym klockiem 90 × 43 × 19 mm.
Pod pakiet usunąć zadziory i ostre krawędzie oraz zastosować warstwę ochronną.
Gabaryt nie obejmuje przewodów, wtyku i wyjścia balansera. Droga wyjmowania
pakietu, miejsce dla złączy i mocowanie do ramy nadal wymagają projektu.

W osobnej kopii robota `Kot_v5_PAKIET_I_PASOWANIE.FCStd` obwiednia pakietu
oraz tacy nie przecięła widocznych brył w sprawdzonej nieruchomej pozycji.
`battery-check-v5.json` dokumentuje zakres: bez prowadzenia kabli i bez
zatwierdzenia montażu. Tego wyniku nie należy nazywać pełną kontrolą kolizji.

## Dane potrzebne po próbie

W `WYNIK_PROBY.md` zapisać drukarkę, materiał, ustawienia, wymiary i wybraną parę.
Bez tej próby nie zamykamy luzów wszystkich dwunastu przegubów ani nie zamawiamy
kompletu wydruków ogona. Pozostałe otwarte tematy robota pozostają opisane w
[przeglądzie v4](../preproduction-v4/README.md).

Generatory: `tools/freecad/Cat_Fit_Parts_v5.FCMacro`. Generator tworzy osobny dokument próbek.
Historyczny generator rozmieszczenia baterii oczekuje na pobranie z iCloud;
gotowy model v5 jest dołączony.
