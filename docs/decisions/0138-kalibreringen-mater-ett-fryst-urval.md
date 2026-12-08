---
status: accepted
date: 2026-12-03
decision-makers: projektägaren
consulted: AI-agenten
---

# Kalibreringen mäter ett fryst urval och läser bara det som syns, och väg H bekräftar inte en siffra före ett snedstreck och en bokstav

## Context and Problem Statement

Kalibreringen av väg H (K84,
[ADR-0105](0105-vag-h-kalibreras-mot-textlagersidor.md)) blev röd igen,
utan att koden den prövar hade ändrats: sex falska bekräftelser i
Dependabots PR #537 och fyra i PR #542
([#543](https://github.com/moggleif/kungsbackakommun/issues/543)).
Urvalet slumpas med ett fast frö ur poolen, och nattkörningen lägger till
dokument, så att varje körning mäter andra sidor. Samma sak hände i
[#484](https://github.com/moggleif/kungsbackakommun/issues/484)
([ADR-0116](0116-vag-h-och-ett-o-som-kan-vara-en-nolla.md)).

De tio falska bekräftelserna har sex orsaker. En sitter i väg H, en är en
fråga om vad som är rätt, och fyra är fel i kalibreringens facit:

1. **`l/s` läst som `1/s`.** I VA- och dagvattenutredningen för Tölö
   ängar syd, sida 14, står `Brandpostuttag l/s`. Båda motorerna läser
   `1/s`, och raden bekräftades med talet `1`. Regeln om en siffra
   intill en bokstav (`K1.` för `Kl.`) tog den inte, eftersom
   snedstrecket står emellan. Det är en verklig falsk bekräftelse.
2. **Tusentalens mellanslag.** I miljö- och hälsoskyddsnämndens
   handlingar 2026-10-08, sida 36, står `1 193` i en tabell. Båda
   motorerna läser `1193`. Värdet är detsamma, men facit hade två tal,
   `1` och `193`. Båda motorerna tappar mellanslaget i 5 av 271 rader
   med tusental i de två körningarna.
3. **Text utanför sidan.** Planprogrammen för Rya och Kläppa och
   planbeskrivningen för Hedeleden är PDF:er ur uppslag, där grannsidans
   sidnummer och rubrik står i textlagret till vänster eller höger om
   sidan (`x0` = −510 eller 1 096). I funktionsstödsnämndens kallelse
   2014-10-22, sida 21, står en `4` under sidans nederkant. De syns inte,
   men facit räknade dem som tal utanför raderna. Fem falska
   bekräftelser.
4. **Samma tecken på två rader.** I Kläppa, sida 9, går RapidOCR:s ruta
   för `500–800` in i raden ovanför, och tecknen i `400-500` har sin
   mittpunkt i båda rutorna. Facit blandade ihop raderna till
   `4 0 0 5 0050 0 8 0 0` och såg ett upphöjt tecken.
5. **Överstruken text.** I kulturnämndens protokoll 2021-08-26, sida 12,
   är signaturernas identiteter och klockslag överstrukna med en tjock
   svart penna. Textlagret har dem kvar under strecket, och facit räknade
   dem som tal som väg H missat.
6. **Text tryckt ovanpå text.** I gymnasie- och arbetsmarknadsnämndens
   handlingar 2018-03-14, sida 119, står sidnumret `3 (4)` tryckt ovanpå
   `mottagande` i en tabellcell. Båda motorerna läser cellens text och
   inte sidnumret, och facit räknade `3 4` som missat.

Mätningen ur poolen som gav det frysta urvalet hittade två orsaker till
i facit, på sidor som inte fanns i de tidigare körningarna:

* **Tecken som ritas ovanför sin ruta.** I byggnadsnämndens
  arbetsutskotts protokoll 2023-06-22, sidorna 7 och 33, räknar
  pdfplumber datumets ruta ur typsnittets mått till 73–83 punkter ned,
  medan siffrorna syns 67–77 punkter ned. Mittpunkten låg under
  RapidOCR:s ruta, och facit fick en tom rad och ett tal utanför raderna.
* **Svarta rutor över text.** I byggnadsnämndens arbetsutskotts
  kallelse 2017-04-28, sida 3, är fastighetsbeteckningarna dolda under
  svarta rutor, men står kvar i textlagret, som överstrykningen i 5.

Hur ska väg H och kalibreringen ändras så att de falska bekräftelserna
försvinner av rätt skäl, och så att kontrollen i en PR bara faller när
koden ändras?

## Decision Drivers

* Datat ska vara 100 % korrekt. En falsk bekräftelse är värre än tusen
  obekräftade tal (ADR-0105).
* Kalibreringens facit ska vara det som syns på sidan, så att ett rött
  arbetsflöde betyder ett fel i väg H.
* En kontroll som faller utan kodändring lär oss att bortse från den.
* Nya sorters sidor i poolen ska ändå prövas, eftersom det var så felet
  med `l/s` hittades.

## Considered Options

För `l/s`:

* A – En rad där en siffra står före ett snedstreck och en bokstav
  bekräftas aldrig
* B – Också en bokstav före ett snedstreck och en siffra

För tusentalen:

* C – Kalibreringen räknar en läsning utan tusentalens mellanslag som
  rätt
* D – Väg H bekräftar aldrig ett tal med fyra siffror eller fler som inte
  är ett årtal

För facit:

* E – Bara tecken som syns räknas: tecken utanför sidan och under ett
  enfärgat mörkt fält tas bort, ett tecken hör till den ruta vars mitt
  är närmast, och en rad med text tryckt ovanpå text har inget facit
* F – Sidor med sådana tecken tas ur urvalet

För urvalet:

* G – Ett fryst urval i varje PR, och ett nytt urval ur poolen en gång i
  månaden och för hand
* H – Som förut, ett nytt urval ur poolen i varje körning

## Decision Outcome

Valt: A, C, E och G.

**A.** `BOKSTAV_VID_SIFFRA` i `vag_h.py` tar också en siffra före ett
snedstreck och en bokstav (`1/s`, `5073/månad`), med samma orsak,
`bokstav-vid-siffra`. Regeln gäller både kalibreringen och
konverteringen. Poolens version höjs till 0.22.0, och bara dokument med
sidor som läses med OCR berörs (ADR-0107); omkonverteringen körs när
projektägaren släpper den.

**C.** `matning.varde` räknar en bekräftad rad som `ratt` när talen är
facits, eller facits med tusentalens mellanslag borttagna
(`facit.utan_tusental`: ett tal med en till tre siffror följt av grupper
om tre, `1 193` och `1 234 567`). Väg H ändras inte: poolen får `1193`
där sidan har `1 193`, och värdet är detsamma.

**E.** `kalibrering/facitsida.py` läser textlagret och avgör vilka tecken
som hör till en rad:

* Ett tecken utanför sidan räknas inte.
* Ett tecken räknas inte när minst hälften av pixelraderna i dess
  mittband, den mellersta hälften i höjdled, är enfärgat mörka i
  sidbilden: ingen pixel ljusare än 128 och högst 8 gråtoner mellan den
  ljusaste och den mörkaste. Pennan i kulturnämndens protokoll lämnar
  siffrornas nedre halva synlig på en av raderna, och ett tunt streck
  genom texten täcker för få rader för att räknas.
  En ljus ruta räknas, eftersom en upphöjd siffra kan stå ovanför sin
  ruta, och mörk text på en nästan lika mörk diagramstapel räknas,
  eftersom den syns i färg.
* Ett tecken eller ord hör till en rad när dess mitt i sidled ligger i
  radens ruta och minst en tredjedel av dess höjd ligger i rutan. Hör
  det till flera rutor hör det till den vars mitt är närmast i höjdled.
* En rad där två tecken är tryckta ovanpå varandra
  (`ordning.tacker`, samma prov som i
  [ADR-0038](0038-text-i-oordning-ger-obekraftade-tal.md)) har inget
  facit och räknas som `utan-facit`.

**G.** Kalibreringen skriver dokumenten som gav mätta sidor, med de
sidor som prövades, och de 80 som står närmast i tur som reserv i
`urval.csv`. Ett dokument som inte gick att hämta, eller vars sha256
ändrats, tas inte med, eftersom det bara skulle äta reserven. `--urval`
mäter ett sådant urval i stället för poolens. Ett grönt urval ur poolen
checkas in som `src/kommunhandlingar/kalibrering/urval.csv`, och
arbetsflödet mäter det i varje PR. Den första i varje månad, och för
hand med "poolen" vald, mäts ett nytt urval ur poolen med det fasta
fröet. Reserven gör att en PDF som Wayback Machine inte lämnar ut för
stunden ersätts av nästa, som förut. I mätningen som gav det första
frysta urvalet gick 137 av 256 dokument inte att hämta: 136 för att
`robots.txt` på kommunens webbplats svarade med en omdirigering (307).
Det frysta urvalet har därför bara dokument ur Wayback Machine bland de
mätta, och reserven är 80 dokument, nästan 200 sidor. (Redaktionell
rättelse 2026-12-08: här stod först tvärtom, att 307:an kom från Wayback
Machine och att de mätta kom från kommunens webbplats; se
[ADR-0139](0139-kakprovet-foljs-en-gang.md).)
Ett nytt fryst urval tas genom att `urval.csv` ur en grön månadskörning
checkas in (K115).

### Consequences

* Bra, eftersom `l/s` och liknande enheter efter ett tal inte längre
  bekräftas som en etta.
* Bra, eftersom kalibreringens facit nu är det som syns, och de fyra
  felen i facit inte längre fäller kontrollen.
* Bra, eftersom en Dependabot-PR bara kan falla på det den ändrar.
* Dåligt, eftersom regeln A tar bekräftelsen från en rad som
  `5073/månad`. I de två körningarna gäller det en rad, på en sida som
  redan var obekräftad.
* Dåligt, eftersom C gör att kalibreringen inte ser om två skilda tal,
  som `4` och `193` med ett mellanslag emellan, läses ihop till `4193`.
  Det strängare alternativet D skulle kosta en tredjedel av de
  bekräftade sidorna (40 av 115 i #537:s körning). C valdes enligt
  rekommendationen; projektägaren kan ändra till D i en egen ändring.
* Dåligt, eftersom väg H missar ett tal som är tryckt ovanpå annan text,
  och kalibreringen inte mäter det. På en skannad sida skulle sidnumret
  `3 (4)` försvinna lika tyst. Det har setts en gång på 600 sidor.
* Dåligt, eftersom ett tal under en vit ruta fortfarande räknas som
  synligt. Inget sådant fall har setts; kalibreringen visar om det
  händer.
* Neutralt, eftersom en ny sorts sida i poolen nu fäller månadskörningen
  i stället för en PR, och den som läser den röda körningen får rätta
  eller frysa om.
* Neutralt, eftersom E bara ändrar kalibreringen, inte poolen.
* Neutralt, eftersom facit nu mäter mot sidans CropBox, den del som
  renderas, i stället för MediaBox. Radernas rutor antar som förut att
  bilden börjar i sidans hörn; en PDF med förskjuten CropBox har inte
  setts i kalibreringen.

### Confirmation

`tests/test_vag_h.py` prövar att `Brandpostuttag 1/s` inte bekräftas och
att `Dnr KS/2018:235` gör det. `tests/test_synligt.py` prövar att ett
tecken under en tjock penna, också med nedre halvan synlig, och ett
utanför sidan inte räknas, och att ett tecken med bläck, ett genomstruket,
ett i ljus ruta och ett på en mörk stapel gör det.
`tests/test_kalibrering.py` prövar att ett tecken i två rutor hör till
den närmaste, att en rad med tecken ovanpå varandra saknar facit och att
`1193` är rätt mot `1 193`. `tests/test_kalibrering_kommando.py` prövar
att `urval.csv` skrivs med reserven och att `--urval` mäter det frysta
urvalet utan poolen. Kalibreringen i PR:en mäter det frysta urvalet, 300
sidor, och ska ha noll falska bekräftelser.

## Pros and Cons of the Options

### A – Siffra före snedstreck och bokstav

* Bra, eftersom den tar felet och kostar en rad i två körningar.

### B – Också bokstav före snedstreck och siffra

* Dåligt, eftersom diarienummer som `KS/2018:235` och `TE/2015:926` då
  aldrig bekräftas. De står på 93 rätt bekräftade rader i de två
  körningarna, och inget fel har setts i dem.

### C – Tusentalens mellanslag är form

* Bra, eftersom värdet är rätt och 262 av 266 rader med tusental i
  #537:s körning lästes rätt redan.
* Dåligt, eftersom två tal som läses ihop inte syns i mätningen.

### D – Inga långa tal utom årtal

* Bra, eftersom inget hopläst tal kan bekräftas.
* Dåligt, eftersom en tredjedel av de bekräftade sidorna blir
  obekräftade, också sidor med diarienummer och belopp som lästs rätt.

### E – Bara det som syns

* Bra, eftersom facit blir det som en läsare, och väg H, kan se.
* Dåligt, eftersom provet för överstruken text bygger på sidbilden i
  gråskala, och trösklar. I de åtta dokumenten med falska
  bekräftelser, 464 sidor, räknades förutom överstrykningarna bara sex
  bokstäver i en karta och en punkt bort, inga siffror.

### F – Ta bort sidorna ur urvalet

* Dåligt, eftersom sidornas övriga rader då inte prövas, och felet med
  `l/s` stod på en sådan sida.

### G – Fryst urval i PR, nytt urval varje månad

* Bra, eftersom en PR mäter samma sidor som den förra, och nya sidor
  ändå prövas.
* Dåligt, eftersom urvalet kan bli gammalt. Månadskörningen visar när det
  behöver frysas om.

### H – Nytt urval i varje körning

* Bra, eftersom varje körning prövar nya sidor.
* Dåligt, eftersom kontrollen fäller PR:er som inte ändrar något i väg H,
  som i #484 och #543.
