# Mechanika i odbiór

## Baza, której nie wolno pomylić z produktem sklepowym

Źródło lokalne: `hardware/wavego/source/WAVEGO_PRO_BETA_v3.step`.
Zespół CAD zawiera 12 grup `RobotCat_ST3215_*`. Ich zbiorcze obwiednie,
zapisane w `audit-v3-servo-groups.json`, zależą od orientacji i dołączonych
części; **nie są pomiarem samego korpusu serwa ani dowodem pasowania śrub**.
Fabryczny WAVEGO Pro używa SC09, więc nie jest automatycznie kompletem
pasujących części do naszej adaptacji.
[Waveshare WAVEGO Pro](https://www.waveshare.com/wavego-pro.htm).

Model ROS ma inną bazę geometryczną, inne masy i tylko jeden staw ogona.
Fakt, że FreeCAD odtwarza chód wizualnie, nie dowodzi stabilności ani poprawnej
kinematyki zamkniętych mechanizmów. Aktualizacja URDF wymaga wyznaczenia osi,
przełożeń, mas i tensorów bezwładności rzeczywistych członów. Samo wpisanie
nowej masy głowy do starego URDF nie rozwiązuje tej różnicy.

## Głowa

Zachować większy kształt i czarne wykończenie, ale zamknąć następujące interfejsy:

- nośna szyja i jarzmo pochylenia; podparcie obustronne zamiast obciążania
  wyłącznie wału mikroserwa;
- konkretny napęd, orczyk i mocowanie, łożysko/podpora oraz ograniczniki;
- przednia i tylna część czaszki z kołnierzem, pozycjonowaniem i dostępnymi śrubami;
- osobne uchwyty kamery, ToF i mikrofonów; wkręt nie może wchodzić w elektronikę;
- taśma CSI i kabel USB prowadzone przez szyję z odciążeniem i pętlą ruchu;
- otwory akustyczne i oddzielenie mikrofonów od drgań napędu;
- test winietowania kamery oraz odbić/crosstalk ToF po dodaniu osłon.

Obwiednia kamery nie opisuje dokładnie osi obiektywu ani wtyku. Czarne „soczewki”
z v3 są elementami wizualizacji, nie określonym materiałem optycznym do zakupu.
Pierścienie, uszy i pysk zawierają miejsca do odchudzenia; nie należy robić
kolejnego skalowania całej czaszki wraz ze ścianką jako metody optymalizacji.

Z obliczeń dla v3: skorupa i dekoracje 132,0 g przy 1,24 g/cm³, środek objętości
x=192,42 mm. Względem przyjętej osi pitch x=155 mm daje to ok. **0,0485 N·m**
statycznego momentu od samych tych części. To dolna składowa obciążenia, bez
PCB, kabli, mocowań, tarcia i przyspieszenia. Nie jest podstawą do kupienia
serwa 0,05 N·m. W doborze rozdzielić moment ciągły, szczytowy i moment utyku.

## Segmentowy ogon

Kształt 12 członów może pozostać celem wizualnym. Obecne kulki nie mają gniazd,
a tulejki nie mają mocowań, więc wydruk i nawleczenie tych brył nie wystarczy.
Proponowana architektura do opracowania to:

1. Segmenty bierne z połączeniami o zdefiniowanej osi lub elastycznością,
   mechaniczną retencją i ogranicznikami; końcówka lekka i podatna.
2. Cztery cięgna w prowadnicach, dwie przeciwległe pary, oraz napędy w korpusie.
3. Regulacja napięcia wstępnego i wymienialne cięgna bez rozklejania ogona.
4. Odłączany moduł nasady przykręcony do ramy, nie do cienkiej pokrywy.
5. Mechaniczne ograniczenie siły/ugięcia i osłonięcie miejsc przycinania.

**Dwa napędy nie wyznaczają niezależnie 12 kątów.** Kształt takiego ogona zależy
od sztywności, tarcia, napięcia cięgien i obciążenia. Najpierw potrzebny jest
krótki moduł próbny, pomiar zależności skok–krzywizna i dopiero model sterowania.
Nie można zamówić napędów na podstawie samej animacji `joint_points()`.

Przybliżenie do wstępnej analizy cięgien: różnica długości pary położonej
symetrycznie w odległości r od osi zgięcia wynosi ΔL ≈ 2rθ (θ w radianach).
Jest to model gięcia w jednej płaszczyźnie; nie uwzględnia dyskretnych przegubów,
prowadnic, tarcia, luzów ani sprzężenia obu kierunków. Promień bębna dobierać
łącznie z wymaganym skokiem i siłą; moment silnika ≈ siła cięgna × promień bębna.

## Grzbiet, rama, łapy

- Pokrywa musi mieć punkty pozycjonowania i demontowalne mocowania do ramy.
  Obecna większa skorupa nie ma jeszcze zatwierdzonego kołnierza i zamknięcia.
- Półka Pi ma referencyjny rozstaw otworów 58 × 49 mm. To nie zamyka jej
  połączenia z ramą, wysokości dystansów ani dostępu do portów.
- Pakiet: dopasowana taca, szeroki pasek, osłona ostrych krawędzi, odciążenie
  wtyku, możliwość wyjęcia i miejsce na przewody. Nie ściskać pakietu śrubami.
- Osłony nóg mają być krótsze od członów i mieć przerwy przy stawach. Ich
  dopuszczalny obrys wynika z pełnego ruchu, nie z jednego kadru animacji.
- Miękkie nakładki łap muszą być mechanicznie utrzymywane i przetestowane
  na docelowej podłodze. Nie zmieniać punktów podparcia bez aktualizacji modelu.
- Materiał dobierać do temperatury i funkcji. Czarne wykończenie nie uzasadnia
  wykonywania łożyskowań, przekładni i konstrukcji nośnej z tego samego tworzywa.

## Wymagany zapis dla każdej części wykonywanej

ID, rewizja, ilość, materiał, orientacja druku/obróbki, tolerancje, powierzchnie
pasowane, śruby i ich długości, dostęp narzędzia, sposób montażu, STEP i osobny
STL, kontrola szczelności/spójności. Długość śruby policzyć ze stosu rzeczywistych
części i dopuszczalnego zagłębienia gwintu; nie zgadywać głębokości serwa.

## Odbiór etapami — wynik pozostaje NIE WYKONANO do pomiaru

| Etap | Dowód potrzebny do zamknięcia |
|---|---|
| Pasowanie jednego napędu nogi | Oryginalny orczyk i czop pasują, wszystkie śruby dostępne, brak ocierania |
| Pełna noga na stojaku | Kalibracja ID/zera/znaku, ograniczniki, droga kabli i pełny ruch bez kolizji |
| Moduł szyi | Zważona kompletna głowa, pomiar utrzymania i ruchu bez przegrzewania, bez naprężeń CSI |
| Krótki ogon próbny | Retencja, opory, zakresy, zużycie i relacja skoku napędu do krzywizny |
| Cały ogon | Brak kontaktu z nogami/korpusem we wszystkich dopuszczonych czynnościach |
| Elektronika na stole | Każdy interfejs działa; utrata komunikacji i odcięcie napędów sprawdzone |
| Cały robot podwieszony | Wszystkie napędy, zasilanie, kalibracja i zatrzymanie sprawdzone |
| Robot na podłodze | Stopniowo: podparcie, stanie, pojedynczy krok, chód; pomiar prądów i temperatur |
| Zamknięta skorupa | Ponowne pomiary temperatur, mikrofonów, kamery i dotyku; masa i środek ciężkości |

Z testów komputerowych wykonano kontrolę długości członów ogona, kilka próbek
kolizji oraz poprawność wybranych brył. Żaden z powyższych fizycznych etapów
nie został wykonany przez samą pracę w FreeCAD.
