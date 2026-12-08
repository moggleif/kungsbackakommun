---
status: "accepted"
date: 2026-12-08
decision-makers: projektägaren
consulted: AI-agenten
---

# Lokalbehoven för hela kommunen står på en egen sida, med budgeten för nya lokaler ur en egen fil

## Context and Problem Statement

Issue [#561](https://github.com/moggleif/kungsbackakommun/issues/561).
Lokalbehoven följs per nämnd
([ADR-0057](0057-lokalbehoven-foljs-steg-for-steg-ur-alla-organs-dokument.md)),
men lokalförsörjningen är kommunens gemensamma process. I Kungsbacka säger
kommunbudgeten att handläggningen av lokalbehov ska vara gemensam för alla
nämnder, att fullmäktige beslutar om lokalplanen och att
investeringsbudgeten för lokaler och boenden tillhör kommunstyrelsen.
Projektägaren vill se behoven för hela kommunen, ihop med prioriteringen
och budgeten. Hur ska det visas, och vilka belopp går att ta med?

Det poolen har: spåret `lokalbehov/<kommun>.csv` med lokalplanens
löpnummer i fasen `lokalplan`, och i budgeten två rader för hela
lokalplanen per planår, investeringsbudgeten och hyreskostnaderna för nya
lokaler och boenden. Lokalplanens kryss för det år ett behov ska lösas
står efter texten utan kolumn i Markdown, så året går inte att läsa ut.

## Decision Drivers

* **Varje tal har en källa** som går att pröva: ett belopp står på
  källans sida.
* **Återanvänd** nämndens sida: samma tidslinje, kort och urval.
* **Inget hårdkodat om en kommun**: postens namn är källans ord, inte
  kodens.
* **Hellre märka än gissa**: planåret för ett behov gissas inte ur ett
  kryss utan kolumn.

## Considered Options

* A – En sida över det befintliga spåret, med organets namn och urval per
  organ, och budgetens belopp ur en egen fil
* B – Ett nytt spår per löpnummer i lokalplanen
* C – Bara en länklista till nämndernas sidor

## Decision Outcome

Valt: A, eftersom spåret redan har varje steg med källa, och budgetens
belopp är en annan sorts uppgift (ett tal per planår för hela planen) som
inte är ett steg för ett behov.

* Sidan ligger på `<kommun>/kommunen/lokalbehov.html`, en katalog ner,
  som nämndernas sidor, så att länkarna till källorna är desamma.
* Behoven står organ för organ i kommunfilens ordning. Varje rad och kort
  har organets namn, och urvalet har ett val per organ. Valet
  "I nämndens senaste lokalbehov" gäller varje nämnds eget senaste år.
* Budgeten står i `lokalbudget/<kommun>.csv` med kolumnerna `post`,
  `planar`, `mnkr`, `kalla` och `tolkad`. Posten, planåret och beloppet
  ska stå på källans sidor, beloppet som ett eget tal. Att beloppet står i
  postens rad och planårets kolumn går inte att pröva utan tabellens
  kolumner, och sidan säger det. Budgetens år är källans datum, så det
  står inte i en egen kolumn.
* Kommunens sida får en rad "Hela kommunen", och varje nämnds
  lokalbehovssida länkar hit. Menyn har redan sina sex poster och ändras
  inte.

### Consequences

* Bra, eftersom alla nämnders behov går att jämföra på en sida, och
  budgeten för planen står bredvid.
* Bra, eftersom inget nytt spår skrivs för hand; sidan är en annan vy av
  samma fil.
* Dåligt, eftersom beloppen gäller hela lokalplanen, inte det enskilda
  behovet. Sidan säger det.
* Dåligt, eftersom planåret för varje behov och belopp per projekt inte
  finns med. De följs i
  [#565](https://github.com/moggleif/kungsbackakommun/issues/565).

### Confirmation

`tests/test_lokalbehov_kommunen.py` prövar sidan, urvalet, sammandraget,
budgettabellen, länkarna och budgetfilens kontroller, och att Kungsbackas
budgetfil går ihop med poolen.

## Pros and Cons of the Options

### A – Sida över spåret och en budgetfil

* Bra, eftersom nämndens sida återanvänds.
* Bra, eftersom beloppen prövas mot källan som spårens texter.
* Dåligt, eftersom en ny fil ska hållas för hand en gång om året.

### B – Spår per löpnummer

* Bra, eftersom samma behov hos flera nämnder kunde bli ett.
* Dåligt, eftersom behov som aldrig nått lokalplanen saknar löpnummer,
  och de är många.
* Dåligt, eftersom allt skulle skrivas om.

### C – Länklista

* Bra, eftersom den är enkel.
* Dåligt, eftersom den inte visar något över nämnderna.

## More Information

AI-agenten rekommenderade A i fas 0, och projektägaren har en stående
regel att arbetet går enligt rekommendationerna. Omprövas om konverteringen
börjar ge lokalplanens kryss sin kolumn; då kan planåret bli en egen fas
eller ett värde i spåret.
