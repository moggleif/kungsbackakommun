---
status: "accepted"
date: 2026-12-08
decision-makers: projektägaren
consulted: AI-agenten
---

# Sammanträdenas sidor länkas till varandra genom beslutens paragrafer, och dagordningen följer kallelsens avsnitt

## Context and Problem Statement

Issue [#562](https://github.com/moggleif/kungsbackakommun/issues/562).
Fullmäktiges sammanträden har en sida punkt för punkt som de andra organens
([ADR-0078](0078-sammantradet-punkt-for-punkt-ur-kallelsen.md),
[ADR-0113](0113-varje-sammantrade-med-kallelse-far-sin-sida.md)). Ett
ärende i fullmäktige har beretts i en nämnd, i kommunstyrelsens
arbetsutskott och i kommunstyrelsen, och historiken visar deras
paragrafer, men bara som länkar in i protokollen. Den som följer ett
ärende kommer inte till punkten på det förra sammanträdets sida, med dess
förslag, handling och historik. Förslaget i fullmäktiges kallelse
hänvisar till styrelsens paragraf (`KS 2026-08-25, § 188`) utan länk, och
dagordningen står utan kallelsens indelning i beslutsärenden, valärenden,
interpellationer och motioner. Hur ska sidorna hänga ihop, och hur ska
indelningen läsas utan att något om en kommun står i koden?

## Decision Drivers

* **Följa ett ärende** från sammanträde till sammanträde, i alla organ.
* **Inget hårdkodat om en kommun**: avsnittens namn är kallelsens ord.
* **Hellre märka än gissa**: en länk görs bara när paragrafen är känd.
* **Inget lagras**: sidan räknas fram ur poolen när webbplatsen byggs.

## Considered Options

* A – Paragrafen som är en punkts beslut får punktens adress, och
  historiken och förslagets hänvisningar länkar dit; avsnitten är
  kallelsens rader utan nummer
* B – Länka sammanträdena genom diarienumret: varje punkt länkar till alla
  punkter med samma diarienummer
* C – En egen sida per ärende (diarienummer) med alla steg, som
  mötessidorna länkar till
* D – Avsnitten ur en lista över kända rubriker i kommunfilen

## Decision Outcome

Valt: A, eftersom beslutets paragraf redan är punktens koppling till
protokollet. Nästan alltid hör en paragraf till en enda punkt; när den är
beslutet för flera punkter (11 av drygt 2 400 paragrafer i Kungsbacka
2026, som en paragraf för tre förhandsbesked) går det inte att säga vilken
punkt den hör till, och då länkas den inte till någon. Avsnitten är
kallelsens egna rader, så ingen lista behövs.

* Bygget läser alla sammanträdens punkter först och ger varje paragraf som
  är en punkts beslut adressen `<kommun>/<organ>/<år>/<sammanträde>.html#punkt-N`,
  med paragrafens protokoll och nummer som nyckel. En paragraf som är
  beslutet för flera punkter får ingen adress. Bara punkterna sparas
  mellan varven; mötets handlingar läses igen när dess sida skrivs.
* En rad i historiken länkar till punkten när paragrafen har en sådan.
* En hänvisning i förslaget med datum och paragraf länkar när en paragraf
  med samma datum och nummer finns i punktens historik: till punkten, och
  annars till protokollet. Hänvisningens organ (`KS`) läses inte, eftersom
  förkortningarna är kommunens; datumet och numret bland punktens egna
  paragrafer räcker.
* En rad i kallelsens tabell utan nummer, med text bara i ärendets cell
  och utan klockslag, är rubriken för punkterna efter den. Klockslaget
  skiljer en paus ("Paus 14:40-14:50") från ett avsnitt. En punkt hör till
  avsnittet som börjat närmast före den, också en punkt som
  konverteringen skrev som löptext.
* Sidan får en översikt före punkterna, en rad per punkt under avsnitten,
  med beslutets paragraf.

### Consequences

* Bra, eftersom ett ärende går att följa från fullmäktige bakåt genom
  styrelsen och arbetsutskottet till nämnden, punkt för punkt.
* Bra, eftersom det gäller alla organ, inte bara fullmäktige.
* Dåligt, eftersom bygget läser varje sammanträdes handlingar två gånger
  och håller alla punkter i minnet, med sammanfattningarna men inte
  handlingarnas hela text.
* Dåligt, eftersom en paragraf som är beslutet för flera punkter inte
  länkar till någon av dem.
* Dåligt, eftersom en hänvisning med fel datum eller nummer i källan inte
  får någon länk. Den står kvar som text.
* Neutralt: länken går bakåt från fullmäktige. Framåt, från nämndens
  punkt till fullmäktiges, går den genom samma historik, eftersom
  historiken är symmetrisk.

### Confirmation

`tests/test_dagordning.py` prövar avsnitten, pauserna och en punkt i
löptext, `tests/test_sammantradets_kopplingar.py` översikten, historikens
länk till det andra sammanträdets punkt, förslagets hänvisning till en
punkt, till ett protokoll och utan paragraf i historiken, och att en
paragraf som är beslutet för flera punkter inte får någon adress. Den
låsta bilden av webbplatsen (K78) visar den nya sidan.

## Pros and Cons of the Options

### A – Beslutets paragraf ger punktens adress

* Bra, eftersom kopplingen redan finns (K54) och nästan alltid är
  entydig; när den inte är det länkas den inte.
* Bra, eftersom en paragraf utan punkt fortfarande länkar till protokollet.
* Dåligt, eftersom alla punkter måste läsas innan första sidan skrivs.

### B – Länka genom diarienumret

* Bra, eftersom det är enkelt.
* Dåligt, eftersom ett diarienummer kan stå på flera punkter i samma
  sammanträde, och länken då blir en gissning.
* Dåligt, eftersom historiken redan söker på numret; det vore två listor
  med samma innehåll.

### C – En sida per ärende

* Bra, eftersom ett ärende får en egen adress.
* Dåligt, eftersom det blir tusentals nya sidor, och Pages har ett tak.
* Dåligt, eftersom samma historik skulle stå på två ställen.

### D – Avsnitt ur kommunfilen

* Bra, eftersom vilka rader som är avsnitt blir uttryckligt.
* Dåligt, eftersom varje organs rubriker skulle hållas för hand, och en ny
  rubrik i kallelsen skulle försvinna tyst.

## More Information

Issue #562 bad om fullmäktiges sidor "i en modernare form och med alla
kopplingar", och om att kunna följa motioner och interpellationer. Arbetet
delades i två: först sammanträdets sida (det här beslutet), sedan
motionerna och interpellationerna på fullmäktiges sida. AI-agenten
rekommenderade A, och projektägaren har en stående regel att arbetet går
enligt rekommendationerna. Länken från ett kort på sidorna över tid
tillbaka till punkten hör till den andra delen, där motionerna följs,
liksom att punkter utan egen handling, som interpellationer och val,
märks för vad de är. Förslaget länkar till den paragraf det hänvisar
till; arbetsutskottets paragraf nås genom punktens historik.

Granskningen (fas 6) fann att en paragraf kan vara beslutet för flera
punkter och att en punkt i löptext först stod utan avsnitt. Båda rättades
före PR:en, liksom att alla mötens handlingar hölls i minnet; en hänvisning
som passar två paragrafer i historiken länkas inte heller.

Avsnittsrubriken och punktens rubrik är båda `<h3>`. Punktens kort ser
likadant ut i alla organ, också utan avsnitt, och rubriknivåerna i kortet
(`<h3>` och `<h4>`) delas med målkorten, så nivån lämnades som den var.

Indelningen prövades mot Kungsbackas kallelser 2026: rubrikerna är
"Beslutsärenden", "Information", "Övrigt", "Motioner – besvarande",
"Valärenden", "Utbildning", "Interpellations- och frågedebatt",
"Allmänhetens frågestund" och "Utdelning av pris och minnesgåvor". Raderna
med klockslag är pauser, luncher och studiebesök. På hela webbplatsen
fick historiken drygt 9 000 länkar till punkter.
