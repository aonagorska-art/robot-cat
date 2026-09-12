# Kontynuacja projektu robota-kota

Stan przekazania: 12.09.2026. Repozytorium zawiera kod potrzebny do dalszej pracy;
nie wymaga plików ani dostępu do poprzedniego laptopa.

## Co jest aktualne

- `hardware/cat-graphite-v6/Kot_v6_GRAFIT.FCStd`: edytowalny grafitowy model FreeCAD.
- `tools/freecad/Cat_Preview_v6.FCMacro`: podgląd ruchu; instrukcja w folderze v6.
- `output/pdf/Robot_kot_v6_dokumentacja_zakupow_i_montazu.pdf`: PDF v6B z polskimi kartami Botlandu.
- `hardware/fit-parts-v5`: 7 STL / 7 STEP próbek pasowania oraz protokół pomiarów.
- `src/`, `run/`, `pixi.toml`: najnowsze lokalne zmiany symulacji, zachowań,
  nawigacji mieszkania oraz opcjonalnego planisty i rozpoznawania mowy.
- `cad/leg.scad`: parametryczny projekt nogi zgodnej z wymiarami URDF,
  wymagający pomiarów rzeczywistego serwa. Nie jest zamiennikiem nóg WAVEGO
  z modelu FreeCAD bez dalszej integracji.

Starsze materiały obecne już w historii repozytorium nie są aktualnym koszykiem.
Nie dodano starych pobrań V7-V10, prywatnych notatek ani archiwów z laptopa.
Późniejszy lokalny zapis FreeCAD zawierał zmianę pozy i widoczności; model bazowy
pozostaje bez zmian. Nie publikowano haseł, kluczy, lokalnych środowisk ani modeli AI.

## Jak uruchomić

1. Sklonować repozytorium. Do niezależnej kontynuacji można zrobić fork na własne
   konto GitHub; nie jest potrzebne konto ani komputer poprzedniej osoby.
2. Podgląd CAD: zainstalować FreeCAD, wykonać `Cat_Preview_v6.FCMacro` z pełnego
   klonu. MCP jest opcjonalnym narzędziem edycji i nie jest zależnością animacji.
3. ROS/Gazebo: stosować Runbook z `README.md`; macOS Apple Silicon używa Pixi,
   a Linux/Windows ścieżki `run/docker/`. Odtworzyć środowisko i zbudować pakiety.
4. Opcjonalny głos/planista: `run/install-brain-macos.sh` pobiera zależności i modele
   na nowym komputerze. `run/brain.sh` uruchamia ten moduł. Modele AI nie są w Git.
5. Przed zmianami uruchomić testy. Próby fizycznego robota pozostają do wykonania.

## Najważniejsze zadania do zamknięcia

Mamy tylko Raspberry Pi. Zakupy są planowane w Botlandzie. Akumulator i mały
głośnik wymagają nowego doboru w tym sklepie. Napędy szyi i ogona, mocowania,
podparcia, zabezpieczenia i wiązki wymagają kompletnego projektu oraz prób.

CAD FreeCAD, projekt nogi OpenSCAD oraz ROS/Gazebo nie są jeszcze jedną
zweryfikowaną konstrukcją. Nie przenosić bezpośrednio kątów symulacji do serw.
PDF opisuje stan koncepcji i warunki dalszej pracy, nie zatwierdzenie do produkcji.

## Sprawdzenie przed przekazaniem

12.09.2026: 641 testów pytest zakończonych powodzeniem na istniejącym
środowisku Python projektu. Nie wykonano prób fizycznego robota.
