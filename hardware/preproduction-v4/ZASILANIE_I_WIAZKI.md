# Zasilanie i wiązki — projekt funkcjonalny

Status: do zamknięcia po wyborze napędów AUX i pakietu. Ten schemat nie jest
rysunkiem przewodów do wykonania: numery pinów, przekroje, długości, modele
zabezpieczeń i złączy trzeba uzupełnić przed montażem.

```text
Pakiet LiPo 3S / XT60
  |
  +-- bezpiecznik główny blisko pakietu
  |
  +-- rozłącznik główny o potwierdzonej obciążalności DC
       |
       +-- zabezpieczona gałąź logiki --> DC/DC 5 V --> Raspberry Pi
       |                                           +-- USB --> Bus Servo Adapter A
       |                                           +-- USB --> ReSpeaker Lite
       |                                           +-- CSI --> kamera
       |                                           +-- interfejsy czujników/PWM/audio
       |
       +-- odłączanie energii napędów --> cztery zabezpieczone gałęzie nóg
       |                              +--> 3 serwa na nogę, zasilane oddzielnymi odnogami
       |                              +--> DC/DC AUX --> napędy szyi i ogona
       |
       +-- zabezpieczona gałąź 5 V audio --> MAX98357A --> głośnik

Adapter D --------------------------> magistrala D serw
Masy logiki, adaptera i napędów ------> wspólny punkt / zaprojektowana dystrybucja GND
Prąd powrotny silników --------------> wiązka mocy, nie cienka masa sygnałowa Pi
```

Odłączenie energii napędów może spowodować opadnięcie robota: pierwszy rozruch
na stojaku. Główny rozłącznik odłącza również komputer; normalne wyłączenie
powinno wcześniej zakończyć pracę systemu. Zatrzymanie programu nie zastępuje
fizycznego odcięcia energii ruchu. Logika może pozostać zasilona po odcięciu
napędów tylko wtedy, gdy nie występuje zasilanie wsteczne przez sygnały.

## Zamknięte zasady

- Nogi: wyłącznie ST3215 6–12,6 V dla planowanego 3S. Wariant 7,4 V odpada.
- Adapter A nie przenosi sumy prądów silników. D/V/G potwierdzić na płytce;
  samo oznaczenie kolorem przewodu nie jest wystarczające.
- Masa jest wspólna, ale osobne przetwornice nie oznaczają izolacji galwanicznej.
- Nie łączyć równolegle wyjść dwóch przetwornic 5 V. Sprawdzić też możliwość
  zasilania wstecznego przez USB przy dodatkowym zasileniu ReSpeaker.
- MAX98357A: gałąź 5 V; nie podawać 6 V. Wyjście głośnikowe jest mostkowe:
  głośnik między wyjściami wzmacniacza, żaden jego zacisk nie trafia do GND.
- PCA9685: oddzielić zasilanie logiki od toru zasilania serw zgodnie ze schematem
  konkretnej płytki. Sam układ PCA9685 nie jest stopniem mocy silników.
- Pi: dobrać przewód i sposób zasilania dla konkretnej wersji. Przy migracji
  do Pi 5 same ustawienie limitu prądu i duża przetwornica nie zapewniają
  poprawnego kabla ani negocjacji zasilania.
- IR: potrzebny dopasowany sterownik prądu i odprowadzenie ciepła. Nie podawać
  zasilania dużej diody bezpośrednio z GPIO. Czarne tworzywo nie jest z definicji
  przezroczyste dla kamery ani ToF.

## Dlaczego nie utrzymujemy bez sprawdzenia 30 A / 10 A / 3 A z planu

2,7 A × 3 = **8,1 A** to suma prądów utyku jednej nogi; 12 serw daje **32,4 A**.
Nie są to prądy normalnego chodu. Są punktem do analizy źródła energii, kabli,
złącz, zwarć i charakterystyk czasowo-prądowych. Bezpiecznik chroni przede
wszystkim przewód/instalację, nie gwarantuje ochrony uzwojenia serwa.

Dobrać kolejno: rzeczywiste obciążenie i rozruch, przewód oraz jego warunki
chłodzenia, złącza, zabezpieczenie o właściwej znamionowej zdolności wyłączania
DC. Nie zastępować automatycznie 30 A większym bezpiecznikiem. Gałąź 10 A nie
uzasadnia użycia cienkiego przewodu do pojedynczego serwa bez jego oceny.

AUX: w v1 zakładano trzy małe serwa, a obecny kierunek ma dwie osie głowy i dwa
napędy ogona. Potrzebne są sumy prądów czterech konkretnych napędów i odpowiedź
przetwornicy na skok obciążenia. Stare 5 V / 3 A pozostaje niezatwierdzone.

## Rejestr wiązek do opracowania

| ID | Od → do | Minimalny zakres końcowej dokumentacji |
|---|---|---|
| H01 | Pakiet → bezpiecznik → rozłącznik | SKU, polaryzacja, prąd DC, przekrój, długość, mocowanie |
| H02–H05 | Dystrybucja → cztery nogi | XT30U, trzy odnogi do serw, odrębny sygnał D/G, przypisanie ID |
| H06 | DC/DC Pi → komputer | Spadek napięcia, typ wtyku, zachowanie USB/PD i odciążenie kabla |
| H07 | Pi → adapter | Wtyki USB, miejsce wypięcia, długość bez naprężania |
| H08 | Pi → kamera | Wersja CSI dla Pi 4B / Pi 5, minimalny promień gięcia wg kabla i pętla szyi |
| H09 | Pi → ReSpeaker | Wersja USB, pętla ruchu głowy, odciążenie i brak zasilania wstecznego |
| H10 | AUX → napędy głowy/ogona | Napięcie, zabezpieczenie, prąd impulsowy, pinout, długości |
| H11 | Czujniki / PWM | Napięcia logiki, adresy i piny BCM oraz fizyczne, poziomy OE po rozruchu |
| H12 | Audio → głośnik | Impedancja, wyjście mostkowe, odsunięcie od IMU i mikrofonów |

Długości mierzyć po zaprojektowaniu prowadnic i pełnym ruchu. Nie wpisano
losowych długości ani przekrojów jako gotowych danych zakupowych.

## Kryteria pomiarów przed montażem końcowym

1. Ciągłość i polaryzacja bez baterii; brak zwarć i zasilania wstecznego.
2. Test każdej gałęzi z zasilacza z ograniczeniem prądu przed podłączeniem 3S.
3. Napięcie na samym Pi podczas jednoczesnego ruchu napędów; brak resetów
   i zgłoszeń undervoltage. Zanotować minimalne napięcie i temperatury.
4. Rejestr prądu ciągłego, szczytowego i czasu impulsów dla nogi, AUX i całości.
5. Sprawdzenie działania odcięcia ruchu i zachowania po utracie komunikacji.
6. Monitorowanie rozładowania wg danych wybranego pakietu, z histerezą i
   czasem na zakończenie pracy Pi. Nie opierać ochrony ogniw na samym odczycie
   napięcia jednego serwa; pomiar napięcia całego pakietu nie wykrywa nierównowagi ogniw.

Źródła: [Waveshare ST3215](https://www.waveshare.com/product/modules/st3215-servo.htm),
[Adapter A FAQ](https://docs.waveshare.com/Bus_Servo_Adapter_A/FAQ),
[Pololu D24V90F5](https://www.pololu.com/product/2866),
[MAX98357A](https://cdn-shop.adafruit.com/product-files/3006/MAX98357A-MAX98357B.pdf).
