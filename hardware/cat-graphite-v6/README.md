# Grafitowy kot v6

Kolor powierzchni rozjaśniono z czerni do grafitu, aby uwidocznić bryły.
Soczewki, nos i przeguby ogona pozostają ciemniejsze. Zmiana koloru nie oznacza
wyboru konkretnego filamentu, powłoki ani materiału optycznego.

W macOS z FreeCAD w `/Applications/FreeCAD.app` uruchom
`Otworz kota grafitowego.command`. Na innych systemach otwórz FreeCAD,
wybierz **Makro → Makra**, wskaż katalog `tools/freecad` i wykonaj
`Cat_Preview_v6.FCMacro`. Wymagany jest pełny klon repozytorium.
Panel oferuje pięć czynności, pauzę i podgląd wnętrza. MCP nie jest potrzebne
do odtwarzania animacji. Makro zmienia pozy modelu w pamięci; zamykając podgląd,
nie zapisuj zmian, jeśli chcesz zachować pozycję z repozytorium.

Geometria pochodzi z technicznej rewizji v5: uwzględnia poprawioną kamerę,
mikrofony, mniejszy głośnik i obwiednię konkretnego akumulatora z tacą próbną.
Nierozmieszczony sterownik PCA9685 jest w grupie `UnplacedParts`, ukrytej dla
czytelności podglądu. Jego ukrycie nie rozwiązuje braku miejsca i mocowania.

Ogon w animacji nadal przedstawia zachowania koncepcyjne. Rzeczywiste próbki
przegubów są w [pakiecie prób v5](../fit-parts-v5/README.md); nie podmieniono
nimi wizualnego ogona, ponieważ wymagają wydruku i pomiaru pasowania.

Cały robot nadal nie jest zwolniony do produkcji. Otwarte zadania zawiera
[przegląd techniczny](../preproduction-v4/README.md). Zmiana wyglądu nie zamyka
mocowań, napędów, wiązek, tolerancji ani testów fizycznych.

Skrypty: `tools/freecad/Cat_Graphite_v6.FCMacro`, `Cat_Preview_v6.FCMacro` oraz
moduły ruchu z v3. Przed uruchomieniem generatora potrzebny jest model v5.
