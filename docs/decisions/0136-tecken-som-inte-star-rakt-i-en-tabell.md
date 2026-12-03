---
status: "accepted"
date: 2026-12-03
decision-makers: projektägaren
consulted: AI-agenten
---

# Text som inte står rakt och ändrar tabellerna märker sidan osäker

## Context and Problem Statement

En cell i en tabell läses som rak text: pdfplumber ställer cellens
tecken från vänster till höger och uppifrån och ned. Ett tecken på
högkant, snett eller upp och ned står då i fel ordning. Granskningen av
[ADR-0112](0112-snett-och-upp-och-ned-som-hogkant.md) visade att `73`
upp och ned i en tabell med linjer blev
`[['Post','Belopp'],['Hyra','12'],['El','37']]` i en tabell märkt `ok`.
Sidans tal var obekräftade (ADR-0038, ADR-0112), men CSV:n hade det
felaktiga `37` utan att märkas osäker
([#479](https://github.com/moggleif/kungsbackakommun/issues/479)). Det går
emot "Hellre märka än gissa". Hur ska en sådan tabell märkas, och hur
många tabeller gäller det?

Två mätningar visar hur vanligt det är.

* Ett stickprov av 150 slumpade handlingar från kungsbacka.se med
  textlager och tabeller (149 gick att hämta; 577 sidor med minst en
  läst tabell, 668 tabeller) hade två tabeller med tecken som inte står
  rakt, båda i samma handling: en riskmatris på två sidor där hela
  tabellen är vriden moturs och varje cell står baklänges.
* En sökning i poolens CSV:er efter ord som står baklänges, alltså ord
  som inte finns i poolens text men vars omvändning gör det, gav 71
  tabeller i 33 dokument. Efter de falska träffarna, som `saldo` och
  `ammas`, är det ungefär 25 dokument, nästan alla med kolumnrubriker
  vridna moturs: `latnA` för Antal, `eslekivvA` för Avvikelse,
  `suhallaH` för Hallahus. Inget av dem hade en siffra upp och ned.

pdfplumber läser text på högkant vriden medurs, uppifrån och ned, i rätt
ordning, men text vriden moturs baklänges, och text snett eller upp och
ned som om den stod rakt.

Granskningen av den här ändringen visade två fall till. En liggande sida
(`/Rotate 90`) har alla tecken på högkant, och en tabell på den läses
med rader och kolumner förväxlade. Och text på högkant intill en tabell
utan linjer, som `Not` i `tabell-hogkant.pdf`, kan få tabellen att tappa
en rad (ADR-0103); sidan blev ändå `ok`, och raden stod bara i texten.

## Decision Drivers

* Datat ska vara 100 % korrekt eller märkt. En tabell med `37` eller
  `ppoleB` som märks `ok` är det fel som ser riktigt ut.
* Sidor som läses rätt ska inte märkas i onödan, och facit
  ([ADR-0025](0025-facit-for-konverteringen.md)) får inte bli sämre.
* Ingen kod för fall som inte finns: det som ska lösas är de tabeller
  som mätningen hittade.

## Considered Options

* A – Tabellerna läses en gång till utan text som inte står rakt, och
  ändras de märks sidan `tabell-osaker`
* B – Ett tecken som inte står rakt i en läst tabell märker sidan
* C – Cellen läses i tecknens riktning
* D – Bara en siffra som inte står rakt märker sidan

## Decision Outcome

Valt: A, eftersom den täcker alla fallen ovan med en jämförelse som
redan görs. En sida med text på högkant, snett eller upp och ned läses
redan en gång till utan den texten (`hogkant.staende`, ADR-0103,
ADR-0112). Står tabellerna inte likadant i de två läsningarna har texten
hamnat i en cell, eller flyttat en tabells gränser, och sidan blir
`tabell-osaker` med obekräftade tal (`textlagret.jamford`). Tabellerna
skrivs som CSV ur den första läsningen, som förut. Sidor där allt står
rakt läses en gång, som förut.

Poolens version höjs till 0.21.0. Bara sidor som var `ok` kan ändras, så
bara de dokumenten konverteras om (ADR-0107), när omkonverteringen slås på.

### Consequences

* Bra, eftersom ingen tabell med tecken i fel ordning, och ingen tabell
  som text på högkant fått att tappa en rad, längre står som `ok`.
  Dokumentet blir `text-utan-tabeller` i stället för `full`.
* Bra, eftersom ändringen är liten och ingen ny geometri: den jämför två
  läsningar som redan görs, och facit ger samma mått som förut.
* Dåligt, eftersom en sida med text som inte står rakt och redan har
  obekräftade tal nu läses två gånger. Det gäller bara sådana sidor.
* Dåligt, eftersom varje tabell på en liggande sida, eller på en
  inskannad sida vars textlager lutar mer än en halv grad, blir osäker
  också när den skulle ha lästs rätt. Stickprovet hade ingen sådan
  sida, men det kan inte uteslutas.
* Dåligt, eftersom en tabell med kolumnrubriker vridna medurs märks
  osäker fast pdfplumber läser dem rätt. Mätningen hittade inga sådana.
* Dåligt, eftersom en tabell med rubriker på högkant men raka tal blir
  osäker, och talen i den kan inte användas utan att granskas för hand
  (K34). Det gäller ungefär 25 dokument i poolen.
* Neutralt, eftersom ändringen syns först när ett dokument konverteras om.

### Confirmation

`tests/test_snett.py` prövar regeln med PDF:er som skapas av
`tests/fixtures/pdf/skapa_hogkant_ute.py`: en tabell med `73` upp och ned,
en med kolumnrubriken `Belopp` vriden moturs och `tabell-hogkant.pdf`
blir `tabell-osaker`, och samma tabell med allt rakt, eller med en
stämpel på högkant i marginalen, blir `ok` med bekräftade tal. Ögonblicksbilden (K77) får sidan i `hogkant.pdf` med
kolumnrubriken `ppoleB` märkt `tabell-osaker`. Facit (K20) ger samma mått
som version 0.20.0.

Ändringen prövades på stickprovet och riktat på handlingar ur poolen med
rubriker baklänges, utan att poolen konverterades om: gamla och nya
koden kördes sida för sida på samma PDF:er. I stickprovet
hade 132 sidor i 75 handlingar text som inte står rakt; bara de två
sidorna med den vridna riskmatrisen gick från `ok` till `tabell-osaker`,
och ingen sida fick ändrade tal eller tabeller. I tre handlingar med
rubriker baklänges (Kommunstyrelsens arbetsutskott 2026-03-03, s. 319 och
331, Nämnden för Service 2025-02-20, s. 82, och Byggnadsnämndens
arbetsutskott 2026-10-27, s. 22–23) gick just de sidorna till
`tabell-osaker`, och ingen annan av deras 202 lästa sidor ändrades.

## Pros and Cons of the Options

### A – Tabellerna läses en gång till utan text som inte står rakt

* Bra, eftersom regeln är densamma för högkant, snett och upp och ned,
  med och utan siffror, och för text som flyttar en tabells gränser.
* Bra, eftersom jämförelsen redan görs för sidans tal (ADR-0103).
* Dåligt, eftersom tabellen fortfarande står med fel text i CSV:n; den
  är bara märkt.

### B – Ett tecken som inte står rakt i en läst tabell märker sidan

* Bra, eftersom regeln är lätt att förklara.
* Dåligt, eftersom den behöver egen geometri, och missar text på
  högkant intill en tabell som får den att tappa en rad.

### C – Cellen läses i tecknens riktning

* Bra, eftersom rubrikerna vridna moturs skulle bli rätt och tabellen
  kunna vara `ok`.
* Dåligt, eftersom en cell kan ha både rak text och text på högkant, och
  en rubrik vriden moturs kan gå över flera rader i cellen. Att visa att
  läsningen alltid blir rätt är samma öppna lista som ADR-0103 och
  ADR-0112 valde bort.
* Dåligt, eftersom text snett eller upp och ned saknar en sådan riktning
  som pdfplumber kan läsa.

### D – Bara en siffra som inte står rakt märker sidan

* Bra, eftersom tabeller med rubriker på högkant skulle få vara `ok`.
* Dåligt, eftersom rubrikerna står baklänges i CSV:n, och den som läser
  tabellen kan inte veta vilken kolumn som är vilken. Det är samma fel
  som ser riktigt ut.

## More Information

Issue [#479](https://github.com/moggleif/kungsbackakommun/issues/479)
kom ur granskningen av
[ADR-0112](0112-snett-och-upp-och-ned-som-hogkant.md). Den första
versionen av ändringen valde B. Den oberoende granskningen (fas 6) visade
att B missar `tabell-hogkant.pdf`, och att jämförelsen i A redan fanns,
så valet blev A. Facit för konverteringen (K20) prövar ingen sida med
text som inte står rakt, så ändringen syns inte där.
