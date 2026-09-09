# Części — stan uzgodnienia technicznego

To lista do zamknięcia specyfikacji, **nie gotowy koszyk**. Podane ilości dotyczą
architektury projektu; nie potwierdzają posiadania części ani kompletności mocowań.
Ceny ze starego PDF są historyczne i nie są aktualnym kosztorysem.

| Element | Ilość | Wariant i ustalenie | Co blokuje zamknięcie |
|---|---:|---|---|
| Raspberry Pi 4B | 1 | W dokumentacji zapisany jako posiadany | Potwierdzenie RAM, chłodzenia, złączy i stanu egzemplarza |
| Napędy nóg | 12 | **Waveshare ST3215, wersja 6–12,6 V** | Zweryfikować rzeczywiste orczyki, osie, mocowania i obciążenie całego podwozia |
| Adapter magistrali | 1 | Waveshare Bus Servo Adapter (A), SKU 25514 | Montaż, kabel USB i wiązka D/G bez prądu silników przez adapter |
| Kamera | 1 | Raspberry Pi Camera Module 3 **NoIR Wide** | Mocowanie, droga CSI, pole widzenia bez zasłonięcia i przetestowane okno optyczne |
| Mikrofony | 1 | ReSpeaker Lite, sam moduł w trybie USB | Rewizja płytki, pełny CAD ze złączami, otwory akustyczne; obwiednia PCB 35 × 86 mm |
| IMU | 1 | Adafruit BNO085, produkt 4754 | Mocowanie do sztywnej ramy, orientacja osi i działający interfejs na docelowym Pi |
| ToF | 1 | Pololu VL53L5CX, produkt 3417 jako konkretny wariant projektowy | Uchwyt, osłona optyczna, kalibracja i zweryfikowana biblioteka |
| Dotyk | 1 | TTP223; wariant Grove pozostaje do potwierdzenia | Nie kupować równocześnie MPR121 na podstawie starego CAD-u; elektroda musi reagować przez skorupę |
| Audio | 1 | MAX98357A; proponowany konkretny moduł Adafruit 3006 | Złącza, ustawienia I2S i limit głośności dla dobranego głośnika |
| Głośnik | 1 | Propozycja zastępująca duży model: **Adafruit 3968**, 4 Ω, Ø40 × 20 mm, 27,3 g | Obwiednia mieści się w 10 sprawdzonych parach; zaprojektować uchwyt, otwór dźwiękowy i drogę przewodu |
| Napędy głowy | 2 | Wybór po budżecie masy i przełożeniu | „Mikroserwo” nie jest specyfikacją zakupową; brak momentu ciągłego, rysunku i mocowania |
| Napęd ogona | do ustalenia | Robocza koncepcja: 2 napędy / 4 cięgna dla dwóch kierunków gięcia | To założenie do prototypu; nie udowodniono odtworzenia wszystkich krzywych v3 dwoma napędami |
| Sterownik PWM | 1, jeśli napędy PWM | PCA9685; dokładna płytka do wyboru | Brak gabarytów w CAD; sprawdzić dostępność OE i rozdział VCC/V+ |
| Pakiet | 1 + opcjonalny zapas | Kandydat: Gens ace GEA223S60X6SGT, 3S 2200 mAh 60C, XT60; 90 × 43 × 19 mm wg producenta | Taca próbna i statyczne sprawdzenie w v5; potwierdzić SKU/złącze, przewody, realne pasowanie i mocowanie |
| Ładowarka | 1 | Balansująca, zgodna z konkretnym pakietem 3S | Dokładny model i autentyczność; nazwa „B6AC” sama nie identyfikuje urządzenia |
| Przetwornica Pi | 1 | Pololu D24V90F5, produkt 2866 | Pomiar napięcia na Pi pod obciążeniem i temperatury; „9 A” nie gwarantuje 9 A w zamkniętej obudowie |
| Przetwornica napędów AUX | 1 | Napięcie i prąd po wyborze 4 napędów, jeżeli ten układ zostanie przyjęty | Dawne 5 V / 3 A nie ma obecnie uzasadnienia |
| Zasilanie audio | 1 gałąź | 5 V dla MAX98357A | Nie łączyć z gałęzią ustawioną na 6 V; zasady USB zasilania ReSpeaker sprawdzić osobno |
| Wyłącznik, dystrybucja, bezpieczniki | komplet | Układ wg `ZASILANIE_I_WIAZKI.md` | Charakterystyki DC, przekroje, koordynacja zabezpieczeń i fizyczne gabaryty |
| Złącza nóg | 4 pary XT30U + wiązki sygnałowe | Zgodnie z wcześniejszym ADR | Dokładna mapa pinów, prąd i długość każdej gałęzi |
| Pomiar pakietu i odcięcie | 1 układ | Nadzór energii niezależny od samego odczytu napięcia serwa | Brak modelu, progów wg pakietu, histerezy i kontrolowanego wyłączenia |
| IR 850 nm | opcjonalnie 1 | Moduł i sterownik prądu jeszcze nieustalone | Ciepło, optyka, zasilanie; nie zamawiać go jako „dowolnej diody 3 W” |
| Rama i elementy nóg | wg rozpisania źródłowego CAD | Wykonanie adaptacji pod ST3215 | Materiały, tolerancje, ilości łożysk/śrub i pasowania niezamknięte |
| Skorupa, łapy, przeguby | komplet | Czarne części; materiał wg funkcji | Brak finalnych STL, orientacji druku, tolerancji i mocowań |

