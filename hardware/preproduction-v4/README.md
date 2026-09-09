> Archiwum projektu. Aktualne zakupy w Botlandzie i status konstrukcji: [PDF v6B](../../output/pdf/Robot_kot_v6_dokumentacja_zakupow_i_montazu.pdf).
> Podgląd uruchamiaj według [instrukcji v6](../cat-graphite-v6/README.md); stare skróty lokalne nie są dołączone.

# Robot-kot: przegląd przed zamówieniem części

**Rewizja 4, 9 września 2026. Status: projekt NIE jest jeszcze zwolniony do zakupu kompletnego zestawu ani produkcji.**

Wersje 1–3 są koncepcjami wyglądu i ruchu. Ten pakiet usuwa wykryte niezgodności
oraz oddziela potwierdzone dane od brakujących rozwiązań. Nie zastępuje rysunków
wykonawczych, prototypu montażowego ani testu obciążenia.

## Stan posiadania

Potwierdzenie użytkowniczki: mamy tylko Raspberry Pi (w dotychczasowej
dokumentacji: Pi 4B). Wszystkie pozostałe elementy dobieramy do zakupu lub
wykonania; nie zakładamy posiadania podwozia, napędów ani akumulatora.

## Co zostało wykonane

- Porównano CAD z planem zakupowym, montażem, raportem napędów i kodem ROS.
- Zmierzono bryły v3 i zapisano inwentarz w `audit-v3-objects.json`.
- Poprawiono obwiednię Camera Module 3 **NoIR Wide** na 12,4 × 25 × 24 mm.
- Zastąpiono umowną płytkę mikrofonów obwiednią ReSpeaker Lite **35 × 86 mm**;
  wysokość 12 mm pozostaje rezerwą, a nie potwierdzonym wymiarem urządzenia.
- Zmieniono opis dotyku z MPR121 na planowany TTP223; konkretna wersja płytki
  wciąż wymaga wyboru. To nie jest gotowy model montażowy czujnika.
- Pokazano poza robotem rzeczywisty gabaryt głośnika z planu 100 × 45 × 21 mm.
  Poprzedni walec Ø30 × 12 mm nie dowodził jego zmieszczenia.
- Dobrano do dalszego projektu mniejszy głośnik Adafruit 3968 (Ø40 × 20 mm)
  i sprawdzono jego zachowawczą obwiednię w korpusie: bez przecięć w 10
  sprawdzonych parach. Uchwyt, przewody i otwór akustyczny pozostają do wykonania.
- Ujawniono brak modelu i miejsca montażowego sterownika PCA9685.
- Utworzono obliczenia kontrolne masy głowy, prądów napędu i energii akumulatora.
- Zapisano tabelę części, architekturę zasilania, wymagania montażowe i plan testów.

**Model `Kot_v4_PRZEGLAD_TECHNICZNY.FCStd` jest rewizją do przeglądu.**
Pomarańczowy sterownik obok kota nie jest zamontowany. Duży historyczny głośnik
jest ukryty jako wariant odrzucony. Blok PCA9685 jest wyłącznie
umowną rezerwą 60 × 40 × 15 mm. Brak kolizji w kilku sprawdzonych parach nie
oznacza, że cała elektronika jest rozmieszczona i gotowa do montażu.

## Najważniejsze ustalenia

| Obszar | Wynik | Konsekwencja |
|---|---|---|
| Podwozie | CAD to adaptacja WAVEGO z zespołami nazwanymi ST3215; gotowy WAVEGO Pro ma SC09 | Nie zamawiać gotowego WAVEGO jako domniemanego zestawu części do tej adaptacji |
| Symulacja | ROS ma korpus 300 mm, człony 110 mm i jeden staw ogona; CAD ma inną geometrię i ogon segmentowy | Nie przenosić bezpośrednio kątów, momentów ani wyniku chodu na sprzęt |
| Głowa | Skorupa z ozdobami: 132,0 g przy referencyjnej gęstości 1,24 g/cm³, bez elektroniki i mocowań; stary URDF: 80 g całej głowy | Potrzebny nowy budżet masy, środek ciężkości i dobór szyi |
| Ogon | 12 animowanych członów; brak retencji przegubów, prowadnic i napędu cięgnowego | Same bryły nie tworzą działającego mechanizmu |
| Zasilanie | 12 × 2,7 A = 32,4 A sumy prądów utyku samych nóg | 30 A z wcześniejszego planu nie jest zatwierdzonym doborem zabezpieczenia |
| Sterowanie | W tej bazie kodu ros2_control wskazuje GazeboSimSystem | Brakuje potwierdzonego sterownika sprzętowego, kalibracji i ograniczeń dla tego CAD-u |
| Produkcja | Brak zamkniętej listy śrub, łożysk, wkładek, wiązek oraz pasowań | Nie ma jeszcze kompletnego pakietu STL/STEP do wykonania całego robota |

132 g jest **masą referencyjną z objętości CAD**, nie pomiarem wydruku PETG.
Obliczenia pochodzą z v3; v4 lokalnie poprawia otwór kamery, nie stanowi nowego
zatwierdzonego bilansu masy. Szczegóły: `calculations.json` i `engineering_checks.py`.

## Dokumenty robocze

- `CZESCI.md`: konkretne warianty i niezamknięte pozycje.
- `ZASILANIE_I_WIAZKI.md`: połączenia funkcjonalne i brakujące dane instalacji.
- `MECHANIKA_I_TESTY.md`: projekt przegubów, mocowań i odbiór etapami.
- `validation-v4.json`: ograniczony zakres kontroli geometrii rewizji v4.

Nie złożono zamówień, nie wysłano plików do wykonawcy ani nie uruchomiono
fizycznych napędów. Zachowano poprzednie modele i raporty historyczne.

Kolejność odtwarzania CAD: `Cat_Preproduction_v4.FCMacro` na v3, następnie
`Cat_Speaker_v4.FCMacro` na utworzonej v4. Raport bazowy `validation-v4.json`
opisuje stan przed zmianą głośnika; jej wynik zapisuje `speaker-check-v4.json`.

## Następna rewizja

Potwierdzono posiadanie tylko Raspberry Pi. [Pakiet prób v5](../fit-parts-v5/README.md)
zawiera trzy pary przegubów, tacę pod konkretny pakiet i osobne STL/STEP.
Nie zmienia to statusu całego robota: projekt wykonawczy pozostaje niezamknięty.
