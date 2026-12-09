---
status: "accepted"
date: 2026-12-09
decision-makers: projektägaren
consulted: AI-agenten
---

# Korten länkar till punkten vars beslut steget är, och frågorna följs som interpellationerna

## Context and Problem Statement

Issue [#568](https://github.com/moggleif/kungsbackakommun/issues/568),
uppföljningen av [ADR-0141](0141-sammantradenas-sidor-lankas-till-varandra.md)
och [ADR-0142](0142-motioner-och-interpellationer-att-folja.md). En punkt
på sammanträdets sida länkar till korten på sidorna över tid, men ett
kort länkar inte tillbaka, så det går inte att gå från en motions kort
till fullmäktiges, styrelsens och nämndens punkter. På fullmäktiges
sidor säger nästan hälften av punkterna "ingen egen handling hittad",
fast det är val, anmälningar och information som aldrig har någon. 16
interpellationer saknar avsändare, eftersom bara anmälan gav den, och
frågorna till fullmäktige följs inte. Hur ska stegen på korten hitta sin
punkt, och hur ska resten lösas?

## Decision Drivers

* **Hellre ingen länk än fel länk**: ett steg ska bara länka till en
  punkt när det inte går att tveka om vilken.
* **Återanvänd** kopplingen mellan steg och paragrafer som korten redan
  har ([ADR-0078](0078-sammantradet-punkt-for-punkt-ur-kallelsen.md)), och
  punkternas adresser från ADR-0141.
* **Inget hårdkodat om en kommun**, inte heller rubrikernas ord.
* **Tomt är inte noll**: att en handling saknas ska sägas bara där den
  borde ha funnits.

## Considered Options

* A – Steget länkar till punkten när en enda paragraf täcker källans
  sida och paragrafen är beslutet för en enda punkt
* B – Steget länkar till punkterna för alla paragrafer som täcker sidan
* C – Steget länkar till punkten genom sakens diarienummer, alla punkter
  med numret

## Decision Outcome

Valt: A, eftersom det är samma koppling som korten redan har åt andra
hållet, och den bara länkar när paragrafen är entydig.

* `kortkoppling.tacker` lämnar paragraferna, inte bara deras
  diarienummer, och `kortkoppling.punkterna` ger punkten för varje källa
  som en paragraf täcker ensam. Punkternas adresser räknas när
  sammanträdenas sidor byggts, och följer med kommunens sammanhang till
  sidorna över tid, som byggs efter. Steget får efter källan länken
  "punkt N på sammanträdets sida".
* En punkt utan handling och utan förslag i kallelsens tabell säger att
  den inte har någon egen handling, och att punkter utan förslag ofta
  inte har det. Förslaget är det kallelsen själv säger, så ingen lista
  över rubrikord behövs.
* Slagets `avsandare` blir en följd av faser. Interpellationerna har
  avsändaren i alla faser, och varje rad i filen fick partiet ur sin
  paragraf, som bygget prövar.
* Frågorna blir ett eget slag, `fragor`, med interpellationernas faser
  utom `avskriven`, och står i "Att följa".

### Consequences

* Bra, eftersom man nu kan gå från en motions kort till punkterna i
  fullmäktige, styrelsen och nämnden, och tillbaka.
* Bra, eftersom "ingen egen handling hittad" nu bara står där en
  handling borde ha funnits, och därför är värd att titta på.
* Dåligt, eftersom en punkt utan förslag kan ha en handling som inte
  hittades: 2026 hade 32 svar på interpellationer och frågor utan förslag
  en handling och 2 inte. Kortet säger därför bara att sådana punkter
  ofta saknar en, inte att den inte väntas.
* Dåligt, eftersom ett steg på en sida där två paragrafer börjar inte
  länkar, fast det ofta är den första. I Kungsbackas spår gäller det 24
  av 3 300 steg med en paragraf i protokollet.
* Dåligt, eftersom länken bara finns för sammanträden med en sida, från
  2026 i Kungsbacka ([ADR-0113](0113-varje-sammantrade-med-kallelse-far-sin-sida.md)).

### Confirmation

`tests/test_kortkoppling.py` prövar att bara en källa som en paragraf
täcker ensam får sin punkt. `tests/test_sammantradets_kopplingar.py`
bygger en liten pool och prövar att kortets steg länkar till punkten på
det andra sammanträdets sida. `tests/test_sammantradessida.py` prövar de
två texterna för en punkt utan handling, och `tests/test_att_folja.py`
avsändaren ur svaret, frågornas del i "Att följa" och att varje rad i
Kungsbackas frågefil står på sin källas sida.

## Pros and Cons of the Options

### A – En paragraf som täcker sidan ensam

* Bra, eftersom samma regel som korten åt andra hållet gör att länkarna
  stämmer med varandra.
* Bra, eftersom ingen länk gissas.
* Dåligt, eftersom några få steg blir utan länk.

### B – Alla paragrafer som täcker sidan

* Bra, eftersom inget steg blir utan länk.
* Dåligt, eftersom ett steg då kan peka på en punkt som det inte gäller,
  och läsaren inte ser vilken länk som stämmer.

### C – Genom diarienumret

* Bra, eftersom också ett steg ur handlingarna kan få en punkt.
* Dåligt, eftersom stegen inte har något diarienummer; kortets nummer
  räknas ur stegens paragrafer, och ett kort kan ha flera nummer.
* Dåligt, eftersom ett steg då länkar till alla punkter med numret, inte
  till den det gäller.

## More Information

AI-agenten rekommenderade A, och projektägaren har en stående regel att
arbetet går enligt rekommendationerna.

För punkterna utan handling övervägdes också en lista över rubrikernas
första ord ("Val", "Anmälan", "Information") i kommunfilen, och att
räkna punkter utan diarienummer. Listan är en kommuns ord och glömmer
nya rubriker, och nästan alla punkter har ett diarienummer. Att
kallelsen inte har något förslag säger däremot själva källan. I
Kungsbackas fullmäktige 2026 hade 126 punkter varken förslag eller
handling; 3 hade förslag men ingen handling. Granskningen (fas 6) visade
att den första texten, "som väntat", var fel för ett svar på en
interpellation vars motsvarigheter vid samma sammanträde hade en
handling, så texten säger nu bara vad källan visar.

Granskningen påpekade också att ett svar har två partier på sidan,
ledamotens och ordförandens, så kontrollen av avsändaren i ett svar
släpper igenom fel av dem. Den prövar att partiet står på sidan, inte
vems det är, som för de andra spåren.

För avsändaren övervägdes att bara skriva den där anmälan saknas, och
att låta koden läsa partiet ur svarets text. Det första ger en fil där
samma kolumn betyder olika saker beroende på raden, och det andra
läser ett mönster som är Kungsbackas. Nu har alla steg värdet och
bygget prövar det mot sidan.

Frågorna kunde ha lagts i interpellationsfilen, men de är en annan form
(kortare, ingen avskrivning) och ska synas för sig i "Att följa". De
står som egna paragrafer i fullmäktiges protokoll, "Anmälan av fråga",
"Svar på fråga" och "Anmälan och svar på fråga", 18 paragrafer
2020–2026. Filen togs fram med samma slags engångsskript som
interpellationernas och checkas inte in.
