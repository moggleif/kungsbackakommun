---
status: "accepted"
date: 2026-12-08
decision-makers: projektägaren
consulted: AI-agenten
---

# En omdirigering tillbaka till samma adress med en kaka följs en gång, direkt

## Context and Problem Statement

Issue [#550](https://github.com/moggleif/kungsbackakommun/issues/550)
utgick från att Wayback Machine svarade 307 på `robots.txt` när 136
dokument inte gick att hämta i kalibreringen 2026-12-03
([ADR-0138](0138-kalibreringen-mater-ett-fryst-urval.md)). Det stämde
inte. Alla 136 dokumenten hade sin källa på `kungsbacka.se`, och alla 119
som gick att mäta kom från `web.archive.org`. Waybacks `robots.txt` svarar
i dag 404, alltså inga regler.

Samma 307 från `kungsbacka.se` har stoppat upptäckten i 19 av de 100
senaste nattkörningarna (oktober–december 2026), vid alla tider på dygnet.
Nattkörningen hoppar då över kommunens levande steg 2 (ADR-0061), och
dagens nya sammanträden kommer en körning senare. Nya försök efter 5, 10
och 20 sekunder hjälper inte: i kalibreringen svarade värden 307 i två
timmar.

Prov från 140 maskiner i GitHub Actions 2026-12-08 visade svaret. 8 av
dem, ungefär var sjuttonde, fick på varje anrop

```http
HTTP/1.1 307 Temporary Redirect
Set-Cookie: TSPD_101_R0=…; Max-Age=5; Path=/robots.txt
Location: /robots.txt
```

Det är bot-skyddet framför webbplatsen som prövar om klienten tar emot
kakor. Skickas kakan tillbaka direkt svarar samma adress 200, både för
`robots.txt` (`text/plain`) och för en PDF. Ska klienten klara provet?

## Decision Drivers

* **Artig hämtning** (AGENTS.md): vi säger vilka vi är, följer
  `robots.txt` och håller intervallet.
* **Inget hämtas utan att ha prövats mot `robots.txt`** (K10, ADR-0013).
* **Tomt är inte noll**: en körning som tappar dagens möten ska inte vara
  det normala.
* **Enkelhet**: ingen ny konfiguration och inget kakminne.

## Considered Options

* A – En 307 tillbaka till samma adress med en kaka följs en gång, direkt,
  med kakan
* B – Följa alla omdirigeringar på `robots.txt`, som RFC 9309 säger
* C – Inte följa, men ge felet ett eget namn och vänta längre
* D – Spara kakor i en kakburk för hela körningen

## Decision Outcome

Valt: A, eftersom det är det enda som tar bort stoppen utan att klienten
hämtar något annat än den adress den prövat.

* Svarar ett anrop 307 med en `Location` som är samma adress, efter
  procentavkodning, och sätter minst en kaka, görs samma anrop igen direkt med kakorna i `Cookie`.
  Det gäller `robots.txt` och alla andra adresser.
* Det andra anropet väntar inte intervallet, eftersom kakan bara gäller
  fem sekunder. Nästa anrop till värden väntar intervallet från det andra.
* Ett andra prov följs inte, och orsaken är `http-307` som förut. För
  `robots.txt` försöker ADR-0061 då igen.
* Kakan sparas inte.

### Consequences

* Bra, eftersom upptäckten inte längre stoppas av provet, och kommunens
  dokument går att hämta från de maskiner som får det.
* Bra, eftersom adressen är densamma: det som hämtas har prövats mot
  `robots.txt`, och User-Agent säger fortfarande vilka vi är.
* Dåligt, eftersom två anrop till samma värd kan ligga närmare än
  intervallet. Det andra är en del av samma hämtning, som i en webbläsare.
* Dåligt, eftersom klienten nu går igenom ett prov som bot-skyddet satt
  upp. Provet frågar bara om klienten tar emot kakor, inte vem den är.
  Stänger kommunen ute oss på annat sätt, med 403 eller i `robots.txt`,
  respekteras det som förut.
* Neutralt, eftersom ADR-0061 och ADR-0138 står kvar. ADR-0138 sade att
  307:an kom från Wayback och att de mätta dokumenten kom från kommunens
  webbplats. Det var tvärtom, och den har fått en redaktionell rättelse.

### Confirmation

`tests/test_kakprov.py` prövar att provet följs en gång med kakan och utan
väntan, på `robots.txt` och på en vanlig adress, att ett andra prov, en
annan adress och en 307 utan kaka inte följs, att en annan procentkodning
av samma adress räknas som samma, och att nästa anrop väntar intervallet
från det andra anropet. `tests/test_klient.py` prövar som förut att en omdirigering
till en annan adress inte följs. Nattkörningens sammanfattning visar om
`robots-http-307` försvinner.

## Pros and Cons of the Options

### A – Följ provet en gång

* Bra, eftersom bara samma adress hämtas igen.
* Bra, eftersom det är ett fåtal rader i klienten.
* Dåligt, eftersom intervallet inte hålls för det andra anropet.

### B – Följ alla omdirigeringar på `robots.txt`

* Bra, eftersom RFC 9309 säger att en läsare bör följa minst fem.
* Dåligt, eftersom dokumenten får samma prov, och de följs fortfarande
  inte. Upptäckten skulle klara `robots.txt` och sedan stoppas på
  källsidan.
* Dåligt, eftersom en omdirigering till en HTML-sida ger inga regler, och
  då hämtas allt (samma skäl som i ADR-0061).

### C – Eget felnamn och längre väntan

* Bra, eftersom inget följs.
* Dåligt, eftersom provet varar i timmar på samma maskin. En natt av fem
  tappar fortfarande dagens möten.

### D – En kakburk för hela körningen

* Bra, eftersom provet bara behöver klaras en gång per värd.
* Dåligt, eftersom kakan ändå gäller fem sekunder, så burken skulle bara
  bära gamla kakor.
* Dåligt, eftersom klienten då bär tillstånd mellan anrop, vilket den inte
  gör i dag.

## More Information

Agenten hittade orsaken genom att jämföra kalibreringens rapport med
dokumentens `kalla_url`: alla 136 som inte gick att hämta låg på
`kungsbacka.se`. Nattkörningarnas loggar sedan oktober har samma fel 19
gånger, alltid från `kungsbacka.se`, och aldrig från `web.archive.org`
efter 2026-12-03. Tre provkörningar i GitHub Actions, med 20, 60 och 60
maskiner, gav 0, 3 och 5 maskiner med provet. Inte en av dem klarade det
utan kakan, och alla fem som skickade kakan fick 200.

Kakan heter `TSPD_101_R0`, som i F5:s bot-skydd. Agenten övervägde om det
är att kringgå ett skydd. Provet frågar bara om klienten tar emot en kaka;
det döljer inte vem vi är, och webbplatsen har andra sätt att säga nej.
Projektägaren avgjorde frågan genom sin stående regel att arbetet går enligt
agentens rekommendation, och valde A.
