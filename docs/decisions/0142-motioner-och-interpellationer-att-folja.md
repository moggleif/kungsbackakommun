---
status: "accepted"
date: 2026-12-08
decision-makers: projektägaren
consulted: AI-agenten
---

# Interpellationerna följs som ett eget spår, och organets sida visar det som är nytt, pågår och är avslutat

## Context and Problem Statement

Issue [#562](https://github.com/moggleif/kungsbackakommun/issues/562),
andra delen. Projektägaren vill kunna följa fullmäktiges motioner och
interpellationer: vilka som är nya, pågående och avslutade, när de
anmäldes, och följa dem i nämnderna, och se det från fullmäktiges egen
sida. Motionerna följs redan steg för steg bland initiativärendena
([ADR-0058](0058-initiativarenden-foljs-som-lokalbehoven.md)), också i
de nämnder som bereder dem, men bara på en lång sida år för år.
Interpellationerna fanns inte i poolens spår. Hur ska de följas, och hur
ska läget synas på organets sida?

## Decision Drivers

* **Återanvänd** spåren: filen, kontrollen mot källan, sidan och korten.
* **Inget hårdkodat om en kommun**: vad som är nytt och avslutat är
  slagets faser, inte en kommuns ord.
* **Varje steg har en källa** som bygget prövar.
* **Kort väg**: läget ska synas utan att öppna en sida till.

## Considered Options

* A – Ett nytt slag `interpellationer` med egen fil, och en ruta "Att
  följa" på organets sida för varje slag med avslutande faser
* B – Interpellationerna som rader i initiativfilen, med egna faser
* C – En egen sida per kommun för fullmäktiges ärenden, utan nytt spår,
  räknad ur protokollens paragrafrubriker när webbplatsen byggs

## Decision Outcome

Valt: A, eftersom en interpellation har andra steg än en motion (den
besvaras och debatteras, men bifalls aldrig), och ett eget slag ger den
egen flik, egna kort och egen ikonförklaring utan ny kod för sidan.

* `interpellationer/<kommun>.csv` med kolumnen `interpellation` och
  faserna `anmald`, `bordlagd`, `besvarad` och `avskriven`. Avsändaren är
  partiet i steget `anmald`, prövat som initiativens.
* Slaget får fältet `avslutande`: faserna som avslutar en sak. Initiativen
  har `bifall`, `avslag`, `besvarat`, `uppfoljning` och `genomfort`
  (ett beslut som följs upp är avgjort, också när beslutet saknas i
  poolen), interpellationerna `besvarad` och `avskriven`. Ett slag utan avslutande faser, som lokalbehoven, får
  ingen ruta.
* Organets sida får överst "Att följa": per slag de nya (bara första
  fasen), de pågående och de avslutade, med antal, länk till kortet,
  avsändaren och senaste steget med datum. De fem senast avslutade
  visas. En ny eller pågående sak utan steg det senaste året i poolen
  räknas men listas inte: i Kungsbacka stod 32 motioner som nya, de
  flesta från 2013–2022, för att poolen saknar deras senare steg.
* Kungsbackas fil har fullmäktiges interpellationer 2019–2026, lästa ur
  protokollens rubriker och beslut, så som
  [källbeskrivningen](../kallor/kungsbacka.md#fullmäktiges-interpellationer)
  säger.

### Consequences

* Bra, eftersom samma ruta också visar nämndernas initiativärenden,
  där de finns.
* Bra, eftersom en motion som bereds i en nämnd redan har det steget på
  kortet; rutan länkar dit.
* Dåligt, eftersom filen skrivs för hand och nya interpellationer
  kommer med först när någon lägger in dem, som för de andra spåren.
* Dåligt, eftersom "ny" bara betyder att inget mer står i poolen, inte
  att inget hänt; en motion som remitterats i ett protokoll som saknas
  står kvar som ny. Därför listas bara det senaste årets, och de äldre
  räknas för sig.

### Confirmation

`tests/test_att_folja.py` prövar rutans tre kolumner, antalen, länken
till kortet, att bara fem avslutade visas, att en äldre ny sak bara
räknas, och att ett organ utan rader
inte får någon ruta, och att varje rad i Kungsbackas interpellationsfil
står på sin källas sida. Den låsta bilden av webbplatsen (K78) visar
rutan på ett organs sida.

## Pros and Cons of the Options

### A – Eget slag och en ruta

* Bra, eftersom allt som spåren redan gör följer med.
* Bra, eftersom rutan är generell och styrs av slagets faser.
* Dåligt, eftersom ännu en fil ska hållas.

### B – I initiativfilen

* Bra, eftersom ingen ny fil behövs.
* Dåligt, eftersom motioner och interpellationer blandas på en sida och i
  urvalet, och faserna blir en blandning av båda.

### C – Räknat ur paragraferna

* Bra, eftersom inget skrivs för hand.
* Dåligt, eftersom rubrikernas form är en kommuns, och koden skulle
  behöva veta den.
* Dåligt, eftersom inget prövar tolkningen mot källan.

## More Information

AI-agenten rekommenderade A, och projektägaren har en stående regel att
arbetet går enligt rekommendationerna. Filen togs fram med ett
engångsskript som läste fullmäktiges paragrafer 2019–2026 med
"interpellation" i rubriken och klassade beslutet; varje rad prövas sedan
av bygget mot källans sida, som för de andra spåren. Skriptet checkas inte
in, eftersom rubrikernas form är Kungsbackas.

Granskningen (fas 6) fann två blockerande fel som rättades före PR:en:
tre interpellationer med samma ämne samma år hade slagits ihop till ett
kort (de skiljs nu med diarienumret), och genomförda eller uppföljda
initiativ stod som pågående. Datumet tas nu ur det senaste steget, eller
stegets år när källan är ett senare dokument.

Det som ur issuet inte kom med: interpellationens mottagare, eftersom
rubriken skriver ordförandens namn och spårfilerna inte har namn;
frågorna, som sällan står som egna paragrafer; och avsändaren för de
interpellationer vars anmälan inte står i poolen. Två saker lämnas till
ett eget issue: att ett kort på sidorna
över tid länkar tillbaka till punkten på sammanträdets sida, och att en
punkt utan egen handling, som en interpellation eller ett val, märks för
vad den är.