## Uściślenia na podstawie źródeł producentów

1. ST3215 występuje także w wariancie **7,4 V**. Nie wolno traktować go jako
   zamiennika wersji 6–12,6 V zasilanej z 3S. Dane wersji 12 V: moment utyku
   30 kg·cm i prąd utyku 2,7 A; to nie jest znamionowy moment pracy ciągłej.
   [Waveshare](https://www.waveshare.com/product/modules/st3215-servo.htm).
2. Adapter ma limit 5 A i wymiary 42 × 33 mm. Steruje magistralą, nie całą
   dystrybucją prądową. [Specyfikacja](https://docs.waveshare.com/Bus_Servo_Adapter_A),
   [FAQ](https://docs.waveshare.com/Bus_Servo_Adapter_A/FAQ).
3. NoIR Wide ma głębokość 12,4 mm, standardowa Camera Module 3 11,5 mm.
   [Raspberry Pi](https://www.raspberrypi.com/documentation/accessories/camera.html).
4. PCB ReSpeaker Lite ma 35 × 86 mm. Nie zakładamy, że AEC zadziała z osobnym
   torem MAX98357A bez sprawdzenia referencji odtwarzanego dźwięku w danym firmware.
   [Seeed](https://wiki.seeedstudio.com/reSpeaker_usb_v3/).
5. BNO085 ma udokumentowane uwagi o I2C na Raspberry Pi. Trzeba uruchomić go
   w docelowej konfiguracji, zanim zamkniemy wiązkę.
   [Adafruit](https://learn.adafruit.com/adafruit-9-dof-orientation-imu-fusion-breakout-bno085/python-circuitpython).
6. MAX98357A pracuje z zasilaniem 2,5–5,5 V. Głośnik o znamionowej mocy 5 W
   nie oznacza, że ten wzmacniacz odda mu 5 W.
   [Karta układu](https://cdn-shop.adafruit.com/product-files/3006/MAX98357A-MAX98357B.pdf),
   [moduł Adafruit](https://www.adafruit.com/product/3006).
7. Pololu podaje ograniczenie prądu przez warunki cieplne. Dobór pod Pi 5 nie
   kończy się na odczytaniu „9 A” z nazwy.
   [Pololu](https://www.pololu.com/product/2866).

## Kandydat do porównania, nie pozycja zwolniona do zakupu

Hitec D85MG ma gabaryt korpusu 29 × 13 × 30 mm; istnieje dokumentacja rysunkowa
oraz dane pracy. Materiały producenta różnią się m.in. podanym prądem utyku
(1,4 A w karcie Hitec CS vs 2,15 A na stronie detalicznej). Przed zamówieniem
należy ustalić rewizję i zgodną kartę konkretnego produktu. Nie zatwierdzono go
jeszcze do szyi ani ogona. Nawet 4 × 1,4 A przekracza stare założenie 3 A AUX.
[Hitec CS](https://www.hiteccs.com/actuators/product-details/D85MG),
[karta](https://www.hiteccs.com/public/uploads/data_sheet/HRC_D85MG_Specsheetv2.2_1026-1729814615.pdf),
[strona detaliczna](https://hitecrcd.com/d85mg-micro-32-bit-metal-gear-servo/).

Głośnik: [aktualne dane Adafruit 3968](https://www.adafruit.com/product/3968).
Producent opisuje zmianę konstrukcji od 2024 r. i moc 5 W; rzeczywista moc
z MAX98357A pozostanie ograniczona przez wzmacniacz. Model CAD używa pełnego
pudełka 40 × 40 × 20 mm, nie szczegółowego kosza głośnika.
