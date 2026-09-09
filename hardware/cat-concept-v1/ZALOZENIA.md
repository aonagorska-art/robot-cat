# Kot — elektronika i głowa, koncepcja v1

Baza: syskaseb/robot-cat, commit 0f16a45 (8 września 2026).
Model WAVEGO ma własną geometrię: nie utożsamiamy go ze starszym pudełkiem
300 × 111 × 141 mm z modelu ROS. Osie i oryginalne części WAVEGO pozostają zachowane.

## Zakres

Pierwszy model rozmieszczenia, do wspólnej oceny. Płytki elektroniki są bryłami
obwiedni, nie dokładnymi modelami podzespołów. Nie jest to dokumentacja do
zamówienia wydruków ani potwierdzenie udźwigu. Otwory montażowe, długości śrub,
chłodzenie, przewody i moment serw szyi wymagają dalszego dopracowania.

## Lista przyjęta z projektu

Raspberry Pi 4B teraz; wymienna półka z rezerwą na Pi 5 + AI HAT+ i chłodzenie.
LiPo 3S 2200 mAh z miejscem na większy wariant (dokładny model do potwierdzenia).
12 ST3215 już w modelu. Bus Servo Adapter (A), Pololu D24V90F5,
osobna przetwornica dla mikroserw/audio, rozdzielacz i bezpieczniki według ADR-0001.
BNO085, Camera Module 3, VL53L5CX, MPR121, MAX98357A + głośnik.
Rezerwa na mikrofony, dwa serwa głowy i napęd ogona; konkretne modele nieustalone.

## Zweryfikowane gabaryty płytek

- Pi 5: 85 × 56 mm; [rysunek producenta](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf).
- Kamera 3 standard: 25 × 24 × 11,5 mm; [producent](https://www.raspberrypi.com/products/camera-module-3/).
- Bus Servo Adapter A: 42 × 33 mm; [Waveshare](https://www.waveshare.com/wiki/Bus_Servo_Adapter_%28A%29).
- D24V90F5: 40,64 × 20,32 × 7,62 mm bez opcjonalnych złączy; [Pololu](https://www.pololu.com/product/2866/specs).
- BNO085 Adafruit 4754: 25,6 × 22,7 × 4,6 mm; [Adafruit](https://www.adafruit.com/product/4754).
- VL53L5CX Pololu 3417: 12,7 × 17,78 × 2,54 mm bez goldpinów; [Pololu](https://www.pololu.com/product/3417/specs).

Pozostałe obwiednie i zapasy na kable są założeniami projektowymi.
Wymiary docelowo potwierdzamy pomiarem zakupionych części, w tym wysokości
komputera z radiatorem/HAT-em i przestrzeni potrzebnej do wypięcia wtyków.

## Układ funkcjonalny

Bateria centralnie i możliwie nisko; komputer na zdejmowanej półce nad nią.
Zasilanie i bezpieczniki dostępne po otwarciu grzbietu, poza ruchomymi nogami.
IMU sztywno na korpusie; kamera i ToF w głowie. Głośnik w korpusie,
żeby ograniczyć masę poruszaną przez szyję. Przewody głowy z luźną pętlą,
z ograniczeniem obrotu szyi — bez nieograniczonego skręcania taśmy kamery.
Głowa z rozdzielonym pyskiem, oczami i uszami oraz tylną pokrywą serwisową.
Jedna kamera zgodnie z aktualnym BOM-em; drugie oko może być dekoracyjne.

## Połączenie FreeCAD

Dodatek [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp),
lokalny serwer RPC 127.0.0.1:9875 i klient MCP zarejestrowany w Codex.
Nie wymaga konta w FreeCAD ani klucza API. Konfiguracja klienta według
[dokumentacji MCP](https://learn.chatgpt.com/docs/extend/mcp?surface=cli).
