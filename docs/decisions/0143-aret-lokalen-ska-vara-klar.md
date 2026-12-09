---
status: "accepted"
date: 2026-12-09
decision-makers: projektägaren
consulted: AI-agenten
---

# Året lokalen ska vara klar läses ur lokalplanens PDF och blir ett eget steg i lokalbehoven

## Context and Problem Statement

Issue [#565](https://github.com/moggleif/kungsbackakommun/issues/565),
uppföljning av [ADR-0140](0140-lokalbehoven-for-hela-kommunen.md).
Kommunbudgetens lokalplan har en tabell per verksamhetsområde med ett
löpnummer per rad och en kolumn per år. Ett kryss, eller en volym som
antal platser, står i kolumnen för det år lokalen ska vara klar att tas i
bruk. Det är kommunens prioritering i tid, och den flyttas mellan
budgetarna. I poolens Markdown står krysset efter texten utan kolumn
(`1412 Fordon- och Transportprogrammet x`), så året går inte att läsa ut.
Hur kommer året in i lokalbehoven?

I PDF:en har varje kryss en position. Ett prov på budgeten 2026 visade
att krysset ligger under ett av årtalen i tabellens huvud, och att varje
löpnummer i lokalbehovsfilen gick att hitta på sin sida.

## Decision Drivers

* **Varje tal har en källa**: året ska gå att följa till lokalplanens sida.
* **Omkonverteringen är pausad**: en ändring i konverteringen når inte
  budgetarna som redan finns i poolen.
* **Hellre märka än gissa**: det som bygget inte kan pröva ska stå i
  metoden.
* **Återanvänd** spåret och sidorna för lokalbehoven.

## Considered Options

* A – AI-agenten läser kryssens kolumn ur PDF:en, och året blir steget
  `klar` i lokalbehovsfilen
* B – Konverteringen ger lokalplanens tabeller sina kolumner
* C – En egen fil för lokalplanens rader
* D – Året som värde på steget `lokalplan`
* E – En egen kolumn för året i lokalbehovsfilen

## Decision Outcome

Valt: A, eftersom det ger året nu, med samma källa och kontroll som de
andra stegen, och inte väntar på en omkonvertering.

* Steget `klar` har budgetens år, åren som värde (`2027`, eller
  `2026, 2029` när raden har markeringar flera år), löpnumrets rad som
  text och lokalplanens sida som källa. `tolkad` är densamma som för
  stegets `lokalplan`, eftersom kopplingen till behovet är densamma, utom
  när året inte står som ett kryss i tabellen: Björkris boende i budgeten
  2024 står bara i texten om utblicksåret 2030 och har `tolkad` = `ja`.
* Ett värde med flera delar åtskilda av komma prövas del för del mot
  källans sida (`spar.py`). Bygget prövar att året står på sidan, inte att
  krysset står i årets kolumn; sidans metod säger det.
* Sidan för hela kommunen får en tabell med en rad per behov och en kolumn
  per budget.
* Budgetarna 2024–2026 är lästa. Budgetarna 2021–2023 finns bara i
  Wayback Machine, som AI-agentens molnmiljö inte når, och står utan
  steget `klar` tills de läses
  ([#570](https://github.com/moggleif/kungsbackakommun/issues/570)).

### Consequences

* Bra, eftersom det syns hur året för varje behov flyttas mellan
  budgetarna, på alla sidor som visar lokalbehoven.
* Bra, eftersom ingen ny fil och ingen ny sorts kontroll behövs.
* Dåligt, eftersom kolumnen inte går att pröva mot poolens text. Den som
  vill kontrollera ett år får öppna PDF:en.
* Dåligt, eftersom läsningen görs om för hand varje juni.

### Confirmation

`tests/test_lokalbehov_kommunen.py` prövar att flera år prövas ett och ett
mot sidan, att ett värde som inte är årtal stoppar bygget och tabellen på
sidan för hela kommunen. Testet mot Kungsbackas fil prövar alla 108 steg
mot poolen.

## Pros and Cons of the Options

### A – Läsa kolumnen ur PDF:en

* Bra, eftersom positionen i PDF:en avgör kolumnen utan bedömning.
* Dåligt, eftersom läsningen görs utanför bygget.

### B – Konverteringen ger tabellerna kolumner

* Bra, eftersom poolens text då visar året och bygget kan pröva det.
* Dåligt, eftersom budgetarna i poolen inte konverteras om förrän
  omkonverteringen tas upp igen.

### C – En egen fil för lokalplanen

* Bra, eftersom alla rader i lokalplanen kunde stå med, också de utan
  behov i lokalbehovsfilen.
* Dåligt, eftersom det är en ny fil, en ny kontroll och en ny koppling
  för samma sak som steget `lokalplan` redan har.

### D – Året som värde på steget `lokalplan`

* Bra, eftersom ingen ny fas behövs.
* Dåligt, eftersom värdet på `lokalplan` redan är löpnumret, och ett steg
  med två sakuppgifter kan inte prövas och visas var för sig.

### E – En egen kolumn i lokalbehovsfilen

* Bra, eftersom året står bredvid löpnumret.
* Dåligt, eftersom alla spårfiler delar kolumnerna, och en kolumn för ett
  enda steg i ett enda spår bryter det gemensamma formatet.

## More Information

AI-agenten rekommenderade A i fas 0, och projektägaren har en stående
regel att arbetet går enligt rekommendationerna. Omprövas när
omkonverteringen tas upp igen: ger konverteringen då kryssen sina
kolumner (B), kan bygget pröva året mot poolens text.
