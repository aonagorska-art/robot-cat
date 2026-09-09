"""Rebuild the Polish project guide with explicit purchase/production status."""
from pathlib import Path
from xml.sax.saxutils import escape
import json
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle, Image, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'output/pdf/Robot_kot_v6_dokumentacja_zakupow_i_montazu.pdf'
OUT.parent.mkdir(parents=True,exist_ok=True)
(ROOT/'tmp/pdfs').mkdir(parents=True,exist_ok=True)
pdfmetrics.registerFont(TTFont('Arial','/System/Library/Fonts/Supplemental/Arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialB','/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='ArialB',italic='Arial',boldItalic='ArialB')
W,H=A4; M=44; CW=W-2*M
INK=colors.HexColor('#24323d'); ACC=colors.HexColor('#247386'); MUT=colors.HexColor('#60717c'); LIGHT=colors.HexColor('#edf3f5'); AMBER=colors.HexColor('#8c5624')
styles={
 'body':ParagraphStyle('body',fontName='Arial',fontSize=10.3,leading=14.4,textColor=INK,spaceAfter=8),
 'small':ParagraphStyle('small',fontName='Arial',fontSize=8.7,leading=11.6,textColor=MUT,spaceAfter=6),
 'cell':ParagraphStyle('cell',fontName='Arial',fontSize=9,leading=12,textColor=INK),
 'headcell':ParagraphStyle('headcell',fontName='ArialB',fontSize=9,leading=12,textColor=colors.white),
 'h2':ParagraphStyle('h2',fontName='ArialB',fontSize=13,leading=17,textColor=ACC,spaceAfter=7),
 'title':ParagraphStyle('title',fontName='ArialB',fontSize=25,leading=30,textColor=INK),
}
# Use simple hyphens; embedded Arial supports Polish diacritics and technical symbols.
def clean(s):return str(s).replace('—','-').replace('–','-').replace('\u2011','-')
def P(s,style='body'):return Paragraph(clean(s),styles[style])
def T(headers,rows,widths):
 data=[[P(h,'headcell') for h in headers]]+[[P(x,'cell') for x in row] for row in rows]
 t=Table(data,colWidths=[CW*w for w in widths],hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),ACC),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,LIGHT]),('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor('#cbd8dd'))]))
 return t
pages=[]
def page(title,kicker='DOKUMENTACJA PROJEKTU'):
 items=[];pages.append((title,kicker,items));return items

def photo(items,path,height,caption):
 from PIL import Image as PILImage
 path=ROOT/path
 with PILImage.open(path) as im:iw,ih=im.size
 width=min(CW,height*iw/ih);height=width*ih/iw
 img=Image(str(path),width=width,height=height);img.hAlign='CENTER';items.extend([img,P(caption,'small')])
def h(items,title,text):items.extend([P(title,'h2'),P(text)])
def steps(items,rows):
 for i,(title,text) in enumerate(rows,1):items.append(P('<b>%d. %s</b><br/>%s'%(i,title,text)))

# 1
p=page('Robot-kot','REWIZJA 6B | BOTLAND | 9 WRZEŚNIA 2026')
p.append(P('Wygląd, specyfikacja i zakupy w Botlandzie','h2'))
photo(p,'hardware/cat-graphite-v6/kot-grafit-v6.png',340,'Aktualny wygląd: grafitowa wersja v6. To wizualizacja CAD, nie zdjęcie zbudowanego robota.')
p.append(P('<b>Mamy tylko Raspberry Pi.</b> Pozostałe części będą kupowane albo wykonywane. Dokument zbiera dotychczasową pracę i określa, co trzeba jeszcze rozwiązać.'))
p.append(T(['Status dokumentu','Jak z niego korzystać'],[['Projekt w opracowaniu','Lista służy do identyfikacji wariantów i przygotowania zakupów. <b>Nie jest zatwierdzonym koszykiem całego robota.</b>'],['Montaż warunkowy','Kolejność montażu podano wraz z warunkami rozpoczęcia. Brakujących rysunków mocowań, doboru napędów i wiązek nie wolno zastępować domysłami.']],[.30,.70]))
p.append(P('Podstawa: CAD v1-v6, przegląd techniczny v4, próbki pasowania v5 i repozytorium syskaseb/robot-cat. Nie złożono żadnych zamówień.','small'))

# 2
p=page('Co jest gotowe, a co otwarte','01 | ZAKRES I CZYTANIE DOKUMENTU')
p.append(T(['Oznaczenie','Znaczenie w tabelach zakupowych'],[['MAMY','Potwierdzone posiadanie; nie kupować ponownie.'],['MODEL','Konkretny produkt lub kandydat wskazany. Nie oznacza potwierdzenia jego montażu, udźwigu ani kompletności instalacji.'],['PRÓBA','Pliki lub osprzęt do próby pasowania; nie są finalnymi częściami robota.'],['OTWARTE','Brak pełnego doboru lub specyfikacji. Nie zamawiać na podstawie samej nazwy ogólnej.'],['OPCJA','Późniejsza rozbudowa, poza bazowym wyposażeniem.']],[.22,.78]))
h(p,'Wykonano','Model głowy i rozmieszczenia obwiedni elektroniki; większy grzbiet; wizualny ogon segmentowy; pięć zachowań w FreeCAD; grafitowe wykończenie; kontrolę wybranych kolizji; siedem próbnych części STL/STEP. Instalacja FreeCAD i lokalnego interfejsu MCP działała podczas prac.')
h(p,'Nie wykonano','Zatwierdzonych mocowań wszystkich części, kompletnego napędu ogona i szyi, pełnego projektu przewodów, ostatecznego doboru zabezpieczeń, modelu dynamiki zgodnego z CAD ani prób fizycznego robota. Animacja nie potwierdza żadnej z tych rzeczy.')
p.append(T(['Gdzie szukać','Strony'],[['Historia i specyfikacja; wnętrze','3-5'],['Lista części do zakupu i wykonania','6-8'],['Druk, ogon i mocowania','9-12'],['Zasilanie, wiązki i montaż','13-15'],['Odbiór oraz źródła i pliki','16-18']],[.78,.22]))
p.append(P('<b>Decyzja przed płatnością:</b> sprawdzić dokładne SKU i napięcie, komplet akcesoriów, aktualną rewizję produktu, wymiary oraz status montażu. Nie przenosić cen ani twierdzeń o udźwigu ze starszych PDF do nowego projektu.'))

# 3
p=page('Jak powstawał kot','02 | WYKONANE ZMIANY KROK PO KROKU')
steps(p,[('Ustalenie bazy','Pobrano repozytoria aonagorska-art i syskaseb; do dalszych prac przyjęto bazę syskaseb. Istniejące pliki zachowano.'),('FreeCAD i model ruchu','Zainstalowano FreeCAD oraz lokalny most MCP. Model podwozia WAVEGO z adaptacją pod ST3215 otrzymał hierarchię ruchu nóg.'),('Wersja v1','Dodano głowę, skorupę grzbietu oraz umowne obwiednie komputera, pakietu, przetwornic i czujników.'),('Wersja v2','Powiększono i zaokrąglono grzbiet. Dodano ogon z obrotem i uniesieniem oraz panel pięciu czynności.'),('Wersja v3','Głowę powiększono liniowo o 25%, nadano czarne wykończenie i zastąpiono wizualny ogon 12 segmentami.'),('Przegląd v4','Porównano model z planem zakupowym. Poprawiono obwiednię kamery Wide i ReSpeaker. Wybrano mniejszy głośnik; ujawniono brak montażu PCA9685 oraz rozbieżność CAD/ROS.'),('Próby v5','Wybrano kandydata na pakiet, przygotowano tacę i trzy pary próbnych przegubów. Sprawdzono bryły i eksporty STL/STEP.'),('Wygląd v6','Rozjaśniono powierzchnie do grafitu; oczy i przeguby pozostały ciemniejsze. Nie zamieniono próbnych przegubów w zatwierdzony mechanizm ogona.')])
p.append(P('Każda kolejna rewizja rozwija poprzednią. Historyczne wizualizacje pokazują zmiany wyglądu, nie kolejne zbudowane prototypy.','small'))

# 4
p=page('Specyfikacja aktualnej koncepcji','03 | WYMIARY I FUNKCJE')
p.append(T(['Parametr','Stan projektu'],[['Podwozie i nogi','Adaptacja CAD WAVEGO; 12 planowanych ST3215. To nie jest gotowy sklepowy WAVEGO Pro z SC09. [S1; baza CAD]'],['Komputer','Raspberry Pi posiadane przez zespół; wcześniejsze ustalenia wskazują Pi 4B. Wariant RAM i chłodzenie do potwierdzenia. Pi 5 + AI HAT+ to późniejsza opcja.'],['Grzbiet','Obwiednia pokrywy ok. 238,0 × 112,8 × 81,3 mm. Są to wymiary pokrywy, nie całego robota. Ścianka modelowana przez pomniejszenie przekrojów o 1,6 mm; nie ma stałej grubości normalnej.'],['Głowa','Skala 1,25 względem v1. Rozdzielone przednia i tylna skorupa, pysk, uszy i oprawy oczu. Dwie osie ruchu w podglądzie.'],['Ogon wizualny','12 członów; 15 mm między środkami kolejnych przegubów, łącznie 180 mm. Rzeczywisty mechanizm pozostaje do opracowania.'],['Pakiet-kandydat','3S 2200 mAh 60C, GEA223S60X6SGT; ok. 90 × 43 × 19 mm, 158 g w zapisanym modelu v5. Nie znaleziono tej oferty w Botlandzie; zakup pakietu pozostaje otwarty. [S9]'],['Taca próbna','98 × 51 × 7,2 mm; wnętrze 94 × 47 mm; dno 2,2 mm; rezerwa 3 mm na warstwę ochronną.'],['Niepotwierdzone parametry','Masa kompletnego robota, udźwig, prędkość, czas pracy, temperatury, hałas i trwałość. Nie podajemy ich jako gotowej specyfikacji użytkowej.']],[.25,.75]))
h(p,'Pięć zachowań w podglądzie','Spacer: łagodne kołysanie; odpoczynek: spokojniejszy ogon; zaciekawienie: uniesienie; zabawa: szybszy ruch; sen: ogon niżej i prawie nieruchomy. Wybór w FreeCAD nie steruje jeszcze fizycznymi napędami ani głosowym planistą.')

# 5
p=page('Co znajduje się wewnątrz','04 | ROZMIESZCZENIE PODZESPOŁÓW')
photo(p,'hardware/cat-graphite-v6/kot-v6-wnetrze-pdf.png',285,'V6 z przezroczystą skorupą. Kolory rozróżniają obwiednie; nie przedstawiają materiałów ani gotowych płytek z mocowaniami.')
p.append(T(['Miejsce / kolor','Rola i ograniczenie'],[['Środek / zielony','Raspberry Pi; nad nim zapas na późniejsze chłodzenie i AI HAT+. Zapas nie dowodzi możliwości podłączenia wszystkich wtyków.'],['Tył / niebieski i bursztynowy','Przetwornice oraz rezerwa dystrybucji zasilania. W dużym bloku nie ma jeszcze rozrysowanych bezpieczników, zacisków i mostków.'],['Przód / fiolet i turkus','Adapter magistrali oraz mniejszy głośnik. Czujniki IMU i dotyku są w pobliżu. Potrzebne są uchwyty oraz otwór dźwiękowy.'],['Głowa / róż i zieleń','ReSpeaker Lite i kamera; także ToF oraz umowne miejsce napędu pochylenia. Wysokość obwiedni ReSpeaker 12 mm jest założeniem.'],['Dół / pod komputerem','Pakiet na tacy; na tym ujęciu zasłonięty przez podwozie. Wtyk XT60 i przewód balansera nie są częścią obwiedni pakietu.']],[.30,.70]))
p.append(P('<b>PCA9685 nie jest rozmieszczony.</b> Jego umowny blok pozostaje w ukrytej grupie UnplacedParts. Ukrycie go na wizualizacji nie rozwiązuje miejsca montażu.'))

# 6
p=page('Lista części: komputer i elektronika','05 | IDENTYFIKACJA ZAKUPOWA')
p.append(P('Ilości dotyczą planowanego robota. MODEL oznacza wybór produktu, a nie zgodę na zakup kompletu bez zamknięcia wskazanych zależności. Polskie karty Botlandu i statusy zakupowe są na stronach 17-18. MODEL nie oznacza dostępności w magazynie.','small'))
p.append(T(['Ilość / status','Produkt','Rola / co sprawdzić'],[['1 / MAMY','Raspberry Pi, plan: 4B','Nie kupować ponownie. Sprawdzić model, RAM, chłodzenie i stan karty systemowej.'],['1 / MODEL','Bus Servo Adapter (A)<br/>Waveshare 25514<br/>WSR-24907 [S3]','USB - magistrala serw. Dobrać kabel, uchwyt i wiązkę. Prąd nóg poza adapterem. Wcześniejszy limit 5 A wymaga potwierdzenia dla zakupionej rewizji.'],['1 / MODEL','Camera Module 3 NoIR Wide<br/>RPI-22481 [S4]','Dokładnie Wide i NoIR. Gabaryt 25 × 24 × 12,4 mm. Mocowanie, pole widzenia i droga CSI otwarte.'],['1 / MODEL','ReSpeaker Lite USB<br/>SEE-25652 [S5]','Sam moduł, właściwy firmware USB. PCB 35 × 86 mm; złącza i wysokość trzeba uwzględnić z pełnego CAD.'],['1 / MODEL','Adafruit BNO085 4754<br/>ADA-22113 [S6]','IMU na sztywnej ramie. Sprawdzić interfejs na konkretnym Pi i orientację osi.'],['1 / MODEL','Pololu VL53L5CX 3417<br/>PLL-21487 [S7]','ToF do pomiaru odległości. Zweryfikować bibliotekę, uchwyt i osłonę optyczną.'],['1 / OTWARTE','Grove TTP223-B<br/>SEE-04431 [S12]','Płytka 20 × 20 mm; dopasować uchwyt, złącze i czułość przez skorupę. MPR121 nie kupować dodatkowo.'],['1 / OTWARTE','MAX98357A, SparkFun DEV-14809<br/>SPF-13062 [S8]','Kandydat zamiast Adafruit 3006. Inna płytka: sprawdzić wymiary, piny i uchwyt. Zasilanie 5 V; oczekiwanie na dostawę.'],['1 / OTWARTE','Mały głośnik: dobór w Botlandzie [S10]','Nie znaleziono Adafruit 3968 z CAD. Duży Waveshare 14595 nie jest zamiennikiem pasującym do modelu. Potrzebny nowy dobór.'],['1 / OTWARTE','Karta microSD i przewody USB/CSI','Pojemność 64 GB z wcześniejszego planu jest założeniem. Wybrać produkt i długości przewodów po trasowaniu.']],[.16,.37,.47]))
p.append(P('Osobny MAX98357A i ReSpeaker wymagają sprawdzenia toru odtwarzania oraz referencji do redukcji echa. Nie zakładamy, że AEC zadziała automatycznie z niezależnym wyjściem audio.','small'))

# 7
p=page('Lista części: napędy i energia','06 | WARIANTY KRYTYCZNE')
p.append(T(['Ilość / status','Produkt lub grupa','Warunek zamknięcia'],[['12 / MODEL','Waveshare 22414 ST3215<br/>WSR-21963 [S1]','Wersja 7,4 V nie pasuje do zasilania 3S. Udźwig, moment ciągły, orczyki i pasowanie podwozia wymagają weryfikacji.'],['2 / OTWARTE','Napędy głowy: yaw i pitch','Brak zatwierdzonego modelu, mocowania i podparcia. Dobór po masie kompletnej głowy, przełożeniu i warunkach cieplnych.'],['roboczo 2 / OTWARTE','Napędy ogona','Koncepcja dwóch kierunków gięcia i czterech cięgien. Liczba oraz typ napędów nie są ostateczne.'],['1 / OTWARTE','PCA9685 Adafruit 815<br/>ADA-02447 [S13]','Kandydat tylko dla napędów PWM. PCB 62,5 × 25,4 × 3 mm bez złącz; blok CAD nie odpowiada produktowi. Brak dostawy.'],['1 / OTWARTE','Pakiet 3S: dobór w Botlandzie [S9]','Gens ace z CAD: brak znalezionej oferty. Nie zamawiać innego 2200 mAh bez korekty tacy, masy, złączy i parametrów zasilania.'],['1 / OTWARTE','Ładowarka balansująca 3S','Konkretny model, zasilacz, przewody i zgodność z pakietem. Nazwa B6AC nie wystarcza do identyfikacji.'],['1 / MODEL','Pololu D24V90F5, 2866<br/>PLL-02580 [S11]','5 V dla Pi. Weryfikacja napięcia przy komputerze i chłodzenia pod obciążeniem; zaciski ARK wymagają lutowania.'],['1 / OTWARTE','Przetwornica napędów AUX','Napięcie po wyborze serw. Stare założenie 5 V / 3 A nie jest zatwierdzone dla obecnej liczby napędów.'],['1 gałąź / OTWARTE','5 V audio','Nie zasilać MAX98357A z gałęzi ustawionej na 6 V. Zaprojektować zabezpieczenie i wspólną masę.']],[.17,.36,.47]))
p.append(P('Dodatkowy pakiet na wymianę jest opcją, nie drugim pakietem łączonym równolegle. Przy wyborze ładowarki trzeba uwzględnić zarówno wtyk główny, jak i złącze balansujące.'))

# 8
p=page('Lista części: instalacja i mechanika','07 | POZYCJE, KTÓRYCH NIE WOLNO POMINĄĆ')
p.append(T(['Ilość / status','Pozycja','Co musi znaleźć się w zamówieniu'],[['komplet / OTWARTE','Dystrybucja zasilania','Rozłącznik główny DC, odcięcie napędów, oprawki i wkładki bezpieczników, rozdzielacz, mostki, osłony zacisków, mocowania. Parametry 30 A / 10 A ze starego planu wymagają sprawdzenia.'],['4 pary / MODEL','XT30U dla nóg','Kompatybilne połówki, odciążenie i izolacja; cztery wiązki sygnałowe oraz indywidualne odnogi zasilania serw osobno.'],['komplet / OTWARTE','Wiązki i materiały elektryczne','Kable o dobranych przekrojach, przewody serw właściwego typu, XT60, tulejki, konektory, termokurczki, uchwyty i oznaczniki. Długości jeszcze nieustalone.'],['1 układ / OTWARTE','Nadzór pakietu i odcięcie','Pomiar, progi wg danych pakietu, histereza i kontrolowane zakończenie pracy Pi. Brak zatwierdzonego modułu.'],['wg rysunków / OTWARTE','Rama, nogi i łożyskowania','Rozpisanie części źródłowego CAD, materiałów, osi, łożysk i orczyków. Nie kupować gotowego WAVEGO Pro jako domniemanego zestawu pasujących części.'],['wg rysunków / OTWARTE','Śruby, nakrętki, wkładki, dystanse','Pełny wykaz rozmiarów i ilości po zamknięciu stosów montażowych. Brak podstaw do zamówienia wszystkich śrub jako M2 lub M3 jednej długości.'],['7 części / PRÓBA','Zestaw pasowania v5','Trzy widełki, trzy języki i taca. Osobne STL/STEP gotowe do próby, nie produkcji całego robota.'],['komplet / OTWARTE','Skorupa, osłony nóg, łapy','Finalne pliki, materiał, orientacja druku, pasowania i mocowania. Nie wszystkie widoczne bryły nadają się do montażu po wydruku.']],[.17,.32,.51]))
p.append(P('<b>Narzędzia, jeżeli ich nie ma:</b> suwmiarka, multimetr, zasilacz z ograniczeniem prądu, dopasowane wkrętaki, lutownica z wentylacją stanowiska, ściągacz izolacji, zaciskarka do wybranych końcówek, źródło gorącego powietrza i stojak pod robota.'))
p.append(P('<b>Opcje późniejsze:</b> Pi 5 + AI HAT+ 13 TOPS, aktywne chłodzenie i inny kabel CSI; IR 850 nm dopiero z dobranym sterownikiem oraz analizą cieplną i optyczną. Nie wliczono ich jako wyposażenia bazowego.'))

# 9
p=page('Co drukujemy teraz','08 | SIEDEM PRÓBEK PASOWANIA')
photo(p,'hardware/fit-parts-v5/probki-v5.png',230,'Próbki v5: trzy pary widełki-język oraz taca. Nie są to finalne człony napędzanego ogona.')
p.append(T(['Pliki STL, po 1 szt.','Luz na stronę / otwór','Zastosowanie'],[['Fork_20 + Tongue_20','0,20 / 2,20 mm','Para A'],['Fork_30 + Tongue_30','0,30 / 2,30 mm','Para B'],['Fork_40 + Tongue_40','0,40 / 2,40 mm','Para C'],['BatteryTrayFit','98 × 51 × 7,2 mm','Pasowanie pakietu i pasów']],[.45,.31,.24]))
p.append(P('<b>Ustawienia startowe:</b> PETG, dysza 0,4 mm, warstwa 0,2 mm, cztery obrysy, bez skalowania modeli. Temperatury i chłodzenie według filamentu. To propozycja do próby, nie zatwierdzona technologia części nośnej.'))
p.append(P('Drukować w orientacji eksportu; z=0 to spód. Poziome otwory osi obejrzeć w slicerze. Szczeliny tacy mają mosty 20 mm, które mogą wymagać podpór. Oznaczyć pary markerem. Każde rozwiercenie i kompensację skurczu wpisać do protokołu.'))
p.append(P('Wszystkie siedem STL ma zamkniętą siatkę. Objętość brył CAD całego zestawu wynosi ok. 19,55 cm³; zużycie i czas druku wyznacza slicer. Dostępne są też osobne pliki STEP.'))

# 10
p=page('Ogon: od próbki do mechanizmu','09 | KONSTRUKCJA, RUCH I RETENCJA')
h(p,'Próba ręczna','Użyć osi o zmierzonej średnicy ok. 2 mm. Gładki sworzeń lepiej sprawdza otwór niż gwint. Do wstępnego złożenia można użyć śruby M2 × 16, dwóch podkładek M2 i nakrętki samohamownej M2, po sprawdzeniu długości dla kupionych elementów. To osprzęt próby; nakrętka nie może zacisnąć widełek na języku. Bez serwa.')
steps(p,[('Zmierzyć po wydruku','Otwór, szczelinę widełek i grubość języka; zanotować obróbkę i średnicę osi.'),('Sprawdzić ruch','Ręcznie od -60° do +60°, bez rozpychania części i przełamywania oporu. Wybrać najmniejszy luz, który nie powoduje klinowania.'),('Obejrzeć zużycie','Po kilkudziesięciu ruchach sprawdzić pęknięcia, opiłki, opór i luz. Wynik zapisać przed powieleniem przegubów.')])
h(p,'Co doprojektować po próbie','Połączenie kolejnych członów, retencję osi, ograniczniki, prowadnice i zaczepy cięgien, regulację napięcia, osłony szczelin oraz moduł nasady mocowany do ramy. W próbkach tych elementów nie ma. Docelowe śruby i łożyskowanie trzeba dobrać oddzielnie.')
h(p,'Jak ma działać napęd','Kierunek roboczy: bierne człony i dwie pary przeciwległych cięgien. Dwa napędy nie ustawiają niezależnie 12 kątów. Rzeczywisty kształt zależy od sztywności, tarcia, luzów i obciążenia; trzeba zmierzyć zależność skoku od krzywizny na krótkim module.')
p.append(P('Wstępne przybliżenie dla gięcia w jednej płaszczyźnie: różnica długości pary cięgien ΔL ≈ 2rθ, gdzie θ jest w radianach. Dobór bębna wymaga równocześnie skoku i siły; moment ≈ siła cięgna × promień bębna. To model obliczeniowy do rozwoju, nie gotowy dobór serwa.'))
p.append(P('<b>Wynik CAD:</b> 75 pozycji próbnych par bez przecięcia brył. Nie badano tarcia, trwałości ani siły napędu.'))

# 11
p=page('Głowa i szyja: mocowania i napędy','10 | CO MUSI POWSTAĆ PRZED MONTAŻEM')
p.append(T(['Interfejs','Wymagane rozwiązanie'],[['Szyja - rama','Nośny wspornik, pozycjonowanie, dostępne śruby i podparcie obrotu. Cienka skorupa grzbietu nie ma być elementem przenoszącym cały moment.'],['Pitch głowy','Jarzmo podparte po obu stronach, zgodny orczyk, podpora/łożysko i ograniczniki. Sama obwiednia serwa w głowie nie stanowi mocowania.'],['Podział czaszki','Kołnierz, kołki/cechy ustalające, wkładki lub nakrętki i dostęp do śrub. Przewody nie mogą wejść między krawędzie zamknięcia.'],['Kamera i ToF','Osobne uchwyty z zachowaniem osi optycznej, miejsca wtyku i dostępu do demontażu. Sprawdzić winietowanie i zakłócenia ToF po dodaniu okna.'],['Mikrofony','Uchwyt uwzględniający złącza; otwory akustyczne i ograniczenie przenoszenia drgań. Wysokość 12 mm w CAD to rezerwa, nie pełny model produktu.'],['Przewody szyi','Odciążenie po obu stronach ruchu, pętla CSI i USB, ograniczony skręt. Minimalne promienie gięcia według konkretnych przewodów.']],[.26,.74]))
h(p,'Dlaczego napęd wymaga nowego doboru','Skorupa głowy i dekoracje v3 mają ok. 132 g przy referencyjnej gęstości 1,24 g/cm³. Stary URDF przyjmował 80 g dla całej głowy. Od samych skorup wynika ok. 0,0485 N·m momentu statycznego względem modelowej osi pitch. Brakuje elektroniki, mocowań, kabli, tarcia i przyspieszeń; to nie jest wymagany moment nominalny serwa.')
p.append(P('Należy zważyć komplet, określić środek ciężkości i zakres ruchu, dobrać przełożenie oraz napęd według pracy ciągłej i szczytowej, a następnie zmierzyć temperaturę. Hitec D85MG był tylko kandydatem porównawczym; nie zatwierdzono go do zamówienia.'))

# 12
p=page('Korpus, akumulator i nogi','11 | DOPRACOWANIE MONTAŻU')
steps(p,[('Pokrywa grzbietu','Zaprojektować kołnierz, punkty ustalające i demontowalne zamknięcie. Zachować dostęp do pakietu, zabezpieczeń i złączy oraz drogę przepływu powietrza.'),('Tacka komputera','Istniejący rozstaw otworów referencyjnych to 58 × 49 mm. Dobrać dystanse i śruby do rzeczywistej płytki, złączy i radiatora; zamknąć osobno połączenie tacki z ramą.'),('Taca baterii','Taca v5 dotyczy wcześniejszego Gens ace, nie nowego pakietu z Botlandu. Ma 2 mm luzu wokół nominalnego pakietu i miejsce na warstwę ochronną 3 mm. Zacząć od nieprzewodzącego klocka 90 × 43 × 19 mm. Dwie pary szczelin są pod pasy 20 mm.'),('Zabezpieczenie pakietu','Usunąć zadziory, oddzielić pakiet miękką warstwą i prowadzić pasy bez zgniatania. Zaprojektować mocowanie tacy do ramy, odciążenie wtyku i drogę wyjęcia. Przewody i balanser nie mieszczą się automatycznie w obwiedni baterii.'),('Płytki, głośnik, zabezpieczenia','Każdy element otrzymuje osobne mocowanie i odłączane złącze. Dla głośnika potrzebne są uchwyt i droga dźwięku. Dla dystrybucji - rzeczywiste zaciski i osłony zamiast zbiorczego bloku.'),('Osłony nóg i łapy','Projektować krótsze osłony z przerwami przy stawach. Sprawdzić pełny dopuszczony ruch wraz z wiązkami. Nakładki łap muszą być utrzymywane mechanicznie i sprawdzone na docelowej podłodze.')])
p.append(P('<b>Każdy rysunek wykonawczy musi zawierać:</b> ID i rewizję, ilość, materiał, tolerancje, orientację wykonania, punkty mocowania, dokładne śruby i ich długości, dostęp narzędzia, STEP i osobny STL. Długości śrub wynikają ze stosu części oraz dozwolonego zagłębienia w serwie.'))
p.append(P('Kolor grafitowy jest ustaleniem wyglądu. Nie oznacza, że ramę, łożyskowanie, elastyczne łapy i osłony należy wykonać z jednego filamentu.'))

# 13
p=page('Zasilanie: połączenia funkcjonalne','12 | SCHEMAT DO DALSZEGO USZCZEGÓŁOWIENIA')
p.append(T(['Droga energii / sygnału','Przeznaczenie'],[['Pakiet 3S - bezpiecznik główny - rozłącznik DC','Wejście energii; bezpiecznik blisko pakietu. Dokładne modele i parametry ochrony otwarte.'],['Dystrybucja - DC/DC 5 V - Raspberry Pi','Oddzielna gałąź logiki; podłączenie Pi i spadki napięcia do sprawdzenia na konkretnym komputerze.'],['Dystrybucja - odcięcie napędów - 4 gałęzie nóg','Zasilanie trzech serw na nogę przez indywidualne odnogi. Zasilanie nóg poza torem mocy adaptera i przewodami sygnałowymi.'],['Za odcięciem napędów - DC/DC AUX - szyja i ogon','Napięcie i prąd po wyborze napędów; stan domyślny po rozruchu bez niezamierzonego ruchu.'],['Zabezpieczona gałąź 5 V - MAX98357A - głośnik','Zasilanie audio. Głośnik między wyjściami mostkowymi wzmacniacza; żadnego wyjścia głośnika nie łączyć z masą.'],['Pi USB - adapter - D serw; wspólna masa','Komendy i telemetria. Powrót prądu silników prowadzi wiązka mocy, nie cienka masa sygnałowa komputera.']],[.49,.51]))
h(p,'Wartości, które trzeba przeliczyć','Suma katalogowych prądów utyku to 8,1 A dla trzech ST3215 i 32,4 A dla dwunastu. Nie jest to pobór chodu ani dobór bezpiecznika. Dawne 30 A główne, 10 A na nogę i AUX 3 A nie są zatwierdzone. Zabezpieczenie musi pasować do przewodu, złącza, prądu DC i charakterystyki obciążenia. [S1]')
p.append(P('Nie łączyć równolegle wyjść przetwornic. Osobne gałęzie nie oznaczają izolacji galwanicznej. Sprawdzić zasilanie wsteczne przez USB/sygnały. MAX98357A dopuszcza 2,5-5,5 V; nie podawać mu 6 V. [S8]'))
p.append(P('Odcięcie napędów może spowodować opadnięcie robota - pierwszy rozruch na stojaku. Normalne wyłączenie powinno najpierw zakończyć pracę Pi; wyłącznik główny odcina całość.'))

# 14
p=page('Wiązki: lista do wykonania','13 | ZŁĄCZA, TRASY I ODCIĄŻENIE')
p.append(P('Nie ma jeszcze kompletnej mapy pinów, przekrojów i długości. Poniższa tabela jest rejestrem wymaganych wiązek, a nie instrukcją łączenia przewodów według kolorów.'))
p.append(T(['ID','Połączenie','Dane do zamknięcia'],[['H01','Pakiet - ochrona - rozłącznik','Polaryzacja, DC, przekrój, długość, mocowanie i osłony.'],['H02-H05','Dystrybucja - cztery nogi','4 pary XT30U, odnogi do serw, D/G, numery ID, przejścia przez stawy.'],['H06','DC/DC - Pi','Wtyk, sposób zasilenia, napięcie na Pi przy obciążeniu i odciążenie kabla.'],['H07','Pi - adapter','USB, miejsce wypięcia, długość i mocowanie.'],['H08','Pi - kamera','CSI dla konkretnego Pi; pętla szyi i promień gięcia.'],['H09','Pi - ReSpeaker','USB, pętla ruchu głowy, zasilanie i brak backfeed.'],['H10','AUX - szyja / ogon','Pinout i napięcie serw, prąd szczytowy, odcięcie i długości.'],['H11','Pi - czujniki / PWM','Piny BCM i fizyczne, poziomy logiki, adresy, stan OE po rozruchu.'],['H12','Wzmacniacz - głośnik','Złącze, wyjście mostkowe, odsunięcie od mikrofonów i IMU.']],[.15,.33,.52]))
h(p,'Wykonanie krok po kroku','Najpierw ustalić mocowania i pełny zakres ruchu. Następnie wyznaczyć trasy, serwisowe pętle oraz mocowania, zmierzyć długości i dobrać przewody do obciążenia. Zrobić rysunek obu końców z numerami pinów i oznaczeniami. Dopiero wtedy ciąć i wykonywać wiązkę.')
p.append(P('Pod zaciski stosować pasujące tulejki lub końcówki; linek pod śrubą nie pobielać cyną. Lutowane rozgałęzienia odciążyć i zaizolować. Nie lutować przy podłączonym pakiecie. Po wykonaniu sprawdzić ciągłość, polaryzację i brak zwarć przed podaniem energii.'))

# 15
p=page('Kolejność składania robota','14 | PROCEDURA WARUNKOWA')
p.append(P('<b>Tę procedurę można wykonać dopiero po dostarczeniu brakujących rysunków i doborów.</b> Nie podano fikcyjnych momentów dokręcania, głębokości śrub ani kalibracji serw.'))
steps(p,[('Odbiór części','Porównać SKU, napięcia, wymiary i wyposażenie z dokumentacją; zachować karty produktów. Wydrukować i zmierzyć próbki v5.'),('Jedna noga na stanowisku','Zweryfikować serwo, orczyki, podpory i śruby. Składać według zatwierdzonych rysunków. Ustalić zera, znaki oraz ograniczenia ruchu przy małej energii, bez obciążania robotem.'),('Rama i cztery nogi','Powielić sprawdzony montaż; sprawdzić dostęp narzędzi, pełny ruch i prowadzenie kabli. Dodać stojak/podwieszenie przed testami napędów.'),('Moduły elektroniki','Zamocować tackę Pi, dystrybucję i płytki. Uruchomić interfejsy oddzielnie na stole; dopiero potem połączyć je w robocie.'),('Szyja i głowa','Zmontować nośne jarzmo i podparcia, uchwyty czujników oraz pętle kabli. Zważyć całość, sprawdzić zakres i temperaturę napędu.'),('Ogon','Najpierw krótki moduł z prowadnicami i cięgnami; po pomiarze dopiero pełny ogon. Zweryfikować retencję, ograniczniki i możliwość serwisu.'),('Wiązki i ochrona','Wykonać zatwierdzone wiązki H01-H12. Bez pakietu sprawdzić instalację miernikiem; potem testować gałęzie z ograniczeniem prądu i sprawdzić odcięcie ruchu.'),('Rozruch i skorupa','Najpierw robot podwieszony, potem stanie i pojedynczy krok. Zamknąć skorupę po pozytywnych pomiarach, po czym powtórzyć testy temperatur, audio, kamery, dotyku i ruchu.')])
p.append(P('<b>Brakuje sterowania sprzętowego zgodnego z tym CAD.</b> Obecne ros2_control wskazuje GazeboSimSystem; nie podłączać realnych serw do kątów ze starej symulacji bez dopasowania geometrii, kalibracji i ograniczeń.'))

# 16
p=page('Kontrole i protokół odbioru','15 | DOWÓD ZAMIAST SAMEGO PODGLĄDU')
p.append(T(['Wykonana kontrola','Wynik i ograniczenie'],[['Obwiednie kamery / mikrofonów v4','Wybrane pary bez przecięć; brak pełnego modelu złączy i mocowań.'],['Głośnik v4','10 sprawdzonych par bez przecięcia obwiedni; bez uchwytu, otworu i kabla.'],['Pakiet i taca v5','Bez przecięć z widocznymi bryłami w pozycji statycznej; brak trasy kabli i mocowania tacy.'],['Próbki przegubów','75 pozycji CAD bez przecięć; 7 zamkniętych STL. Próba fizyczna nie została wykonana.'],['Ruch ogona','Testy długości członów i zakresów przechodzą. To kinematyka wizualna, nie model sił i cięgien.']],[.32,.68]))
h(p,'Co zanotować w próbach fizycznych','Drukarka, filament i ustawienia; średnica osi; wymiary otworu, języka i widełek; wybrany luz; klinowanie i zużycie. Następnie masa kompletnej głowy oraz robota, środek ciężkości, napięcie przy Pi, prądy szczytowe i temperatury po ustalonym czasie pracy.')
p.append(T(['Etap','Warunek przejścia dalej'],[['Mechanika','Brak kolizji, luzów zagrażających retencji i naprężeń przewodów w pełnym dozwolonym zakresie.'],['Zasilanie','Brak resetów i undervoltage; temperatura i prąd w granicach dobranych części; poprawne odcięcie oraz brak backfeed.'],['Sterowanie','Zera, znaki, limity i zachowanie po utracie łączności zweryfikowane; brak niezamierzonego ruchu przy rozruchu.'],['Skorupa','Ponowne testy po zamknięciu: chłodzenie, pole widzenia, ToF, mikrofony, dotyk, dostęp serwisowy.']],[.24,.76]))
p.append(P('<b>Warunek zamówienia kompletu wykonawczego:</b> każda część ma SKU lub rysunek z rewizją, wszystkie mocowania i wiązki są określone, dobór napędów obejmuje rzeczywiste obciążenie, a próby pasowania mają zapisany wynik. Tego warunku obecny projekt jeszcze nie spełnia.'))

# 17
p=page('Polskie źródła: Botland','16 | KARTY PRODUKTÓW I INDEKSY SKLEPOWE')
p.append(P('Wszystkie odnośniki zakupowe prowadzą do polskich kart Botlandu. Numery S zachowano dla porównania rewizji; S2 usunięto, bo gotowego WAVEGO nie kupujemy. Sprawdzenie: 9.09.2026.','small'))
SOURCES=[('S1', 'ST3215 Waveshare 22414 | WSR-21963', 'https://botland.com.pl/serwa-praca-ciagla-360/21963-30kg-serial-bus-servo-serwomechanizm-z-enkoderem-magnetycznym-360-stopni-waveshare-22414.html'), ('S3', 'Bus Servo Adapter (A), 25514 | WSR-24907', 'https://botland.com.pl/sterowniki-serw/24907-bus-servo-adapter-a-sterownik-do-serwomechanizmow-magistrali-szeregowej-serii-stsc-uart-waveshare-25514-5904422385736.html'), ('S4', 'Kamera v3 NoIR Wide | RPI-22481', 'https://botland.com.pl/kamery-do-raspberry-pi/22481-raspberry-pi-noir-camera-hd-v3-12mpx-szerokokatna-oryginalna-kamera-do-raspberry-pi-5056561800899.html'), ('S5', 'ReSpeaker Lite USB | SEE-25652', 'https://botland.com.pl/raspberry-pi-karty-dzwiekowe-i-hifiberry/25652-respeaker-lite-usb-2-mic-array-modul-z-2-mikrofonami-ai-raspberry-piarduinoesp-seeedstudio-107990273-5904422385903.html'), ('S6', 'BNO085 Adafruit 4754 | ADA-22113', 'https://botland.com.pl/czujniki-9dof-imu/22113-bno085-9-dof-imu-fusion-breakout-3-osiowy-akcelerometr-zyroskop-i-magnetometr-adafruit-4754.html'), ('S7', 'VL53L5CX Pololu 3417 | PLL-21487', 'https://botland.com.pl/czujniki-time-of-flight/21487-vl53l5cx-time-of-flight-czujnik-odleglosci-8x8-i2c-400cm-pololu-3417.html'), ('S8', 'MAX98357A SparkFun DEV-14809 | SPF-13062 | kandydat', 'https://botland.com.pl/odtwarzacze-mp3-wav-ogg-midi/13062-max98357a-dekoder-stereo-dac-i2s-sparkfun-dev-14809-5903351249676.html'), ('S11', 'D24V90F5 Pololu 2866 | PLL-02580', 'https://botland.com.pl/przetwornice-step-down/2580-d24v90f5-przetwornica-step-down-5v-9a-pololu-2866-5904422372118.html'), ('S12', 'Grove TTP223-B | SEE-04431 | dopasować montaż', 'https://botland.com.pl/grove-przyciski-klawisze-i-joysticki/4431-grove-przycisk-dotykowy-ttp223-b-5903351247016.html'), ('S13', 'PCA9685 Adafruit 815 | ADA-02447 | kandydat', 'https://botland.com.pl/sterowniki-serw/2447-pca9685-sterownik-serw-16-kanalowy-12-bitowy-pwm-i2c-adafruit-815-5904422353865.html')]
for sid,title,url in SOURCES:p.append(P(f'<b>[{sid}]</b> <link href="{escape(url)}" color="#247386">{escape(title)}</link>'))
h(p,'Dostępność a dopasowanie','W sprawdzonych kartach ST3215, ReSpeaker, BNO085, przetwornica i Grove miały status dostępności. ToF ma kartę i ofertę, lecz odczyt dostępności był niejednoznaczny. Sprawdzić potrzebną liczbę sztuk w koszyku; niczego nie zarezerwowano.')
p.append(P('Kamera NoIR Wide i PCA9685: brak zaplanowanej dostawy. Adapter: zapowiedź ok. 9.10.2026; SparkFun MAX98357A: ok. 2.10.2026. Terminy są deklaracjami sklepu i mogą się zmienić. Nie podmieniono tych produktów na podobne bez sprawdzenia zgodności.','small'))
p.append(P('Rysunki, wyniki kontroli CAD i obliczenia w tym PDF są opracowaniem projektu. Polska karta sklepu służy identyfikacji produktu; nie zastępuje brakującego rysunku mocowania ani zatwierdzonej mapy pinów.','small'))

# 18
p=page('Braki zakupowe i pliki','17 | BOTLAND: CO WYMAGA DALSZEGO DOBORU')
h(p,'[S9] Akumulator - brak dopasowanej oferty','Nie znaleziono GEA223S60X6SGT w Botlandzie. Taca i kontrola kolizji v5 dotyczą tylko zapisanej obwiedni 90 × 43 × 19 mm. Znaleziony Dualsky 2200 mAh 50C NAS-12876 jest wycofany, ma 108 × 35 × 23,5 mm i nie jest zamiennikiem do tej tacy.')
p.append(P('<link href="https://botland.com.pl/produkty-wycofane/12876-li-pol-dualsky-2200mah-50c-111v-pack-6941047118119.html" color="#247386">[S9] Botland: Dualsky NAS-12876 - porównanie, nie zakup</link>','small'))
h(p,'[S10] Głośnik - potrzebny nowy dobór','Nie znaleziono oferty Adafruit 3968. Botland ma większy Waveshare 14595: 8 Ω, 100 × 45 × 21 mm, zestaw 2 szt. Nie odpowiada obwiedni małego głośnika z CAD; nie wraca automatycznie do koszyka. Wymaga nowego rozmieszczenia, uchwytu i kontroli audio.')
p.append(P('<link href="https://botland.com.pl/glosniki-analogowe/16399-glosnik-5w-8-100x45x21mm-2szt-waveshare-14595-5904422378158.html" color="#247386">[S10] Botland: Waveshare 14595 - porównanie gabarytów</link>','small'))
p.append(T(['Folder w repozytorium','Zawartość'],[['hardware/cat-graphite-v6','Aktualny model Kot_v6_GRAFIT.FCStd, grafitowy podgląd i skrót Otworz kota grafitowego.command.'],['hardware/fit-parts-v5','Probki_do_druku_v5.zip: 7 STL i 7 STEP, model próbek, instrukcja oraz protokół WYNIK_PROBY.md.'],['hardware/preproduction-v4','Przegląd, lista części, wymagania mechaniki i wiązek, obliczenia oraz raporty kontroli.'],['tools/freecad','Generatory rewizji, moduły zachowań i testy; umożliwiają odtworzenie pracy.']],[.39,.61]))
p.append(P('Model otwiera skrót w hardware/cat-graphite-v6. Zapis w FreeCAD nie aktualizuje automatycznie kopii w repozytorium. Dokumenty historyczne nie są aktualną listą zakupów. Przed montażem nadal potrzebne są rysunki mocowań, dobór napędów i zabezpieczeń oraz kompletne wiązki.','small'))

class GuideCanvas(canvas.Canvas):
 pass
c=GuideCanvas(str(OUT),pagesize=A4,pageCompression=1)
c.setTitle('Robot-kot v6B - zakupy w Botlandzie i dokumentacja projektu')
c.setAuthor('Projekt Robot-kot / opracowanie Codex')
c.setSubject('Wizualizacje CAD, specyfikacja, lista części i warunkowy plan montażu; projekt w opracowaniu')
layout=[]
for num,(title,kicker,items) in enumerate(pages,1):
 c.setFillColor(ACC);c.rect(M,H-40,34,3,fill=1,stroke=0)
 c.setFont('ArialB',8.3);c.drawString(M,H-58,clean(kicker))
 titlep=P(title,'title');_,ht=titlep.wrap(CW,80);titlep.drawOn(c,M,H-76-ht);y=H-90-ht
 c.bookmarkPage('page'+str(num));c.addOutlineEntry(clean(title),'page'+str(num),0)
 for item in items:
  w,hgt=item.wrap(CW,700)
  if y-hgt<57:raise RuntimeError(f'Page {num} overflow at {type(item).__name__}: bottom={y-hgt:.1f}')
  x=M+(CW-w)/2 if isinstance(item,Image) else M
  item.drawOn(c,x,y-hgt);y-=hgt+8
 c.setStrokeColor(colors.HexColor('#cbd8dd'));c.line(M,44,W-M,44)
 c.setFillColor(MUT);c.setFont('Arial',7.2)
 c.drawString(M,31,'ROBOT-KOT | Projekt w opracowaniu - dokumentacja wykonawcza niezamknięta')
 c.drawRightString(W-M,31,f'{num} / {len(pages)}')
 layout.append({'page':num,'title':title,'bottom_content_y':round(y,2)})
 c.showPage()
c.save()
(ROOT/'tmp/pdfs/layout.json').write_text(json.dumps(layout,ensure_ascii=False,indent=2))
print('Created',OUT,'pages',len(pages))
