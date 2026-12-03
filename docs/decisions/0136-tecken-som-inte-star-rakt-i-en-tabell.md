---
status: "accepted"
date: 2026-12-03
decision-makers: projektägaren
consulted: AI-agenten
---

# Ett tecken som inte står rakt i en tabell märker sidan osäker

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

* Ett stickprov av ANTAL_DOK slumpade handlingar från kungsbacka.se med
  textlager och tabeller (ANTAL_SIDOR sidor med minst en läst tabell,
  ANTAL_TAB tabeller) hade ingen tabell med ett tecken som inte står rakt.
* En sökning i poolens CSV:er efter ord som står baklänges, alltså ord
  som inte finns i poolens text men vars omvändning gör det, gav 71
  tabeller i 33 dokument. Efter de falska träffarna, som `saldo` och
  `ammas`, är det ungefär 25 dokument, nästan alla med kolumnrubriker
  vridna moturs: `latnA` för Antal, `eslekivvA` för Avvikelse,
  `suhallaH` för Hallahus. Inget av dem hade en siffra upp och ned.

pdfplumber läser text på högkant vriden medurs, uppifrån och ned, i rätt
ordning, men text vriden moturs baklänges, och text snett eller upp och
ned som om den stod rakt.

## Decision Drivers

* Datat ska vara 100 % korrekt eller märkt. En tabell med `37` eller
  `ppoleB` som märks `ok` är det fel som ser riktigt ut.
* Sidor som läses rätt ska inte märkas i onödan, och facit
  ([ADR-0025](0025-facit-for-konverteringen.md)) får inte bli sämre.
* Ingen kod för fall som inte finns: det som ska lösas är de tabeller
  som mätningen hittade.

## Considered Options

* A – Ett tecken som inte står rakt i en läst tabell märker sidan
  `tabell-osaker`
* B – Cellen läses i tecknens riktning
* C – Bara en siffra som inte står rakt märker sidan

## Decision Outcome

Valt: A, eftersom det är den minsta regeln som aldrig låter en tabell med
ett tecken i fel ordning stå som `ok`. Har ett tecken som inte står rakt
(`snett.rakt`, ADR-0112), och inte är ett blanktecken, sin mittpunkt i en
läst tabell, med eller utan linjer, blir sidan `tabell-osaker`
(`snett.i_tabell`). Tabellen skrivs som CSV som förut, och sidans tal
blir obekräftade som förut. Ett blanktecken räknas inte, eftersom det inte
syns i cellen.

Poolens version höjs till 0.21.0. Bara sidor som var `ok` kan ändras, så
bara de dokumenten konverteras om (ADR-0107), när omkonverteringen slås på.

### Consequences

* Bra, eftersom ingen tabell med tecken i fel ordning längre står som
  `ok`. Dokumentet blir `text-utan-tabeller` i stället för `full`.
* Bra, eftersom ändringen är liten: en regel bredvid de andra som märker
  sidan, och facit ger samma mått som förut.
* Dåligt, eftersom en tabell med kolumnrubriker vridna medurs märks
  osäker fast pdfplumber läser dem rätt. Mätningen hittade inga sådana.
* Dåligt, eftersom en tabell med rubriker på högkant men raka tal blir
  osäker, och talen i den kan inte användas utan att granskas för hand
  (K34). Det gäller ungefär 25 dokument i poolen.
* Neutralt, eftersom ändringen syns först när ett dokument konverteras om.

### Confirmation

`tests/test_snett.py` prövar regeln med påhittade tecken och med tre
PDF:er som skapas av `tests/fixtures/pdf/skapa_hogkant_ute.py`: en tabell
med `73` upp och ned och en med kolumnrubriken `Belopp` vriden moturs
blir `tabell-osaker`, och samma tabell med allt rakt blir `ok` med
bekräftade tal. Ögonblicksbilden (K77) får sidan i `hogkant.pdf` med
kolumnrubriken `ppoleB` märkt `tabell-osaker`. Facit (K20) ger samma mått
som version 0.20.0.

Ändringen prövades riktat på handlingar ur poolen med rubriker baklänges,
utan att poolen konverterades om:
VERIFIERING

## Pros and Cons of the Options

### A – Ett tecken som inte står rakt i en läst tabell märker sidan

* Bra, eftersom regeln är densamma för högkant, snett och upp och ned,
  med och utan siffror.
* Bra, eftersom den bygger på `snett.rakt`, som redan prövats (ADR-0112).
* Dåligt, eftersom tabellen fortfarande står med fel text i CSV:n; den
  är bara märkt.

### B – Cellen läses i tecknens riktning

* Bra, eftersom rubrikerna vridna moturs skulle bli rätt och tabellen
  kunna vara `ok`.
* Dåligt, eftersom en cell kan ha både rak text och text på högkant, och
  en rubrik vriden moturs kan gå över flera rader i cellen. Att visa att
  läsningen alltid blir rätt är samma öppna lista som ADR-0103 och
  ADR-0112 valde bort.
* Dåligt, eftersom text snett eller upp och ned saknar en sådan riktning
  som pdfplumber kan läsa.

### C – Bara en siffra som inte står rakt märker sidan

* Bra, eftersom tabeller med rubriker på högkant skulle få vara `ok`.
* Dåligt, eftersom rubrikerna står baklänges i CSV:n, och den som läser
  tabellen kan inte veta vilken kolumn som är vilken. Det är samma fel
  som ser riktigt ut.
