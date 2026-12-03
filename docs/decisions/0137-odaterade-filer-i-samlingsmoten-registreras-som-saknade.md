---
status: "accepted"
date: 2026-12-03
decision-makers: projektägaren
consulted: AI-agenten
---

# En fil i ett samlingsmöte utan datum i filnamnet står i poolen som saknad, under mötets datum

## Context and Problem Statement

Ett samlingsmöte på Meetings Plus rymmer flera sammanträdens filer, och
kommunfilens mönster läser typ och datum ur filnamnet
([ADR-0080](0080-meetings-plus-las-motessidorna-nyast-forst.md), K57). En
fil vars filnamn inget mönster ger ett datum blev ingen kandidat och
nämndes bara i körningens sammanfattning, som inte sparas. Dokumentet
fanns alltså inte i poolen alls, inte ens som saknat
([#513](https://github.com/moggleif/kungsbackakommun/issues/513)). Det går
emot "Tomt är inte noll".

I Region Halland gäller det 16 handlingar: fem revisionsrapporter i
`revisionsrapporter/mote-2022-01-01` och elva rapporter och protokoll i
`regionens-revisorer/mote-2018-01-01`, som
`Revisionsrapport IT-säkerhet.pdf` och `Protokoll Sjukresor.pdf`.
Mötessidan säger inte när de kom till, bara att källan ställt dem under
ett möte daterat 1 januari. Hur ska ett sådant dokument synas, utan att
ett datum som inte står i källan ser säkert ut?

## Decision Drivers

* Tomt är inte noll: det som finns i källan men inte kan tas in ska
  registreras med orsaken, varaktigt.
* Hellre märka än gissa: 1 januari är inte dokumentets datum och får
  inte se ut som det.
* Front matter-schemat ändras inte: ett nytt fält skulle kräva att hela
  poolen skrivs om.
* Nattkörningen får bara ändra `data/` och `versioner/`
  ([ADR-0115](0115-sakerhetsgranser-for-hamtning-och-nattkorning.md)),
  så en ny fil utanför dem når aldrig `main`.

## Considered Options

* A – Filen blir en bilaga med samlingsmötets datum, som registreras som
  `ej-hamtad` med `fel: utan-datum` utan att hämtas
* B – Filen hämtas och konverteras under samlingsmötets datum, märkt
  med ett nytt fält eller en kod i `fel`
* C – Datumet läses ur dokumentets egen text
* D – En egen lista över odaterade filer bredvid poolen

## Decision Outcome

Valt: A, eftersom det använder poolens befintliga sätt att visa ett
dokument som saknas (ADR-0004) och inte lägger någon text under ett datum
som inte är dess.

* Adaptern gör filen till en kandidat med typen `bilaga`, samlingsmötets
  datum och hindret `utan-datum`. Typen är okänd när filnamnet inte
  matchar något mönster, och en bilaga utger sig inte för att vara mötets
  kallelse eller protokoll; den får också alltid ett namn ur filnamnet,
  så att varje fil står för sig.
* Steg 2 hämtar inte en kandidat med ett hinder. Den skrivs som ett
  misslyckat försök: `ej-hamtad`, hindret i `fel`, filens adress i
  `kalla_url`. Som för andra försök skrivs filen inte om när `fel` och
  `kalla_url` är desamma.
* `datum` är mötets i källan, och `fel: utan-datum` säger att det inte är
  dokumentets. Webbplatsen visar dokumentet på organets sida som saknat,
  med orsaken och källänken. Datumet räknas inte som ett sammanträde på
  statussidan och ger inga luckor (K7), så att 1 januari inte ser ut som
  ett möte där kallelsen eller protokollet saknas.
* Bara en fil som inget mönster matchar, eller vars mönster saknar
  datum, registreras så. Ett filnamn som ett mönster matchar men som ger
  ett datum som inte finns, som `2018-31-08`, avvisas som förut, med
  orsaken i sammanfattningen: där står ett datum, bara fel skrivet.
* En fil som inte är en PDF blir fortfarande ingen kandidat.

### Consequences

* Bra, eftersom de 16 handlingarna syns i poolen och på webbplatsen med
  källänk och orsak, och kan räknas.
* Bra, eftersom inget nytt fält behövs och inget dokument skrivs om.
* Dåligt, eftersom texten i handlingarna fortfarande saknas i poolen.
  Ett senare beslut kan läsa datumet ur texten (C) och då hämta dem.
* Dåligt, eftersom också plattformens manual i
  `driftnamnden-kultur-och-skola-1/mote-2020-01-01`, som inte är en
  handling, står som saknad. Det är en fil i källan, och att den inte
  hämtas syns hellre än att den tyst faller bort.
* Neutralt: en fil som senare får ett datum i filnamnet får en ny plats
  och ett nytt dokument; den saknade står kvar (K12).

### Confirmation

`tests/test_meetingsplus.py` prövar att en fil utan datum i ett
samlingsmöte blir en bilaga med mötets datum och hindret, och att filerna
med datum inte får något hinder. `tests/test_hamta.py` prövar att en
kandidat med ett hinder skrivs som `ej-hamtad` med hindret i `fel` utan
att hämtas, att nästa körning lämnar filen orörd, och att hindret följer
med genom kandidatlistan. `tests/test_webbplats.py` prövar att dokumentet
inte räknas som ett sammanträde och inte ger någon lucka.

## Pros and Cons of the Options

### A – Registreras som `ej-hamtad` med `fel: utan-datum`

* Bra, eftersom schemat och webbplatsen redan visar `ej-hamtad` med orsak.
* Bra, eftersom inget innehåll står under ett påhittat datum.
* Dåligt, eftersom texten inte tas in.

### B – Hämtas under mötets datum, märkt

* Bra, eftersom texten tas in.
* Dåligt, eftersom ett nytt fält kräver att alla dokument skrivs om, och
  `fel` med text bredvid ger fältet en ny betydelse som varje läsare av
  poolen måste känna till.
* Dåligt, eftersom dokumentet med text under 1 januari ser ut som ett
  riktigt sammanträdes.

### C – Datumet ur texten

* Bra, eftersom dokumentet kan få sitt riktiga datum.
* Dåligt, eftersom upptäckten då måste hämta och läsa PDF:en, och ett
  datum i en rapport kan vara granskningsperiodens, beslutets eller
  rapportens; det är en gissning.

### D – En egen lista

* Bra, eftersom poolen inte får några dokument med mötets datum.
* Dåligt, eftersom nattkörningen inte får skriva utanför `data/` och
  `versioner/`, och listan vore ett nytt format för något poolen redan
  kan säga.

## More Information

K114 i [docs/02-KRAV.md](../02-KRAV.md), [Meetings Plus](../03-ARKITEKTUR.md#meetings-plus)
och [Steg 2](../03-ARKITEKTUR.md#steg-2-hämta-och-konvertera). Hittat
under [regionhalland #71](https://github.com/moggleif/regionhalland/issues/71).
Region Halland får ändringen när repot byter kodversion; kommentarerna
om #513 i dess kommunfil kan då tas bort.
