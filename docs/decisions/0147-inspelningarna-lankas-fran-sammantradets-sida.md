---
status: "accepted"
date: 2026-12-09
decision-makers: projektägaren
consulted: AI-agenten
---

# Inspelningarna står i en fil skriven för hand och länkas från sammanträdets sida

## Context and Problem Statement

Issue [#578](https://github.com/moggleif/kungsbackakommun/issues/578),
uppföljningen av regionhallands
[#8](https://github.com/moggleif/regionhalland/issues/8). Region Halland
sänder regionfullmäktige och listar inspelningarna på en sida på sin
webbplats: YouTube till februari 2026 och Mediaflow sedan dess. Region
Hallands repo har en rad per inspelning i `inspelningar/regionhalland.csv`,
skriven för hand ([ADR-0146](https://github.com/moggleif/regionhalland/pull/102)
i den här serien), men ingen kod läser filen. Hur ska sammanträdets sida
få länken, och ska den hämtas automatiskt?

## Decision Drivers

* **Artig hämtning**: YouTube får inte läsas automatiskt (`robots.txt`
  och villkoren), och Mediaflows data är spelarens, inte ett publicerat
  gränssnitt.
* **Ingen kod för säkerhets skull**: nio inspelningar i ett organ, fyra
  nya om året.
* **Inget hårdkodat om en kommun**: samma fil ska kunna tas av Kungsbacka.
* **Hellre stanna än visa fel**: en rad som inte går ihop med poolen ska
  stoppa bygget, som kalenderns.

## Considered Options

* A – Filen skrivs för hand, läses som kalendern och länkas från
  sammanträdets sida
* B – En adapter hämtar inspelningarna ur kommunens sida och Mediaflow
  varje natt
* C – Länken står i kommunfilen, en tabell per organ och datum
* D – Inspelningen visas på organets sida i stället för på
  sammanträdets

## Decision Outcome

Valt: A, eftersom det ger länken med den fil som redan finns och samma
kontroll som kalendern, utan att läsa plattformarna automatiskt.

* `inspelningar/<kommun>.csv` läses av `webbplats/inspelningar.py` med
  stommen i `radfil.py`, och raderna följer kommunens underlag till
  sammanträdenas sidor.
* Plattformarna är en lista i koden, med namnet sidan visar: `youtube`
  och `mediaflow`. En ny plattform är en rad där.
* Sammanträdets sida visar inspelningen efter dokumenten, bara när det
  finns en rad: de flesta organ sänds inte, så en mening om att
  inspelning saknas vore brus.

### Consequences

* Bra, eftersom regionens sidor får länken med nästa kodversion, och
  Kungsbacka kan få samma sak med en egen fil.
* Bra, eftersom ett fel i filen syns i bygget, med raden.
* Dåligt, eftersom filen förs för hand efter varje sammanträde som
  sänds.
* Dåligt, eftersom kapitel per ärende inte finns hos regionen och
  därför inte heller på sidan.

### Confirmation

`tests/test_inspelningar.py` prövar kontrollen och avsnittet, och
`tests/test_sammantradessida.py` att sidan länkar inspelningen.

## Pros and Cons of the Options

### A – Fil för hand, länk på sammanträdets sida

* Bra, eftersom ingen plattform läses automatiskt.
* Bra, eftersom formatet och kontrollen är kalenderns.
* Dåligt, eftersom filen förs för hand.

### B – Adapter som hämtar varje natt

* Bra, eftersom filen följer med av sig själv.
* Dåligt, eftersom kommunens sida är en vanlig webbsida där datumet står
  i länktexten, och Mediaflows `json` är spelarens odokumenterade data.
* Dåligt, eftersom YouTube-raderna ändå måste skrivas för hand.
* Dåligt, eftersom det är kod för fyra inspelningar om året.

### C – Länken i kommunfilen

* Bra, eftersom ingen ny fil behövs.
* Dåligt, eftersom kommunfilen har inställningar, inte data om enskilda
  sammanträden, och växer med varje möte.

### D – Länken på organets sida

* Bra, eftersom alla inspelningar syns på ett ställe.
* Dåligt, eftersom sammanträdets sida är där handlingarna och punkterna
  står, och det är där den som följer ett möte letar.

## More Information

Fas 0 i regionhallands PR #102 mätte källan 2026-12-09: bara
regionfullmäktige, från 2025-04-23, nio inspelningar; Mediaflow har inga
kapitel och textning bara för 2026-04-29. Att textningen ska lagras som
text i poolen är [#579](https://github.com/moggleif/kungsbackakommun/issues/579).
Agenten rekommenderade A, och att en adapter (B) får vänta tills fler
inspelningar eller kommuner gör handarbetet tungt; det är
[#581](https://github.com/moggleif/kungsbackakommun/issues/581).
Kungsbackas fullmäktige sänds på Screen9 med kapitel per ärende,
men spelarsidorna stängs av `robots.txt`, så Kungsbacka har ingen fil än.
Projektägaren har bett att issuen körs enligt agentens rekommendationer.
