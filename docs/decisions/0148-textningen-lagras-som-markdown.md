---
status: "accepted"
date: 2026-12-09
decision-makers: projektägaren
consulted: AI-agenten
---

# Inspelningens textning hämtas av ett kommando och lagras som Markdown bredvid poolen

## Context and Problem Statement

Issue [#579](https://github.com/moggleif/kungsbackakommun/issues/579),
uppföljningen av regionhallands
[#8](https://github.com/moggleif/regionhalland/issues/8). Region Hallands
inspelning av regionfullmäktige 2026-04-29 har en svensk textning hos
Mediaflow: WebVTT, 402 847 byte, 4 269 repliker över sex timmar. Den är
text, och poolen lagrar text (ADR-0001), men ingen kod läser den.
Inspelningsfilen har bara en länk ([ADR-0147](0147-inspelningarna-lankas-fran-sammantradets-sida.md)).
Issuen frågar fyra saker: ska textningen lagras och i vilket format, hur
maskas den (ADR-0022), hur upptäcks en ny version, och ger tidpunkterna
ärendenas starttider?

## Decision Drivers

* **Varje textfil bär sin härkomst** (ADR-0004): adressen, sha256 och
  tiden för hämtningen.
* **Personuppgifter maskas** som i poolen (ADR-0022): det som sägs i
  talarstolen kan innehålla ett nummer eller en adress.
* **Artig hämtning**: samma klient, robots.txt och intervall som poolen.
* **Inga personnamn** i repot, utom där det återger källan.
* **Ingen kod för säkerhets skull**: en textning i dag, några om året.
* **Hellre märka än gissa**.

## Considered Options

* A – Ett kommando hämtar textningen och skriver Markdown i
  `textningar/<kommun>/<organ>/<år>/<datum>.md`, med egen front matter
* B – Textningen blir ett dokument i poolen, `data/…/<datum>/textning.md`,
  med en ny typ
* C – WebVTT-filen lagras som den är
* D – Vänta på en adapter för plattformen
  ([#581](https://github.com/moggleif/kungsbackakommun/issues/581))

## Decision Outcome

Valt: A, eftersom textningen blir läsbar och sökbar text med sin härkomst,
maskad som poolen, utan att poolens schema, kontroller och sidor behöver
känna till en ny sorts dokument.

* `vtt.py` läser repliker ur WebVTT; `textning.py` är kommandot, som
  läser inspelningsfilen med byggets kontroll och hämtar med klienten.
* En replik per stycke, `**TT:MM:SS** text`, så att den som läser kan
  hitta stället i inspelningen.
* Filen skrivs om bara när adressen eller sha256 ändras.
* En ny version upptäcks när raden läses om för hand: Mediaflows adress
  slutar med textningens löpnummer, och spelarens `subtitles` ger den
  nya adressen. Att läsa den varje natt hör till adaptern (#581).
* Namn står kvar, som i poolen: textningen återger källan, och det är
  där ordföranden ger ordet. AGENTS.md undantar därför `textningar/`
  från regeln om personnamn, som den undantar `data/` (ADR-0022),
  versionsloggen (ADR-0077) och låsfilen (ADR-0117).
* `sha256` och `bytes` räknas på texten som klienten avkodat, åter som
  UTF-8, eftersom klienten ger text. För Mediaflows textning, UTF-8 utan
  BOM, är de källans.
* Ärendenas starttider läses inte ur textningen: den har inga kapitel,
  och att läsa "punkt 5" ur det som sägs vore att gissa.

### Consequences

* Bra, eftersom regionens debatt 2026-04-29 blir text i datarepot, med
  tiden för varje replik.
* Bra, eftersom poolens kod, kontroller och webbplats är orörda.
* Dåligt, eftersom kommandot körs för hand, och en ny textning hos
  plattformen syns först när raden läses om.
* Dåligt, eftersom textningen inte syns på sammanträdets sida än: sidan
  länkar plattformens WebVTT, som förut.
* Neutralt, eftersom textningen är plattformens, inte ett protokoll, och
  kan ha fel som ingen här rättar.

### Confirmation

`tests/test_textning.py` prövar WebVTT, filen, maskningen och att samma
textning inte skrivs om; `tests/test_granssnitt.py` att kommandot finns
och stoppar med "Stoppad: ".

## Pros and Cons of the Options

### A – Kommando och Markdown bredvid poolen

* Bra, eftersom formatet passar en textning: tid och text.
* Bra, eftersom front matter säger varifrån den kom.
* Dåligt, eftersom en ny katalog läggs till i datarepot.

### B – Ett dokument i poolen

* Bra, eftersom textningen ligger i sammanträdets mapp.
* Dåligt, eftersom schemat är en PDF:s: `sidor`, `kvalitet_per_sida`
  och `tal_obekraftade` har inget att säga om en textning, och
  datakontrollen, indexet och sidorna skulle behöva en ny typ.

### C – WebVTT som den är

* Bra, eftersom ingenting tolkas.
* Dåligt, eftersom filen inte har front matter, och maskningen skulle
  behöva tåla tidsraderna.

### D – Vänta på adaptern

* Bra, eftersom hämtningen kan bli automatisk.
* Dåligt, eftersom textningen som finns i dag inte blir text, och den
  kan försvinna hos plattformen.

## More Information

Fas 0 mätte källan 2026-12-09: `m.mediaflow.com/robots.txt` ger 404,
textningen är `text/vtt` i UTF-8 utan taggar, med tider som `mm:ss.ttt`
första timmen och `hh:mm:ss.ttt` sedan. Maskningen ändrade ingenting i
textningen 2026-04-29. Agenten rekommenderade A, och projektägaren har
bett att issuen körs enligt agentens rekommendationer.
