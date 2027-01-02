# Krav (beteenden)

Kraven beskriver hur det färdiga systemet fungerar, som Given/When/Then.
Varje krav får ett GitHub-issue när arbetet på det börjar.

## Syfte

Samla **alla** politiska handlingar och protokoll från kommunfullmäktige,
kommunstyrelsen och samtliga nämnder, så långt bakåt som möjligt, som text
och tabeller att bygga dataanalyser på. Kungsbacka först; fler kommuner ska
kunna läggas till utan kodändring.

## Nummer som används av Region Hallands repo

Region Hallands repo
[moggleif/regionhalland](https://github.com/moggleif/regionhalland) tar
sina krav ur den här serien. De här numren är upptagna där och används
inte här. Regionens krav står i dess PR-texter.

| Krav | Används i |
| ---- | --------- |
| K98  | [regionhalland PR #74](https://github.com/moggleif/regionhalland/pull/74) |
| K99  | [regionhalland PR #75](https://github.com/moggleif/regionhalland/pull/75) |
| K100 | [regionhalland PR #76](https://github.com/moggleif/regionhalland/pull/76) |
| K101 | [regionhalland PR #77](https://github.com/moggleif/regionhalland/pull/77) |
| K102 | [regionhalland PR #78](https://github.com/moggleif/regionhalland/pull/78) |
| K103 | [regionhalland PR #80](https://github.com/moggleif/regionhalland/pull/80) |
| K104 | [regionhalland PR #83](https://github.com/moggleif/regionhalland/pull/83) |
| K105 | [regionhalland PR #84](https://github.com/moggleif/regionhalland/pull/84) |
| K106 | [regionhalland PR #85](https://github.com/moggleif/regionhalland/pull/85) |
| K107 | [regionhalland PR #87](https://github.com/moggleif/regionhalland/pull/87) |
| K108 | [regionhalland PR #88](https://github.com/moggleif/regionhalland/pull/88) |
| K109 | [regionhalland PR #89](https://github.com/moggleif/regionhalland/pull/89) |
| K111 | [regionhalland PR #92](https://github.com/moggleif/regionhalland/pull/92) |
| K112 | [regionhalland PR #93](https://github.com/moggleif/regionhalland/pull/93) |

Ett nummer i tabellen är upptaget också om PR:en där stängs utan merge.
Ett nytt krav här tar numret efter det högsta i den här filen och i
tabellen.

## K1 — En kommun läggs till med konfiguration

- **Givet** att en kommun publicerar via en plattform som redan har en adapter
- **När** någon skriver `kommuner/<kommun>.toml` med organ, startadresser och
  filnamnsmönster
- **Så** hämtas och konverteras kommunens handlingar utan att någon kod ändras.
- **Givet** en konfiguration som inte följer schemat
- **När** körningen startar
- **Så** stoppas den innan något hämtas, med felet i sammanfattningen.

## K2 — Alla organ och dokumenttyper hittas

- **Givet** en kommuns konfiguration
- **När** upptäckten körs
- **Så** listas varje sammanträde för varje organ i konfigurationen, med
  kallelse, handlingar, protokoll och bilagor som separata dokument, var
  och ett med organ, datum, typ och källnyckel.
- **Givet** en rubrik, ett filnamn eller en sökväg som konfigurationen inte
  översätter till organ, datum och typ
- **När** upptäckten körs
- **Så** blir det ingen kandidat, och det nämns i körningens sammanfattning,
  utom en fil i ett samlingsmöte som inget mönster daterar (K114).
- **Givet** en fil som står på flera ställen i källan, till exempel under
  två sammanträden
- **När** upptäckten körs
- **Så** blir den en enda kandidat.
- **Givet** en källa som anger sammanträdets datum på två ställen, och de
  inte stämmer överens
- **När** upptäckten körs
- **Så** blir det ingen kandidat, och det nämns i körningens
  sammanfattning – om inte kommunens konfiguration har en rättelse för
  filens källnyckel. Då gäller rättelsens datum.
- **Givet** en fil i arkivets kopia av en mötessida vars filnamn har ett
  datum samma år som rubriken, mer än en vecka från rubrikens
- **När** upptäckten körs
- **Så** gäller filnamnets datum: filen står under ett annat möte. En
  vecka eller mindre, eller ett annat år, ger ingen kandidat som ovan
  ([#217](https://github.com/moggleif/kommunhandlingar/issues/217)).
- **Givet** ett datum med tvåsiffrigt år i ett filnamn eller en sökväg
- **När** upptäckten körs
- **Så** är året 2000-talets
  ([#217](https://github.com/moggleif/kommunhandlingar/issues/217)).

- **Givet** en kommunfil
- **När** upptäckten körs
- **Så** skrivs kandidatlistan till en arbetskatalog utanför repot, i den
  ordning K13 anger, och sammanfattningen visar antalet kandidater per
  organ och varje fil som inte blev kandidat, med orsak.
- **Givet** en källsida som inte går att hämta, eller en arbetskatalog i
  repot
- **När** upptäckten körs
- **Så** stoppas upptäckten med adressen och orsaken, och ingen
  kandidatlista skrivs. Vad körningen gör då står i K11; för arkivet
  gäller K16.

## K3 — Historiken hämtas så långt bakåt den finns

- **Givet** att kommunens webbplats bara visar de senaste åren
- **När** upptäckten körs
- **Så** prövas också de äldre källor konfigurationen anger (t.ex. Internet
  Archive och kommunens diarium), och varje dokument registreras med den
  källa det hittades i. Hur Internet Archive tas in står i K16.

## K4 — Varje dokument blir en Markdown-fil med härkomst

- **Givet** ett hämtat PDF-dokument
- **När** det konverteras
- **Så** skrivs en `.md` vars front matter anger varifrån originalet
  kom, vilket original det var, när det hämtades och konverterades, med
  vilka verktyg och med vilken kvalitet – och PDF:en raderas. Fälten står
  i [Front matter](03-ARKITEKTUR.md#front-matter).
- **Givet** text i PDF:en som Markdown annars läser som struktur, till
  exempel en rad som börjar med `1.`, `#` eller ett
  bindestreck och ett mellanslag, eller en adress
  inom `<…>`
- **När** dokumentet konverteras
- **Så** visar en Markdown-läsare (CommonMark med GFM:s tabeller) texten
  som den stod, utan listor, rubriker, länkar eller HTML som inte kommer
  från konverteringen, och varje `.md` som når `main` klarar
  Markdown-lint ([#65](https://github.com/moggleif/kommunhandlingar/issues/65)).
- **Givet** ett tal i textlagret med ett mellanslag som ligger över en av
  dess siffror, som i en PDF ur ett kalkylark
  (issue [#91](https://github.com/moggleif/kommunhandlingar/issues/91))
- **När** dokumentet konverteras
- **Så** står talet som på sidan, `476,7` och inte `4 76,7`.

## K5 — Tabeller blir CSV

- **Givet** ett dokument med tabeller
- **När** det konverteras
- **Så** skrivs varje tabell som går att läsa säkert som en CSV-fil
  bredvid dokumentets `.md`, med sidnummer, och tabellen syns också i
  Markdown-texten. Varje CSV går att föra tillbaka till sitt dokument,
  och därmed till dokumentets härkomst.
- **Givet** en tabell utan lodräta linjer, där varje rad är en etikett
  följd av tal, talen står i linje i kolumner och ingen etikett
  fortsätter på en rad som också har tal
- **Så** går den att läsa säkert och blir CSV som en tabell med linjer.
  Rubrikraderna ovanför följer med när varje rubrik står över sin
  kolumn; annars står de kvar i texten.
- **Givet** en sådan tabell med en eller två rader med bara en etikett
  mellan talraderna, som en avsnittsrubrik eller en etikett som fortsätter
  på nästa rad, med en etikett som fortsätter under den sista raden,
  eller med en rubrikrad med bara årtal
  (issue [#93](https://github.com/moggleif/kommunhandlingar/issues/93))
- **Så** blir den en CSV, inte flera: en avsnittsrubrik blir en rad med
  tomma celler, en fortsättning fogas till etiketten ovanför, och årtalen
  blir tabellens rubrikrad.
- **Givet** en sådan tabell där en rad eller rubriken står upp till fyra
  teckenhöjder från raden intill, med en sidfot med sidnummer strax
  under, eller med en rubrikrad med årtal direkt ovanför sig och en
  tabell ovanför den
  (issue [#117](https://github.com/moggleif/kommunhandlingar/issues/117))
- **Så** blir den en CSV utan sidfoten, med rubriken överst när den står
  över kolumnerna, och tabellen ovanför blir en egen CSV.
- **Givet** en sådan tabell vars rubriker står centrerade över
  kolumnerna, spänner över flera kolumner eller står på två textrader,
  som `Netto-⏎anslag`
  (issue [#123](https://github.com/moggleif/kommunhandlingar/issues/123))
- **Så** följer rubriken med överst i CSV:n: en rubrik över flera
  kolumner står i den första av dem, och textraderna i en cell fogas
  ihop. Går det inte att avgöra vilka kolumner en rubrik spänner över,
  för att den inte står mitt emellan två lodräta linjer, står rubriken
  kvar i texten.
- **Givet** en tabell med linjer där en cell rymmer mer än ett tal,
  därför att en rad saknar de lodräta linjer som tabellens andra rader
  har, därför att en vågrät linje saknas mellan rader vars text står på
  samma höjd i varje cell, eller därför att tal står i linje rad efter
  rad utan lodrät linje emellan
  ([#95](https://github.com/moggleif/kommunhandlingar/issues/95))
- **Så** delas den efter linjerna i de andra raderna, efter talen i
  linje och efter textraderna (issue [#60](https://github.com/moggleif/kommunhandlingar/issues/60)),
  och blir CSV med varje tal i en egen cell. En rubrik och ett värde i
  samma cell blir en rubrikrad och en värderad.
- **Givet** en tabell med linjer där en cell rymmer mer än ett tal och
  inte går att dela så, till exempel för att etiketten står mitt emellan
  två tal, en text går över en linje eller en etikett fortsätter på
  nästa rad (issue [#97](https://github.com/moggleif/kommunhandlingar/issues/97))
- **Så** går den inte att läsa säkert med linjerna som cellgränser. Det
  som inte går att läsa som en tabell utan lodräta linjer står kvar i
  sidans text, och står en siffra ur tabellen där märks sidan
  `tabell-osaker`.
- **Givet** ett rutnät av linjer utan text, som stödlinjerna i ett
  diagram
- **Så** blir det ingen tabell och ingen CSV
  (issue [#100](https://github.com/moggleif/kommunhandlingar/issues/100)).
- **Givet** en tabell som inte går att läsa säkert
- **Så** märks den som osäker i stället för att sparas som om den vore riktig:
  den blir ingen CSV, och sidan märks `tabell-osaker`. Står den i texten
  som rader med flera tal står den i Markdown märkt som osäker tabell.
  En tabell på en sida som lästs med OCR blir aldrig CSV, och sidan
  behåller sin OCR-märkning.
- **Givet** en tabell med linjer där linjerna bara ramar in en del av
  tabellen, så att tal i den står utanför dem på samma höjd
  (issue [#90](https://github.com/moggleif/kommunhandlingar/issues/90))
- **Så** blir delen ingen CSV med tal utan etiketter, utan tabellen
  prövas som en tabell utan lodräta linjer, och blir den ingen tabell
  märks sidan `tabell-osaker`.
- **Givet** minst tre rader utanför de tabeller som lästs säkert, var och
  en med minst två tal som inte är årtal, där en rad står i linje med
  minst två av de andra, till exempel en tabell i en spalt bredvid löptext
  (issue [#92](https://github.com/moggleif/kommunhandlingar/issues/92))
- **Så** märks sidan `tabell-osaker`, också när raderna inte står som en
  osäker tabell i texten.

## K6 — Det som inte gick att hämta eller konvertera syns

- **Givet** ett dokument som inte gick att konvertera, helt eller delvis
- **När** konverteringen är klar
- **Så** finns ändå en `.md` med metadata, kvalitetsnivå per dokument och
  per sida, och status – dokumentet utelämnas aldrig.

- **Givet** en sida som behöver OCR – en skanning, en sida med grafik men
  utan tecken, eller en sida där textlagret är oläsligt
- **När** dokumentet konverteras
- **Så** läses sidan med OCR och märks `ocr`. Når OCR inte
  säkerhetströskeln får sidan sina säkra rader enligt K73, eller märks
  `bild` eller `tom` enligt K72 eller `ointressant` enligt K73, och ingen
  annan text från den skrivs.

- **Givet** en sida vars tal inte är bekräftade – en sida som lästs med
  OCR och vars tal väg H inte bekräftat (K85), en sida som inte gick att
  konvertera, ett textlager med oläsliga
  tecken, eller ett textlager med text på högkant inne i en tabell eller
  text ritad ovanpå annan text (issue
  [#119](https://github.com/moggleif/kommunhandlingar/issues/119))
- **När** dokumentet konverteras
- **Så** listas sidan bland dokumentets sidor med obekräftade tal. Text
  och tal märks var för sig: talen på en sida går att använda som data
  när sidan inte står i listan, oavsett textens kvalitet, och alla
  dokumentets tal när listan är tom.

- **Givet** ett textlager där text på högkant utan siffror står bara
  utanför tabellerna, som en axeltitel, och resten av sidan går att läsa
  i ordning (issue
  [#399](https://github.com/moggleif/kungsbackakommun/issues/399))
- **När** dokumentet konverteras
- **Så** står sidan inte bland sidorna med obekräftade tal, eftersom
  texten på högkant läses för sig enligt K41.

- **Givet** ett textlager med en siffra på högkant var som helst, eller
  text på högkant som ändrar hur resten av sidan läses: dess kvalitet,
  tabeller, talrader, figur, raderna kring tabellerna eller text
- **När** dokumentet konverteras
- **Så** står sidan bland sidorna med obekräftade tal.

- **Givet** ett textlager med text som står snett eller upp och ned, som
  ett gatunamn eller ett mått på en karta (issue
  [#401](https://github.com/moggleif/kungsbackakommun/issues/401))
- **När** dokumentet konverteras
- **Så** räknas den som text på högkant: den står inte inne i sidans
  text utan sist på sidan, och en siffra i den ger sidan obekräftade
  tal, så att `73` upp och ned aldrig blir ett bekräftat `37`.

- **Givet** ett textlager med styrtecken, till exempel NUL där en
  punktlistas tecken skulle stå
- **När** dokumentet konverteras
- **Så** skrivs varje styrtecken utom radbrytning, vagnretur och tabb som
  ersättningstecknet `�`, i text och tabeller, så att `.md` och CSV
  alltid är text (issue [#257](https://github.com/moggleif/kommunhandlingar/issues/257)).

- **Givet** en fil som inte går att öppna som PDF – lösenordsskyddad,
  trasig eller inte en PDF alls
- **När** konverteringen försöker
- **Så** skrivs en `.md` med kvalitet `ej-konverterad` och orsaken i `fel`.

- **Givet** ett dokument där sidorna fått olika kvalitet
- **När** konverteringen är klar
- **Så** är dokumentets kvalitet den som den sämsta sidan ger.

- **Givet** ett dokument som upptäckten hittat men som inte gick att hämta
  (till exempel 404, avbruten anslutning eller en kapad Wayback-kopia)
- **När** försöket är gjort
- **Så** skrivs en `.md` med metadata, kvalitet `ej-hamtad`, tid för
  försöket och orsaken – om dokumentet inte redan har en fullständig
  `.md`. En fullständig `.md` lämnas orörd. Nästa körning försöker igen;
  misslyckas den med samma orsak och samma adress ändras ingenting, annars
  skrivs `ej-hamtad`-filen om.

## K7 — Luckor redovisas

Luckorna räknas fram ur poolen när webbplatsen byggs och lagras inte
([ADR-0020](decisions/0020-luckor-raknas-fram-lagras-inte.md)).

- **Givet** ett sammanträde med minst ett dokument i poolen, vars datum
  har passerat när webbplatsen byggs
- **När** det saknar både kallelse och handlingar, eller protokoll, och
  organet har den typen vid något annat sammanträde
- **Så** redovisas sammanträdet som en lucka på statussidan, med det som
  saknas, organets källor i kommunfilen och när sidan byggdes.
- **Givet** ett organ som läses på Formpipe Meetings Plus (K57)
- **När** statussidan byggs
- **Så** står organets sida på plattformen bland källorna, som
  "organets sida på Meetings Plus".

- **Givet** ett sammanträde med en kallelse men inga handlingar, eller
  tvärtom
- **När** webbplatsen byggs
- **Så** är det ingen lucka: kallelsen och handlingarna publiceras ofta
  som en fil, under endera namnet.

- **Givet** ett sammanträde som hölls för färre än 21 dagar sedan
- **När** dess protokoll saknas
- **Så** är det ingen lucka: protokollet kan vänta på justering.

- **Givet** ett sammanträde utan något dokument i poolen, eller ett
  dokument som är `ej-hamtad`
- **När** webbplatsen byggs
- **Så** är det ingen lucka. Mötet går inte att skilja från ett inställt,
  och ett `ej-hamtad` finns och syns under kvalitet (K6).

- **Givet** en bilaga som bara finns vid vissa sammanträden
- **När** webbplatsen byggs
- **Så** är dess frånvaro ingen lucka.

- **Givet** ett år mellan ett organs första och sista dokument i poolen,
  utan något dokument från organet
- **När** webbplatsen byggs
- **Så** står året under organet på statussidan, som ett år utan
  dokument ([#217](https://github.com/moggleif/kommunhandlingar/issues/217)).

## K8 — Körningen är inkrementell och kan avbrytas

- **Givet** att en källnyckel redan finns i poolen som ett dokuments
  `kallnyckel`, med samma `kalla_url` som upptäckten anger och utan
  kvalitet `ej-hamtad`, och, när kommunfilen har `omkonvertera = true`,
  som ingen version efter den i `pipeline` kan ändra (K86) eller med ett
  datum i `granskad` (K34)
- **När** en ny körning startas
- **Så** hämtas filen inte, och dokumentets `.md` lämnas orörd.

- **Givet** att en källnyckel finns i ett dokuments `tidigare_kallnycklar`
- **När** en ny körning hittar den
- **Så** känns den igen som samma dokument, hämtas inte, och ersätter inte
  den nyare källnyckeln.

- **Givet** en kandidat som är en kopia från en ögonblicksbild tagen före
  versionen som står i poolen för samma källnyckel – före ögonblicksbilden
  i `kalla_url` när den är en arkivkopia, annars före `hamtad` – och
  dokumentet inte har kvalitet `ej-hamtad`
- **När** en ny körning hittar den
- **Så** hämtas den inte; en äldre kopia ersätter aldrig en nyare version.

- **Givet** en källnyckel som inte finns i poolen, eller en ny `kalla_url`
  för en källnyckel som finns, eller ett dokument med kvalitet `ej-hamtad`
- **När** körningen når det
- **Så** hämtas och konverteras filen. Ett nytt dokument skrivs enligt K4
  och K6, en ny adress för ett befintligt dokument enligt K9, och ett
  dokument med `ej-hamtad` som nu går att hämta skrivs som en fullständig
  `.md` på samma sökväg.

- **Givet** en kommunfil med `omkonvertera = true`, ett fullständigt
  dokument som inte är granskat (K34) och som en version efter den i dess
  `pipeline`, fram till den som körs, kan ändra (K86), och en kandidat
  med samma källnyckel och samma `kalla_url`
- **När** körningen når kandidaten
- **Så** hämtas filen och konverteras om. Är sha256 densamma skrivs
  dokumentet om på samma sökväg med den nya versionens text, tabeller och
  fält, och sammanfattningen räknar det som "konverterad om". Är sha256
  en annan blir det en ny version enligt K9. Går filen inte att hämta står
  den gamla `.md` orörd, och nästa körning försöker igen.

- **Givet** att en körning avbryts mitt i
- **När** nästa körning startas
- **Så** finns ingen PDF i repot och ingen halvskriven `.md`, och nästa
  körning gör färdigt det som återstår.

## K9 — Ändrade dokument blir nya versioner

- **Givet** att kommunen byter ut en fil som redan finns i poolen, under
  ny adress eller nytt filnamn med samma källnyckel
- **När** nästa körning hittar den nya filen
- **Så** konverteras den nya versionen och skrivs över den gamla på samma
  sökväg, och git-historiken visar vad som ändrats.

- **Givet** att den nya versionen inte går att konvertera
- **När** konverteringen är klar
- **Så** skrivs den ändå över den gamla, med ny `kalla_url`, ny sha256 och
  kvaliteten den fick (K6), och git-historiken behåller den gamla texten.

- **Givet** att filen under en ny adress har samma källnyckel och samma
  sha256 som den som redan finns
- **När** nästa körning hittar den
- **Så** uppdateras bara `kalla_url`, och texten konverteras inte om, om
  inte kommunfilen har `omkonvertera = true` och en version efter den i
  dokumentets `pipeline`, fram till den som körs, kan ändra dokumentet
  (K86); då konverteras det om som i K8.

- **Givet** att kommunen publicerar en fil under en ny källnyckel på ett
  dokuments plats, och den gamla källnyckeln inte längre finns i källan
- **När** nästa körning hittar den
- **Så** blir den en ny version av samma dokument på samma sökväg, och den
  gamla källnyckeln sparas i front matter.

## K10 — Hämtningen är artig

- **Givet** vilken källa som helst
- **När** något hämtas
- **Så** följs `robots.txt`, User-Agent anger vem vi är och hur vi nås,
  anropen till samma värd ligger minst det konfigurerade intervallet isär,
  och 429/5xx leder till att körningen väntar och backar.
- **Givet** en adress som `robots.txt` stänger, för vår User-Agent eller
  för alla
- **När** den ska hämtas
- **Så** hämtas den inte, och orsaken är `robots`.
- **Givet** en värd vars `robots.txt` svarar 4xx, utom 429
- **När** något ska hämtas från den
- **Så** gäller inga begränsningar utöver intervallet.
- **Givet** en värd vars `robots.txt` inte går att hämta, efter de nya
  försöken
- **När** något ska hämtas från den
- **Så** hämtas ingenting från värden, och orsaken är `robots-` och felet.
  Nästa adress på värden prövar `robots.txt` igen
  ([#215](https://github.com/moggleif/kommunhandlingar/issues/215)).
- **Givet** en `robots.txt` som svarar med en omdirigering, eller en värd
  som inte går att nå när `robots.txt` hämtas
- **När** det sker
- **Så** görs nya försök som vid 429 och 5xx, och omdirigeringen följs
  inte.
- **Givet** ett anrop som får 429 eller 5xx, som inte får något svar
  inom tidsgränsen, eller där servern stänger anslutningen eller bryter av
  svaret
- **När** det sker
- **Så** görs ett nytt försök efter en väntan som fördubblas för varje
  försök, eller efter den tid `Retry-After` anger, högst fem minuter, och
  efter det sista försöket är orsaken svaret eller felet.
- **Givet** ett anrop som får en annan 4xx än 429, eller en omdirigering
  utom på `robots.txt`
- **När** det sker
- **Så** görs inget nytt försök, omdirigeringen följs inte, och orsaken är
  `http-` och statuskoden. Undantaget är en omdirigering tillbaka till
  samma adress med en kaka (K116).
- **Givet** en server som inte går att nå, utom när `robots.txt` hämtas,
  eller en sida i en teckenkodning som inte går att läsa
- **När** något hämtas
- **Så** görs inget nytt försök, och orsaken är `anslutning` respektive
  `teckenkodning`.

## K11 — Bara kontrollerade delar av en körning når poolen

- **Givet** en körning, schemalagd eller startad för hand
- **När** dess tidsbudget är slut
- **Så** startar den inget nytt dokument, gör färdigt det den håller på
  med om det hinner bli klart före budgetens hårda gräns och lägger det
  annars åt sidan utan att något av det blir kvar, och checkar in det som
  är klart; nästa körning fortsätter med resten, och ett dokument som
  lagts åt sidan syns i körningens sammanfattning.

- **Givet** en körning som hämtar längre än 15 minuter
- **När** en del av steg 2 har gått i 15 minuter
- **Så** gör den färdigt dokumentet den håller på med, och det klara
  kontrolleras och checkas in innan nästa del börjar, så att ett fel
  kostar högst en del; en runner som går förlorad, eller en körning som
  avbryts för hand, kostar allt jobbet checkat in (ADR-0118)
  ([ADR-0088](decisions/0088-nattkorningen-sparar-var-femtonde-minut.md)).
- **Givet** en kandidat som redan provats i en tidigare del av samma
  körning, också om den inte gick att hämta eller konvertera
- **När** nästa del börjar
- **Så** provas den inte igen förrän i nästa körning.

- **Givet** en körning som har ändrat något
- **När** den ska checka in
- **Så** körs datakontrollerna först, och bara om de går igenom checkas
  ändringen in, på en egen gren som en commit per del som bara rör filer
  under `data/`, `versioner/` (K53) och `hamtningslage/` (K125);
  den når `main` genom en PR där samma kontroller körs igen
  (ADR-0015).

- **Givet** en körning som har checkat in något, i ett repo med en token
  för körningen
- **När** körningen slutar, också om den fallit efter en incheckad del
- **Så** har den pushat sin gren (K95) och öppnat en PR från grenen som mergas av sig själv när
  kontrollerna gått igenom; utan token säger sammanfattningen att någon
  ska öppna PR:en (ADR-0052,
  [#163](https://github.com/moggleif/kommunhandlingar/issues/163)).

- **Givet** en körning vars resultat inte klarar datakontrollerna, som
  stoppas av ett oväntat fel, eller som avbryts innan den checkat in
- **När** den slutar
- **Så** ändras ingenting i poolen utom de delar som sparats före felet,
  körningen syns som misslyckad, och nästa körning börjar från `main` som
  den är.

- **Givet** en körning där upptäckten i en kommuns levande källor stoppas
  för att en källsida inte går att hämta (K2)
- **När** det sker
- **Så** hämtas ingenting ur kommunens levande källor i den körningen,
  arkivet körs ändå, det som hämtats kontrolleras och checkas in,
  sammanfattningen visar adressen och orsaken och att det levande hoppades
  över, och nästa körning försöker igen. Varje annat fel i upptäckten
  stoppar körningen som ett oväntat fel ([#215](https://github.com/moggleif/kommunhandlingar/issues/215)).

- **Givet** att en körning redan pågår
- **När** en till startas, schemalagd eller för hand
- **Så** körs de aldrig samtidigt: den nya väntar tills den första är
  klar, och en start som väntar ersätts av en senare start.

## K12 — Det som en gång tagits in tas inte bort

- **Givet** ett dokument i poolen vars källnyckel och plats ingen kandidat
  har, för att kommunen tagit bort det eller för att källan inte visar så
  långt bakåt
- **När** en ny körning är klar
- **Så** står dokumentets `.md` och tabeller kvar, också när dokumentet
  har kvalitet `ej-hamtad`, och de ändras bara när personuppgifter i dem
  maskas (K17).

## K13 — Kandidaterna hämtas i en bestämd ordning

- **Givet** en kandidatlista för en kommun
- **När** hämtningen börjar
- **Så** tas kandidaterna organ för organ, i den ordning organen står i
  kommunens konfiguration; inom ett organ protokoll, kallelser, bilagor
  och sist handlingar; inom varje typ det äldsta sammanträdet först; och
  vid lika värden i källnyckelns ordning. Kandidater som bara ska
  konverteras om (K8) tas efter alla andra i samma kandidatlista, i samma
  ordning sinsemellan.

- **Givet** samma kandidatlista i en annan upptäcktsordning
- **När** hämtningen börjar
- **Så** tas kandidaterna i samma ordning.

- **Givet** en kandidatlista ur ett arkiv (K16), eller kandidaterna från
  Meetings Plus (K57) efter övriga levande kandidater
- **När** hämtningen börjar
- **Så** tas det nyaste sammanträdet först, för alla organ samtidigt; vid
  samma datum organ och typ som ovan, och sist i källnyckelns ordning.

## K14 — Webbplatsen visar vad poolen innehåller

- **Givet** en kommunfil och poolens dokument under `data/<kommun>/`
- **När** webbplatsen byggs
- **Så** har kommunen en statussida med en rad per organ, i den ordning
  organen står i kommunfilen, med antal sammanträden och antal dokument
  av varje typ.
- **Givet** ett organ i kommunfilen som inte har något dokument i poolen
- **När** webbplatsen byggs
- **Så** står organet med på statussidan, märkt "inget hämtat än".
- **Givet** dokument med olika kvalitet
- **När** webbplatsen byggs
- **Så** visar statussidan för varje organ antal dokument på varje
  kvalitetsnivå och antal sidor med obekräftade tal.
- **Givet** dokument med olika sidkvalitet
- **När** webbplatsen byggs
- **Så** står överst på statussidan hur många av kommunens sidor som har
  känd inläsning och andelen i procent (K73), och för varje organ antal
  sidor av varje sidkvalitet och organets andel känd inläsning.
- **Givet** ett dokument vars organ inte står i kommunfilen, eller vars typ
  eller kvalitet inte finns i schemat
- **När** webbplatsen byggs
- **Så** stoppas bygget med dokumentets filnamn, i stället för att
  dokumentet utelämnas tyst ur tabellerna.
- **Givet** en ändring på `main`
- **När** den har checkats in
- **Så** byggs webbplatsen om och publiceras på GitHub Pages, och varje
  sida säger när den byggdes.
- **Givet** en sida på webbplatsen
- **När** den visas
- **Så** har den samma meny (K39) och en sidfot som länkar till repot.
- **Givet** en sida på webbplatsen och en skärm 320 punkter bred eller mer
- **När** den visas
- **Så** går sidan aldrig att rulla i sidled: en bred tabell rullar i sin
  egen ruta, och långa adresser och ord i rubrikerna bryts.
- **Givet** en pool i ett eget datarepo, som Region Hallands (ADR-0080)
- **När** webbplatsen byggs
- **Så** länkar sidfoten både datarepot och kommunhandlingar, och sidornas
  länkar till arkitekturen, ADR:erna och Bidra går till kommunhandlingar,
  där dokumentationen finns.

## K15 — Figurer märks och kan tolkas

- **Givet** en sida som kan ha ett diagram, en karta, ett schema eller
  en bild
- **När** dokumentet konverteras
- **Så** står sidan i dokumentets `figurer`. En liten logotyp eller ett
  vapen räknas inte, och en sida för mycket är bättre än en för lite.
- **Givet** poolen
- **När** arbetslistan tas fram
- **Så** står varje dokument med sidor i `figurer` som inte står i
  `tolkade`, med de sidorna.
- **Givet** ett dokument i arbetslistan
- **När** dess sidor ska tolkas
- **Så** hämtas originalet på nytt, och sidorna renderas bara om
  originalet har samma sha256 som när det konverterades. PDF:en raderas
  efteråt.
- **Givet** ett diagram vars tal står utskrivna
- **När** sidan tolkas
- **Så** blir talen en tolkad CSV, `<sida>-<nr>.tolkad.csv`. Varje tal i
  den står också i sidans text; ett tal som bara går att läsa av mot en
  axel tas inte med.
- **Givet** ett schema eller ett flöde
- **När** sidan tolkas
- **Så** blir det ett Mermaid-diagram sist på sidan.
- **Givet** en karta, ett foto eller ett diagram utan utskrivna tal
- **När** sidan tolkas
- **Så** blir det en kort beskrivning sist på sidan.
- **Givet** en tolkad sida
- **När** tolkningen är klar
- **Så** står sidan i `tolkade`, och tolkningen står sist på sidan, märkt
  som tolkad, med vem som tolkade och när.
- **Givet** ett tolkat dokument
- **När** det konverteras om
- **Så** försvinner tolkningarna, och sidorna står i arbetslistan igen.
- **Givet** en tolkad CSV med ett tal som inte står i sidans text, eller
  siffror som inte är ett helt tal och inte står ordagrant i sidans
  text, eller på en sida som inte står i `tolkade`; eller en sida i
  `tolkade` utan precis en tolkning med modell och datum, en tolkning
  på en sida som inte står där, eller ett tolkat dokument där en sida
  står två gånger; eller `tolkade` som inte är sidor ur `figurer`, i
  ordning, `figurer` med en sida som inte finns, eller det ena av dem
  `null` men inte det andra
- **När** datakontrollen körs
- **Så** faller den.

## K16 — Internet Archive fyller luckor, sist i körningen

Issues: [#51](https://github.com/moggleif/kommunhandlingar/issues/51) och
[#87](https://github.com/moggleif/kommunhandlingar/issues/87), som slår på
arkivet per organ.

- **Givet** en källa vars konfiguration anger arkivet för ett eller flera
  organ
- **När** körningen har försökt varje kandidat ur de levande källorna, i
  alla kommuner, inom tidsbudgeten
- **Så** upptäcks och hämtas arkivets kopior av de organens filer. Ett
  `ej-hamtad` räknas som försökt.
- **Givet** ett organ i källan som konfigurationen inte anger för arkivet
- **När** arkivet upptäcks
- **Så** läses organets mötessida inte ur arkivet.
- **Givet** att den levande hämtningen har nått tidsbudgetens mjuka gräns
- **När** arkivet står på tur
- **Så** frågas arkivet inte, och nästa körning försöker igen.
- **Givet** att tidsbudgetens hårda gräns nås medan arkivet upptäcks
- **När** gränsen nås
- **Så** avbryts upptäckten, arkivets lista blir tom, och det som hämtats
  från de levande källorna checkas in.
- **Givet** en fråga till arkivet som inte besvaras, efter de nya försöken
  i K10
- **När** arkivet upptäcks
- **Så** hoppas frågan över och nämns i sammanfattningen; körningen går
  vidare, och det som hämtats checkas in.
- **Givet** en mötessida som arkivet inte har någon kopia av
- **När** arkivet upptäcks
- **Så** nämns den i sammanfattningen.
- **Givet** en källnyckel som finns i poolen utan kvalitet `ej-hamtad`, en
  plats som har ett dokument från en levande källa, eller en plats vars
  dokument ur arkivet har en källnyckel som inte finns i arkivets
  kandidatlista
- **När** en kandidat ur arkivet för den källnyckeln eller platsen tas
- **Så** hämtas den inte, och dokumentet i poolen lämnas orört. Ett
  misslyckat försök ur arkivet från en annan plattform är ett undantag
  (K23), och ett dokument ur arkivet som en senare version av poolen kan
  ändra ett annat (K52, K86).
- **Givet** flera versioner och kopior av samma fil i arkivet
- **När** arkivet upptäcks
- **Så** blir den nyaste versionen kandidat, med den största kopian och vid
  lika storlek den äldsta; samma arkiv ger samma val varje gång.
- **Givet** en fil på en arkiverad mötessida som arkivet inte har någon
  kopia av
- **När** arkivet upptäcks
- **Så** blir det ingen kandidat, och det nämns i sammanfattningen.
- **Givet** en hämtad kopia ur arkivet som saknar `%%EOF` bland sina sista
  1 024 byte
- **När** den har hämtats
- **Så** blir dokumentet `ej-hamtad` med `fel: kapad` (K6).
- **Givet** ett `ej-hamtad` från en levande källa
- **När** arkivets kopia av samma källnyckel inte heller går att hämta
- **Så** lämnas dokumentets `.md` orörd.

## K17 — Personuppgifter maskas

Issue: [#63](https://github.com/moggleif/kommunhandlingar/issues/63).
Vilka mönster som räknas står i
[Personuppgifter](03-ARKITEKTUR.md#personuppgifter).

- **Givet** ett personnummer, ett mobilnummer, en e-postadress eller en
  gatuadress med postnummer i ett dokuments text eller tabeller
- **När** dokumentet konverteras
- **Så** står en markör i dess ställe, till exempel
  `(personnummer borttaget)`, i både `.md` och CSV, och resten av raden
  och cellen står som förut.
- **Givet** ett tal i en tabell eller i löptext som inte är någon av
  uppgifterna ovan, till exempel ett belopp, ett diarienummer, ett datum
  eller ett organisationsnummer
- **När** dokumentet konverteras
- **Så** står talet kvar som det stod.
- **Givet** förtroendevaldas, tjänstepersoners och enskildas namn, och
  fasta telefonnummer
- **När** dokumentet konverteras
- **Så** står de kvar.
- **Givet** ett dokument i poolen som skrivits av en äldre version
- **När** maskningen körs på poolen
- **Så** maskas texten och tabellerna på samma sätt utan att PDF:en
  hämtas, och en andra körning ändrar ingenting.
- **Givet** en fil i `data/` som innehåller en uppgift som skulle ha
  maskats
- **När** datakontrollen körs (K11)
- **Så** faller den och anger filen, så att uppgiften inte når `main`.

## K18 — Poolens dokument går att läsa på webbplatsen

- **Givet** ett organ i kommunfilen
- **När** webbplatsen byggs
- **Så** har organet en sida som listar dess sammanträden per år, med det
  nyaste först, och varje sammanträdes dokument med typ och kvalitet.
  Statussidan länkar till organets sida.
- **Givet** ett sammanträde med en lucka (K7)
- **När** webbplatsen byggs
- **Så** står det som saknas vid sammanträdet på organets sida.
- **Givet** ett dokument i poolen
- **När** webbplatsen byggs
- **Så** har det en sida som visar härkomsten ur front matter, med källan
  som länk och en länk till `.md` i repot, och sedan texten sida för sida,
  om inte kommunfilens `sidor_med_text` säger annat. Scenarierna om
  dokumentets sidor och tabeller nedan gäller ett dokument som visar
  texten.
- **Givet** en kommunfil med `sidor_med_text` och ett dokument vars typ
  inte står där
- **När** webbplatsen byggs
- **Så** visar dokumentets sida härkomsten, med sidorna i
  `tal_obekraftade` som text, och en länk till `.md` i repot, men inte
  texten. Så ryms en stor pool under GitHub Pages gräns på 1 GB
  (ADR-0080).
- **Givet** en sida i dokumentet
- **När** dokumentets sida visas
- **Så** har den en egen rubrik med sin kvalitet, och en sida i
  `tal_obekraftade` märks i text vid rubriken.
- **Givet** en säker tabell
- **När** dokumentets sida visas
- **Så** står den som tabell med en länk till sin CSV, och CSV:n går att
  hämta från webbplatsen.
- **Givet** en osäker tabell
- **När** dokumentets sida visas
- **Så** står den med uppställningen kvar, märkt i text som osäker.
- **Givet** ett dokument som inte gick att hämta (`ej-hamtad`)
- **När** webbplatsen byggs
- **Så** har det en sida och en rad på organets sida som visar felet och
  källan, så att det inte döljs (K6).
- **Givet** text ur poolen som ser ut som HTML
- **När** webbplatsen byggs
- **Så** visas den som text och blir aldrig markup.

## K19 — En tabell som fortsätter på nästa sida blir en tabell

Issue: [#62](https://github.com/moggleif/kommunhandlingar/issues/62).
Vad som räknas som en fortsättning står i
[Tabeller över flera sidor](03-ARKITEKTUR.md#tabeller-över-flera-sidor).

- **Givet** en säker tabell sist på en sida, som slutar längst ner och
  fortsätter först på nästa sida, med samma kolumner och bara sidhuvud,
  sidfot eller sidnummer emellan
- **När** dokumentet konverteras
- **Så** blir delarna en CSV, vars namn anger första och sista sidan, och
  tabellen står en gång i Markdown-texten, efter första sidans text.
- **Givet** en fortsättning vars första rad är exakt lika med tabellens
  första rad
- **När** delarna slås ihop
- **Så** står raden bara en gång, överst.
- **Givet** en rad som brutits vid sidslutet, så att en del står på
  vardera sidan
- **När** delarna slås ihop
- **Så** står delarna kvar som två rader; inga celler slås ihop.
- **Givet** två tabeller på varsin sida med löptext, en rubrik, en
  fotnot eller en summa emellan i sidans text, med olika kolumner, där
  den första slutar mitt på sidan, där någon av sidorna är läst med OCR,
  eller där bara den ena sidans tal är obekräftade
- **När** dokumentet konverteras
- **Så** förblir de två tabeller, som förut.
- **Givet** en rad i sidans översta eller nedersta tiondel som står på
  samma höjd på minst tre sidor, med samma text när siffrorna inte
  räknas
- **När** dokumentet konverteras
- **Så** räknas den som sidhuvud eller sidfot och skiljer inte två
  tabeller åt, också när den är en rubrik, en summa eller en fotnot.
- **Givet** en tabell som slagits ihop
- **När** datakontrollen körs (K11)
- **Så** prövas att varje sida i spannet finns och är läst ur textlagret,
  och att ingen annan tabell börjar inne i spannet eller har samma
  första sida och nummer.

## K20 — Konverteringen mäts mot ett facit

Issue: [#61](https://github.com/moggleif/kommunhandlingar/issues/61).
Urvalet, facits format och måtten står i
[Facit för konverteringen](03-ARKITEKTUR.md#facit-för-konverteringen).

- **Givet** ett urval av sidor ur riktiga handlingar med budget, bokslut,
  protokoll, en sida som bara är en bild, tabeller med och utan linjer och
  en tabell över två sidor, och ett facit för varje sida där tabellerna och
  talen är kontrollerade mot sidbilden
- **När** `python -m kommunhandlingar.facit` körs
- **Så** konverteras urvalet utan nät, och för varje dokument och totalt
  redovisas hur många tabeller som blev rätt, ofullständiga, märkta osäkra
  eller saknas utan märkning, hur många rader i CSV:erna som har tal som
  inte stämmer, hur många tabeller som inte finns i facit, hur många tal i
  text och tabeller som avviker på sidor med bekräftade tal, och hur många
  bildsidor som inte märkts.
- **Givet** en ändring av konverteringen
- **När** testerna körs
- **Så** stämmer måtten för poolens version med raden för den versionen i
  `matt.csv`. Ändrar en ändring måtten skrivs de om med `--spara` i samma
  ändring, och höjs versionen får den en egen rad, så att det syns om
  ändringen gjorde konverteringen bättre eller sämre.
- **Givet** urvalet
- **När** testerna körs
- **Så** prövas att varje tal i facits tabeller står bland sidans tal, att
  varje rad i en facittabell har lika många fält, och att utdragens
  textlager inte innehåller något som maskas enligt K17.

## K22 — Kommande sammanträden står i en kalender

Issue: [#106](https://github.com/moggleif/kommunhandlingar/issues/106).
Hur och varför står i
[ADR-0032](decisions/0032-kalendern-las-ur-besluten-och-skrivs-for-hand.md)
och [Kalendern](03-ARKITEKTUR.md#kalendern).

- **Givet** en kommun med en kalenderfil, där varje sammanträde har organ,
  datum och källa
- **När** webbplatsen byggs
- **Så** har kommunen en kalendersida, länkad från menyn (K39), med
  sammanträdena både som en månadsvy, där varje sammanträde är en ruta på
  sin dag, och som en lista för hela året.
- **Givet** kalendersidan
- **När** den visas
- **Så** öppnar månadsvyn på innevarande månad, listan börjar på dagens
  datum, och sammanträden före dagens datum går att se genom att bläddra
  bakåt i månadsvyn.
- **Givet** kalendersidan
- **När** besökaren väljer bort ett organ
- **Så** försvinner organets sammanträden ur båda vyerna. Från början visas
  alla organ.
- **Givet** kalendersidan
- **När** besökaren trycker på knappen ovanför organen
- **Så** döljs alla organ när något organ visas, och annars visas alla.
  Knappen heter "Dölj alla" eller "Visa alla" efter vad den gör.
- **Givet** ett sammanträde på kalendersidan
- **När** det visas
- **Så** står organets förkortning i rutan, med organets färg, där ett
  organ och organet det hör till har nyanser av samma färg; listan visar
  organets namn och tiden när källan anger den, och rutan platsen när
  källan anger den.
- **Givet** ett sammanträde vars datum är osäkert inläst
- **När** det visas
- **Så** är det märkt som osäkert i text i båda vyerna.
- **Givet** kalendersidan
- **När** den visas
- **Så** står överst en kort inledning och under den en hopfälld del om
  kvaliteten: hur många datum som är osäkra av alla, hur datumen tagits
  fram, varje osäkert sammanträde med skäl och källa, och källorna som
  länkar per organ och år.
- **Givet** en kalenderfil med ett organ som inte står i kommunfilen, ett
  datum som inte är ÅÅÅÅ-MM-DD eller inte finns, ett sammanträde två
  gånger, en källa som varken är en adress eller ett dokument i poolen,
  eller ett datum på en lördag eller söndag som inte är märkt osäkert,
  eller en kalenderfil utan kommunfil
- **När** webbplatsen byggs
- **Så** stoppas bygget med raden i felet.
- **Givet** en sida utan JavaScript
- **När** kalendersidan visas
- **Så** står alla sammanträden i båda vyerna, utan urval.

## K23 — Episerver-generationerna läses ur arkivet

Issue: [#88](https://github.com/moggleif/kommunhandlingar/issues/88).
Webbplatsens äldre generationer (Episerver, 2013–2022) finns bara i
Internet Archive. Organets mappar där står i kommunfilen; ett organ
utan mappar läses inte därifrån.

- **Givet** ett organ med mappar i en Episerver-källa
- **När** arkivet upptäcks
- **Så** blir varje PDF under mapparna som arkivet har sparat en kandidat,
  med typ och datum ur sökvägen under mappen enligt kommunfilens mönster,
  eller med rättelsens datum.
- **Givet** en syskonmapp vars namn börjar som mappens, till exempel
  `Kommunstyrelsens arbetsutskott/` intill `Kommunstyrelsen/`
- **När** arkivet upptäcks
- **Så** blir dess filer inga kandidater för mappens organ (K31).
- **Givet** en fil vars typ eller datum mönstren inte läser, eller vars
  datum inte finns, och som inte har någon rättelse
- **När** arkivet upptäcks
- **Så** blir den ingen kandidat, och det nämns i sammanfattningen.
- **Givet** samma fil under http och https, med och utan `www`, och i
  flera kopior
- **När** arkivet upptäcks
- **Så** blir den en kandidat, med den största kopian och vid lika storlek
  den äldsta, och med samma källnyckel varje gång.
- **Givet** en mapp som arkivet inte svarar för efter de nya försöken i
  K10
- **När** arkivet upptäcks
- **Så** hoppas mappen över och nämns i sammanfattningen.
- **Givet** ett sammanträde som i poolen har ett fullständigt dokument av
  en typ, från en annan plattform
- **När** en kandidat ur arkivet av samma typ för sammanträdet tas
- **Så** hämtas den inte, utom när K30 låter kvaliteten avgöra.
- **Givet** en plats i poolen som bara har ett `ej-hamtad` ur arkivet från
  en annan plattform
- **När** en kandidat ur arkivet för platsen tas
- **Så** hämtas den till platsen, och det gamla försökets källnyckel blir
  en tidigare källnyckel, så att den inte hämtas igen.

## K26 — Nämndens mål och direktiv över tid

Issue: [#144](https://github.com/moggleif/kommunhandlingar/issues/144).
Hur och varför står i
[ADR-0044](decisions/0044-namndens-mal-och-direktiv-las-ur-dokumenten-och-skrivs-for-hand.md)
och [Mål och direktiv](03-ARKITEKTUR.md#mål-och-direktiv).

- **Givet** en kommun med en målfil, där varje rad är ett av nämndens
  egna mål eller direktiv med år, rubrik och en sida, eller två sidor i
  följd, i ett dokument i poolen som källa
- **När** webbplatsen byggs
- **Så** har varje organ med rader en sida om sina mål och direktiv,
  länkad från organets sida.
- **Givet** sidan om ett organs mål och direktiv
- **När** den visas
- **Så** står varje mål år för år med rubriken, formuleringen, statusen
  när en uppföljning anger den, och en länk till källans sida, i en
  tidslinje och på ett kort per mål (K29).
- **Givet** ett år utan dokument från organet i poolen och utan mål ur
  senare dokument, som en årsredovisning
- **När** sidan visas
- **Så** är året märkt som en lucka i tidslinjen och på korten, där
  poolen saknar dokument från året.
- **Givet** samma mål i två år, med samma rubrik
- **När** sidan visas
- **Så** står det på samma rad i tidslinjen och på samma kort. Ett mål som
  bytt rubrik står också där (K27).
- **Givet** sidan
- **När** besökaren väljer ett urval (K29)
- **Så** visas bara det valda i tidslinjen och bland korten.
- **Givet** en sida utan JavaScript
- **När** sidan visas
- **Så** står alla mål och direktiv, utan urval.
- **Givet** en målfil med ett organ som inte står i kommunfilen, ett år
  som inte är fyra siffror, ett slag som inte är `nämndmål`, `kommunmål`,
  `regionmål`, `fokusområde` eller `direktiv` (K35, K71), en källa som inte är en sida i ett av organets dokument i
  poolen, en rubrik, formulering eller status som inte står på källans
  sidor, samma mål två gånger ur samma källa, eller en målfil utan
  kommunfil
- **När** webbplatsen byggs
- **Så** stoppas bygget med raden i felet.

## K27 — Omdöpta mål, protokollet först, status som ikoner och antal per år

Issue: [#146](https://github.com/moggleif/kommunhandlingar/issues/146).
Bygger på K26. Hur och varför står i
[ADR-0045](decisions/0045-omdopta-mal-grupperas-protokollet-gar-fore-och-status-blir-ikoner.md)
och [Mål och direktiv](03-ARKITEKTUR.md#mål-och-direktiv).

- **Givet** mål som bytt rubrik och har samma grupp i målfilen
- **När** sidan om målen visas
- **Så** står de på samma rad i tidslinjen och på samma kort, så att
  målet går att följa genom åren: kortet har den senaste rubriken och de
  tidigare i den ordning de först står. En rubrik vars plats i gruppen är en
  bedömning, där källan varken säger att det är samma mål eller har samma
  formulering, är märkt tolkad.
- **Givet** samma mål i protokollet och i handlingarna från samma möte
- **När** webbplatsen byggs
- **Så** stoppas bygget med raden: bara protokollets rad ska stå med,
  eftersom det är protokollet som gäller.
- **Givet** en rad ur en uppföljning (en delårsrapport, en
  årsredovisning eller en annan rapport till nämnden), med uppföljningens
  bedömning i målfilen
- **När** sidan visas
- **Så** visas bedömningen som en ikon: uppnått, delvis uppnått eller på
  väg, ej uppnått, eller ingen bedömning i källan. Ikonerna skiljs åt med
  form och inte bara med färg. Källans formulering står i pekrutan och i
  kortets historik, och en prognos ur en delårsrapport har en streckad ram.
  En teckenförklaring står på sidan.
- **Givet** en okänd uppföljning eller bedömning, en bedömning eller
  status på en rad som inte är en uppföljning, en uppföljning utan
  bedömning, `tolkad` som inte är tomt eller `ja` i en grupp, en grupp
  som inte är en rubrik i filen eller som själv står i en grupp, en rubrik
  med två olika grupper, eller två rubriker i samma spår samma år i
  samma dokument (K35)
- **När** webbplatsen byggs
- **Så** stoppas bygget med raden i felet.
- **Givet** sidan om målen
- **När** den visas
- **Så** står en tabell och en linjegraf med antal nämndmål och direktiv
  per år, för kommunens år (K60), en linje per slag. Tabellen
  har också antalet uppföljningar som målfilen läser årets mål ur, och
  antalet mål med en bedömning. Ett år utan mål i filen står som tomt, inte
  noll, och linjen bryts där.

## K28 — Uppföljningar och dragningar om målen i nämnden

Issue: [#149](https://github.com/moggleif/kommunhandlingar/issues/149).
Bygger på K26 och K27. Hur och varför står i
[ADR-0046](decisions/0046-uppfoljningar-i-namnden-las-ur-protokollen-och-skrivs-for-hand.md)
och [Uppföljningar i nämnden](03-ARKITEKTUR.md#uppföljningar-i-nämnden).

- **Givet** en kommun med en fil över nämndernas uppföljningar, där varje
  rad är en paragraf i ett protokoll i poolen, där nämnden godkänner eller
  tar emot en uppföljning av målen eller noterar en dragning om målen
- **När** sidan om ett organs mål och direktiv visas
- **Så** har tabellen över antal per år två kolumner till: uppföljningar i
  nämnden och dragningar om målen, räknade på mötets år.
- **Givet** ett år utan protokoll med text från organet i poolen, för att
  protokollen saknas, inte gått att hämta eller inte gått att konvertera
- **När** sidan visas
- **Så** står de två kolumnerna tomma det året, inte noll.
- **Givet** en fil med ett organ som inte står i kommunfilen, ett datum
  som inte är `ÅÅÅÅ-MM-DD`, en paragraf som inte är ett nummer, ett slag
  som varken är `uppföljning` eller `dragning`, en källa som inte är en
  sida i mötets protokoll i poolen, en rubrik som inte står på sidan,
  samma paragraf två gånger, eller en fil utan kommunfil
- **När** webbplatsen byggs
- **Så** stoppas bygget med raden i felet.

## K29 — Målsidan som tidslinje och målkort

Issue: [#151](https://github.com/moggleif/kommunhandlingar/issues/151),
[#156](https://github.com/moggleif/kommunhandlingar/issues/156) och
[#169](https://github.com/moggleif/kommunhandlingar/issues/169).
Bygger på K26, K27 och K28. Hur och varför står i
[ADR-0050](decisions/0050-malsidan-visas-som-tidslinje-och-malkort.md),
[ADR-0051](decisions/0051-tidslinjen-visar-varje-rubrik-och-nya-formuleringar.md)
och [Mål och direktiv](03-ARKITEKTUR.md#mål-och-direktiv).

- **Givet** sidan om ett organs mål och direktiv
- **När** den visas
- **Så** står överst det senaste årets antal och grafen över antal per
  år, med tabellen hopfälld under. Sedan kommer en tidslinje och ett kort
  per mål, med kommunens år (K60).
- **Givet** tidslinjen
- **När** den visas
- **Så** har den en rad per rubrik, nämndmålen för sig och direktiven för
  sig, och en kolumn per år. Ett år med rubriken är en del av ett band med
  årets status som ikon: ett utfall går före en rapport, en prognos och
  beslutet, och ett år utan uppföljning har en punkt för beslutet. Rubriken
  länkar till målets kort. Ovanför åren står kommunfullmäktiges
  mandatperioder, 2019–2022, 2023–2026 och så vidare, och varannan period
  är skuggad i hela tabellen.
- **Givet** ett mål som bytt rubrik
- **När** tidslinjen visas
- **Så** har varje rubrik en egen rad, i den ordning de först står, och
  varje rad efter den första är märkt som en ny rubrik för samma mål. En
  rubrik vars koppling till målet är en bedömning är märkt tolkad. Det
  syns vilken rubrik målet hade vilket år, och inget år visas under en
  rubrik det inte hade. Ett mål som bytt slag men inte rubrik har en rad
  ([ADR-0051](decisions/0051-tidslinjen-visar-varje-rubrik-och-nya-formuleringar.md)).
- **Givet** en rubrik där ingen av årets formuleringar står året innan
  med formulering
- **När** tidslinjen visas
- **Så** är året markerat som en ny formulering, med den i pekrutan.
  Radbrytningar, versaler och punkter räknas inte, och olika
  formuleringar inom samma år markeras inte.
- **Givet** en kommun med en fil över nämndernas uppföljningar (K28)
- **När** tidslinjen visas
- **Så** har den sist en rad med protokollens uppföljningar och dragningar om
  målen, en markering per paragraf på mötets år, och ett streck för år
  utan protokoll med text.
- **Givet** målen
- **När** korten visas
- **Så** kommer de som gäller det senaste året först, sedan efter sista
  och första år. Kortet har slaget, åren, den senaste rubriken, de
  tidigare rubrikerna, den senaste formuleringen, en remsa med ett fält
  per år och en hopfälld historik med varje rad, dess status och källa.
- **Givet** ett mål som varit både nämndmål och direktiv
- **När** sidan visas
- **Så** står det i tidslinjen under sitt senaste slag, med det andra
  slaget vid de rubriker som hade det, och kortet har båda slagen och
  slaget på varje rad i historiken.
- **Givet** ett år inom målens år med dokument från organet men utan mål,
  eller dokument från år före de första målen
- **När** sidan visas
- **Så** står året i tidslinjen som ett år utan mål, och sidan säger från
  vilket år poolen har dokument, så att ingen lucka tas för ett år utan mål.
- **Givet** sidan med JavaScript
- **När** besökaren väljer alla, de som gäller det senaste året,
  nämndmål, direktiv eller de som bytt rubrik
- **Så** visas bara det valda i tidslinjen och bland korten. Knappar för
  ett slag som inte finns på sidan visas inte.
- **Givet** sidan med JavaScript
- **När** besökaren väljer ett mål i tidslinjen
- **Så** går sidan till målets kort och kortet visar sin historik.

## K30 — Samma möte från två plattformar: högst kvalitet vinner

Issue: [#154](https://github.com/moggleif/kommunhandlingar/issues/154).
Hur och varför står i
[ADR-0048](decisions/0048-hogst-kvalitet-vinner-mellan-plattformarna.md).

- **Givet** ett sammanträde vars enda dokument av en typ i poolen är
  fullständigt, utan namn och ur arkivet från en annan plattform
- **När** en kandidat ur arkivet av samma typ för sammanträdet tas, som är
  sin plattforms enda kandidat av typen för sammanträdet
- **Så** hämtas och konverteras den. Har den högre `kvalitet` tar den
  dokumentets plats, och den gamla källnyckeln blir en tidigare
  källnyckel. Annars står dokumentet kvar, och kandidatens källnyckel blir
  dess tidigare källnyckel.
- **Givet** en källnyckel som har förlorat eller blivit ersatt så
- **När** den dyker upp i en senare körning
- **Så** hämtas den inte igen.
- **Givet** en sådan kandidat som inte går att hämta
- **När** den tas
- **Så** står det fullständiga dokumentet kvar orört, och nästa körning
  försöker igen.
- **Givet** ett sammanträde med flera dokument av typen, typen `bilaga`,
  ett dokument från en levande källa, ett dokument som kandidatens
  plattform redan har prövats mot, eller flera kandidater av typen från
  kandidatens plattform
- **När** en kandidat ur arkivet av samma typ för sammanträdet tas
- **Så** hämtas den inte.

## K31 — Ett mötes filer blir ett dokument

Issue: [#159](https://github.com/moggleif/kommunhandlingar/issues/159).
Hur och varför står i
[ADR-0049](decisions/0049-ett-motes-filer-slas-ihop-till-ett-dokument.md).

- **Givet** flera filer i samma mapp i en Episerver-källa för samma
  organ, datum och typ, till exempel handlingarna en fil per ärende
- **När** arkivet upptäcks
- **Så** blir de en kandidat i delar, i sökvägarnas ordning med talen som
  tal, med mappens, mötets och typens källnyckel.
- **Givet** filer för samma organ, datum och typ i två mappar
- **När** arkivet upptäcks
- **Så** slås de inte ihop.
- **Givet** en kandidat i delar
- **När** den hämtas och konverteras
- **Så** blir den ett dokument, med alla delarnas sidor i ordning, och
  front matter har delarnas adresser, sha256 och storlek i samma ordning.
- **Givet** en kandidat i delar där en del är kapad eller inte går att
  hämta
- **När** den hämtas
- **Så** blir hela dokumentet `ej-hamtad`, och nästa körning försöker
  igen.
- **Givet** en kandidat i delar där en del inte går att öppna
- **När** den konverteras
- **Så** blir dokumentet `ej-konverterad` med orsaken i `fel`.
- **Givet** ett dokument i delar
- **När** dess figurer renderas för tolkning (K15)
- **Så** hämtas delarna och slås ihop på samma sätt, och varje dels
  sha256 prövas.

## K32 — Tidigare sammanträden i kalendern

Issue: [#162](https://github.com/moggleif/kommunhandlingar/issues/162).
Hur och varför står i
[ADR-0053](decisions/0053-tidigare-sammantraden-las-ur-poolens-mappar.md)
och [Kalendern](03-ARKITEKTUR.md#kalendern).

- **Givet** ett sammanträde 2024 eller 2025 som har dokument i poolen,
  i ett organ som kalendern visar
- **När** kalenderfilen skrivs
- **Så** får det en rad med ett av sina dokument som källa, protokollet
  när det finns. Raderna följer inte med av sig själva när poolen får
  fler sammanträden.
- **Givet** ett sådant sammanträde utan protokoll i poolen
- **När** det visas
- **Så** är det märkt som osäkert, med skälet att protokollet saknas.
- **Givet** kalendersidan
- **När** den visas
- **Så** börjar listan på dagens datum, och en knapp visar och döljer
  sammanträdena före dagens datum.
- **Givet** ett organ och ett år med sammanträden som har sitt eget
  dokument i poolen som källa
- **När** källorna visas under Kvalitet
- **Så** står antalet sådana sammanträden, länkat till organets sida, i
  stället för en länk per dokument. Övriga källor länkas som förut.

## K33 — Avvikelserna i källan på webbplatsen

Issue: [#133](https://github.com/moggleif/kommunhandlingar/issues/133).
Hur och varför står i
[ADR-0054](decisions/0054-avvikelserna-pa-webbplatsen-ur-issuen.md) och
[Webbplatsen](03-ARKITEKTUR.md#webbplatsen).

- **Givet** öppna issues med etiketten `avvikelse`, skrivna av projektets
  egna konton (ägare, medlemmar och medarbetare)
- **När** webbplatsen byggs
- **Så** har den en sida med en post per issue: numret som länk till
  issuet, rubriken, kommunen, organet och mötet, och avsnitten "Vad som
  skiljer sig" och "Belägg".
- **Givet** issuets statusrad
- **När** sidan byggs
- **Så** står posten under det senaste steget: "Ska meddelas kommunen"
  för `undersökt – fel hos kommunen`, "Väntar på kommunen" för `e-post
  skickad` och "Att undersöka" för `att undersöka`, i den ordningen och
  med antalet vid rubriken.
- **Givet** en statusrad som saknas, eller vars senaste steg inte är
  något av dem eller saknar datum
- **När** sidan byggs
- **Så** står posten under "Utan läsbar status", i stället för att
  utelämnas eller gissas.
- **Givet** text ur ett issue
- **När** den visas
- **Så** blir ingen av den markup: HTML i texten visas som text, och en
  bild blir en länk, inte en bild på sidan.
- **Givet** ett issue med etiketten från någon utanför projektet
- **När** webbplatsen byggs
- **Så** står det inte på sidan.
- **Givet** ett issue med etiketten `avvikelse` som öppnas, ändras eller
  stängs, eller som får eller tappar en etikett
- **När** det har hänt
- **Så** byggs webbplatsen om.

## K34 — Dokument granskas för hand, och granskningen står kvar

Issue: [#193](https://github.com/moggleif/kommunhandlingar/issues/193).
Hur och varför står i
[ADR-0055](decisions/0055-granskade-dokument-konverteras-inte-om.md) och
[Granskade dokument](03-ARKITEKTUR.md#granskade-dokument).

- **Givet** ett dokument som jämförts sida för sida med originalet och
  rättats för hand
- **När** granskningen är klar
- **Så** har dokumentet datumet i `granskad`, och det som fortfarande är
  osäkert står på sidan där det gäller. Ett dokument som inte är granskat
  har `granskad: null`.
- **Givet** en sida i `tal_obekraftade`, till exempel en som lästs med
  OCR eller inte gick att konvertera, vars tal har jämförts med
  originalet och rättats
- **När** dokumentet märks granskat
- **Så** får sidan lämna `tal_obekraftade`. En sida vars tal inte gick
  att bekräfta står kvar där.
- **Givet** en sida som är `tabell-osaker`, där varje tabell har
  jämförts med originalet och skrivits som CSV
- **När** dokumentet märks granskat
- **Så** blir sidan `ok`, och dokumentets kvalitet följer sidorna som
  vanligt (K6).
- **Givet** ett granskat dokument och en kommunfil med
  `omkonvertera = true`
- **När** körningen når en kandidat för dokumentet med ett original med
  samma sha256, under samma eller en ny adress eller källnyckel
- **Så** konverteras det inte om, och texten, tabellerna och
  granskningen står kvar; bara en ny adress och en ny källnyckel skrivs
  in, och den gamla nyckeln står i `tidigare_kallnycklar` (K9).
- **Givet** ett granskat dokument vars original har ändrats
- **När** körningen hämtar det
- **Så** blir det en ny version enligt K9, med `granskad: null`.
- **Givet** en OCR-sida där `§` intill en siffra lästs som `$`, eller
  där en innehållsförtecknings punktutfyllnad blivit punkter och
  bokstäver fram till sidnumret
- **När** sidan konverteras
- **Så** står `§` i texten, och utfyllnaden blir fyra punkter före
  sidnumret.
- **Givet** ett `granskad` som inte är ett datum, eller ett dokument med
  kvalitet `ej-hamtad` som är granskat
- **När** datakontrollen körs
- **Så** faller den.

## K35 — Kommunfullmäktiges mål med fokusområden

Issue: [#183](https://github.com/moggleif/kommunhandlingar/issues/183).
Bygger på K26–K29. Hur och varför står i
[ADR-0056](decisions/0056-kommunfullmaktiges-mal-med-fokusomraden-och-farg.md)
och [Mål och direktiv](03-ARKITEKTUR.md#mål-och-direktiv).

- **Givet** en målfil med kommunmål, fokusområden med sitt kommunmål som
  huvudmål, och direktiv för kommunfullmäktige
- **När** webbplatsen byggs
- **Så** har kommunfullmäktige en sida om sina mål och direktiv, byggd som
  en nämnds (K26–K29).
- **Givet** ett fokusområde
- **När** sidan visas
- **Så** står det i tidslinjen direkt under sitt kommunmål, indraget och
  märkt som fokusområde för skärmläsare, och har ett eget kort inuti
  kommunmålets kort.
- **Givet** en uppföljning som bedömer ett fokusområde med färg, där
  målfilen har bedömningen men ingen status
- **När** sidan visas
- **Så** visas bedömningen som ikon, och historiken säger att den är
  läst ur färgen i källan. Sidans metodtext säger att färgen inte följer
  med in i texten.
- **Givet** budgeten och uppföljningen samma år, som skriver samma
  fokusområde på olika sätt
- **När** sidan visas
- **Så** har det en rad i tidslinjen för varje rubrik, och räknas en gång
  i antalet per år.
- **Givet** sidan
- **När** antalet per år visas
- **Så** finns en kolumn och en linje för varje slag som finns i filen
  för organet, och en knapp i urvalet för vart och ett.
- **Givet** källans text i en tabell, med pilar, avstavning över en
  radbrytning (`-<br>`), mjukt bindestreck eller versaler i hela texten
- **När** bygget prövar att texten står på sidan
- **Så** räknas inte radbrytningarna, pilarna, avstavningen eller
  tankstrecken, och en text i versaler i källan godtar raden oavsett
  versaler. Annars räknas versalerna.
- **Givet** ett fokusområde utan huvudmål, ett huvudmål på en rad som
  inte är ett fokusområde, ett huvudmål som inte står på källans sida
  eller två rubriker i samma spår samma år i samma dokument
- **När** webbplatsen byggs
- **Så** stoppas bygget med raden i felet. Ett huvudmål som inte är ett
  kommunmål, och samma fokusområde under två kommunmåls spår, stoppar
  bygget med fokusområdet i felet (K91).

## K36 — Nämndens lokalbehov steg för steg

Issue: [#186](https://github.com/moggleif/kommunhandlingar/issues/186).
Hur och varför står i
[ADR-0057](decisions/0057-lokalbehoven-foljs-steg-for-steg-ur-alla-organs-dokument.md)
och [Lokalbehov](03-ARKITEKTUR.md#lokalbehov).

- **Givet** en kommun med en lokalbehovsfil, där varje rad är ett steg
  ett av ett organs lokalbehov tar – i nämndens lokalbehov, prioriterat,
  i kommunbudgetens lokalplan, året lokalplanen säger att lokalen ska vara
  klar (K120), startbeslut, på gång eller utfört – med
  år, en text och en sida i ett dokument i poolen som källa
- **När** webbplatsen byggs
- **Så** har varje organ med rader en sida om sina lokalbehov, länkad
  från organets sida.
- **Givet** sidan om ett organs lokalbehov
- **När** den visas
- **Så** står varje behov på en rad i en tidslinje med en kolumn per år,
  där ikoner med olika form visar årets steg och länkar till källans
  sida, och på ett kort med en remsa år för år och hela historiken med
  källans text.
- **Givet** ett steg vars källa är ett annat organs dokument, som
  kommunfullmäktiges budget eller servicenämndens bokslut
- **När** sidan visas
- **Så** länkar steget till det organets dokument och namnger organet.
- **Givet** ett steg vars koppling till behovet är en bedömning, där
  källan inte själv säger att det gäller behovet
- **När** sidan visas
- **Så** är steget märkt tolkat, med en streckad ram kring ikonen.
- **Givet** sidan
- **När** besökaren väljer ett urval
- **Så** visas bara de behov som står i nämndens senaste lokalbehov
  eller som nått den valda fasen. Utan JavaScript står alla.
- **Givet** en lokalbehovsfil med ett organ som inte står i kommunfilen,
  ett år som inte är fyra siffror, en okänd fas, en prioritet utan värde,
  en lokalplan utan löpnummer, ett tomt behov eller en tom text, en källa
  som inte är en sida i ett av kommunens organs dokument i poolen, en
  text eller ett värde som inte står på källans sidor, samma steg två gånger ur samma
  källa, eller en lokalbehovsfil utan kommunfil
- **När** webbplatsen byggs
- **Så** stoppas bygget med filen, raden och felet.

## K37 — Nämndens initiativärenden steg för steg

Issue: [#191](https://github.com/moggleif/kommunhandlingar/issues/191).
Hur och varför står i
[ADR-0058](decisions/0058-initiativarenden-foljs-som-lokalbehoven.md)
och [Initiativärenden](03-ARKITEKTUR.md#initiativärenden).

- **Givet** en kommun med en initiativfil, där varje rad är ett steg
  ett initiativärende i ett organ tar – väckt, beredning, bifall, avslag,
  besvarat, uppföljning eller genomfört – med år, en text och en sida i
  ett dokument i poolen som källa
- **När** webbplatsen byggs
- **Så** har varje organ med rader en sida om sina initiativärenden,
  länkad från organets sida. Fullmäktiges initiativärenden är
  motionerna.
- **Givet** sidan om ett organs initiativärenden
- **När** den visas
- **Så** står varje ärende på en rad i en tidslinje med en kolumn per år,
  med avsändaren bredvid namnet och ikoner med olika form som visar årets
  steg och länkar till källans sida, och på ett kort med avsändaren, en
  remsa år för år och hela historiken med källans text.
- **Givet** ett steg vars källa är ett annat organs dokument, eller vars
  koppling till ärendet är en bedömning
- **När** sidan visas
- **Så** länkar steget till det organets dokument, och ett tolkat steg
  har en streckad ram kring ikonen, som för lokalbehoven (K36).
- **Givet** sidan
- **När** besökaren väljer ett urval
- **Så** visas bara de ärenden som nått den valda fasen eller som har den
  valda avsändaren, och sammandraget räknar ärendena per fas och per
  avsändare. Utan JavaScript står alla.
- **Givet** en initiativfil med ett steg `vackt` utan avsändare, en
  avsändare som inte står på källans sida (en partiförkortning står där
  inom parentes eller som partiets namn, Alliansen också som de fyra
  partiernas förkortningar, partilös som "(-)" och flera förkortningar
  skilda med komma när var och en står där), en okänd fas, ett tomt ärende
  eller något annat som stoppar en lokalbehovsfil
- **När** webbplatsen byggs
- **Så** stoppas bygget med filen, raden och felet.

## K38 — Nämndens handlingsplaner steg för steg

Hur och varför står i
[ADR-0059](decisions/0059-handlingsplanerna-foljs-som-initiativen.md)
och [Handlingsplaner](03-ARKITEKTUR.md#handlingsplaner).

- **Givet** en kommun med en fil med handlingsplaner, där varje rad är
  ett steg en handlingsplan i ett organ tar – förslag eller uppdrag,
  yttrande, själva planen, antagen, uppföljning eller revidering – med år, en text och en sida i ett dokument i poolen som
  källa
- **När** webbplatsen byggs
- **Så** har varje organ med rader en sida om sina handlingsplaner,
  länkad från organets sida.
- **Givet** sidan om ett organs handlingsplaner
- **När** den visas
- **Så** står varje plan på en rad i en tidslinje med en kolumn per år och
  på ett kort, som för initiativärendena (K37), med avsändaren när planen
  kommer ur en motion eller ett initiativ och ingen avsändare annars.
- **Givet** en plan vars text står i poolen
- **När** kortet visas
- **Så** länkar kortet till sidan där planen står.
- **Givet** ett kort på en sida om spår över tid
- **När** det visas
- **Så** står historiken med källorna hopfälld under "Läs mer".
- **Givet** en fil med handlingsplaner med en okänd fas, en tom plan eller
  något annat som stoppar en initiativfil
- **När** webbplatsen byggs
- **Så** stoppas bygget med filen, raden och felet.

## K39 — Webbplatsen går att navigera när alla organ har sidor över tid

Hur och varför står i
[ADR-0060](decisions/0060-navigeringen-med-oversikt-och-flikar.md)
och [Webbplatsen](03-ARKITEKTUR.md#webbplatsen).

- **Givet** en sida på webbplatsen
- **När** den visas
- **Så** har den den gemensamma menyn i
  [K58](#k58--menyn-följer-projektets-gemensamma-form).
- **Givet** en kommunfil
- **När** webbplatsen byggs
- **Så** börjar kommunens sida med antalet dokument och det äldsta och
  senaste sammanträdets datum, och har sedan en rad per organ, i
  kommunfilens ordning men med varje utskott direkt under organet det hör
  till (`hor_till`), med antalet sammanträden och en kolumn för varje
  slags sida över tid som något av kommunens organ har, mål och direktiv
  inräknade (K59). Cellen länkar till organets sida med antalet mål
  eller saker på den, som "28 mål", och har ett streck när organet inte
  har sidan.
- **Givet** en kommunfil med grupper
- **När** webbplatsen byggs
- **Så** står organen på kommunens sida under sin grupps rubrik, i
  gruppernas ordning, och ett utskott i sitt organs grupp.
- **Givet** en kommunfil med grupper där ett organ som inte är utskott
  saknar grupp, ett utskott har en egen grupp, eller en grupp inte finns
  bland grupperna
- **När** kommunfilen läses
- **Så** stoppas körningen med organet.
- **Givet** poolens dokument
- **När** webbplatsen byggs
- **Så** står tabellerna över dokument, kvalitet och luckor per organ på en
  egen statussida, `<kommun>/status.html`.
- **Givet** ett organs sida eller en av dess sidor över tid
- **När** den visas
- **Så** har den flikar: Sammanträden och de sidor över tid som organet
  har, i samma ordning för alla organ, med den visade sidan markerad.

## K41 — Text läses i läsordning

Issue: [#218](https://github.com/moggleif/kommunhandlingar/issues/218).
Hur och varför står i
[ADR-0063](decisions/0063-spalter-lases-spalt-for-spalt.md),
[ADR-0064](decisions/0064-text-pa-hogkant-skrivs-sist.md),
[Spalter](03-ARKITEKTUR.md#spalter) och
[Text på högkant](03-ARKITEKTUR.md#text-på-högkant).

- **Givet** en sida ur textlagret med löptext i två eller flera spalter
  bredvid varandra, till exempel en månadsrapport eller en årsredovisning
- **När** sidan konverteras
- **Så** står varje spalt hel i texten, från vänster till höger, och en
  rubrik över hela bredden står före spalterna. En mening som fortsätter
  i nästa spalt står direkt efter spaltens sista rad, i ett nytt stycke.
- **Givet** en bildtext eller en faktaruta i en spalt
- **När** sidan konverteras
- **Så** står den på egna rader i sin spalt, och inte inne i en mening
  ur en annan spalt.
- **Givet** en sida där det som står bredvid varandra inte är löptext,
  som ett brevhuvud i två fält, en ärendelista eller talrader
- **När** sidan konverteras
- **Så** läses den som förut, rad för rad med uppställningen kvar.
- **Givet** text på högkant utanför tabellerna, som en stämpel, ett
  diarienummer eller ett sidhuvud i marginalen, på en sida ur textlagret
  eller en sida som lästs med OCR
- **När** sidan konverteras
- **Så** står den inte inne i sidans text, utan sist på sidan, en rad på
  högkant per stycke, i sin läsriktning: `OKTOBER` och inte `REBOTKO`.

## K42 — Nämndens redovisningar steg för steg

Hur och varför står i
[ADR-0065](decisions/0065-redovisningarna-foljs-som-handlingsplanerna.md) och
[Redovisningar](03-ARKITEKTUR.md#redovisningar).

- **Givet** en kommun med en fil med redovisningar, där varje rad är ett
  steg en redovisning i ett organ tar – beställd som direktiv eller
  uppdrag, redovisad eller återkommande redovisning –
  med år, en text och en sida i ett dokument i poolen som källa
- **När** webbplatsen byggs
- **Så** har varje organ med rader en sida om sina redovisningar, i
  översikten och flikarna som de andra sidorna över tid (K39).
- **Givet** sidan om ett organs redovisningar
- **När** den visas
- **Så** står varje redovisning på en rad i en tidslinje med en kolumn
  per år och på ett kort, som för handlingsplanerna (K38), och den som
  beställts som direktiv visar både beställningen och när den
  redovisades.
- **Givet** ett direktiv vars rubrik i källan börjar med "Redovisning",
  "Utredning" eller "Information"
- **När** det skrivs in
- **Så** står det bland redovisningarna och inte bland målen och
  direktiven (K26).
- **Givet** en fil med redovisningar med en okänd fas, en tom redovisning
  eller något annat som stoppar en annan spårfil
- **När** webbplatsen byggs
- **Så** stoppas bygget med filen, raden och felet.

## K43 — Revisionens granskningar steg för steg

Hur och varför står i
[ADR-0066](decisions/0066-revisionens-granskningar-foljs-per-namnd.md) och
[Granskningar](03-ARKITEKTUR.md#granskningar). Issue
[#244](https://github.com/moggleif/kommunhandlingar/issues/244).

- **Givet** en kommun med en fil med granskningar, där varje rad är ett
  steg en av revisionens granskningar av ett organ tar – projektplan,
  rapport, bedömning, nämndens svar, information i fullmäktige eller
  uppföljande granskning – med år, en text och en sida i vilket organs
  dokument som helst i poolen som källa
- **När** webbplatsen byggs
- **Så** har varje granskat organ med rader en sida om granskningarna, i
  översikten och flikarna som de andra sidorna över tid (K39).
- **Givet** sidan om ett organs granskningar
- **När** den visas
- **Så** står varje granskning på en rad i en tidslinje med en kolumn
  per år och på ett kort, som redovisningarna (K42), och bedömningen
  står med revisorernas ord, som också står i stegets text.
- **Givet** en bedömning som inte är ett av revisorernas ord – inte,
  inte fullt ut, delvis, i stort, i huvudsak eller i allt väsentligt –
  eller en fil med en okänd fas eller något annat som stoppar en annan
  spårfil
- **När** webbplatsen byggs
- **Så** stoppas bygget med filen, raden och felet.

## K44 — Detaljplanerna steg för steg

Hur och varför står i
[ADR-0067](decisions/0067-detaljplanerna-foljs-som-redovisningarna.md) och
[Detaljplaner](03-ARKITEKTUR.md#detaljplaner). Issue
[#242](https://github.com/moggleif/kommunhandlingar/issues/242).

- **Givet** en kommun med en fil med detaljplaner, där varje rad är ett
  steg en plan tar – planbesked, planuppdrag, samråd, granskning,
  godkännande, antagande, överklagande eller avslutat planuppdrag – med
  år, en text och en sida i ett protokoll i poolen som källa
- **När** webbplatsen byggs
- **Så** har nämnden som tar fram planerna en sida om dem, i översikten
  och flikarna som de andra sidorna över tid (K39).
- **Givet** sidan om detaljplanerna
- **När** den visas
- **Så** står varje plan på en rad i en tidslinje med en kolumn per år
  och på ett kort, som redovisningarna (K42), också med steg i
  kommunstyrelsens och fullmäktiges protokoll.
- **Givet** en fil med detaljplaner med en okänd fas, en tom plan eller
  något annat som stoppar en annan spårfil
- **När** webbplatsen byggs
- **Så** stoppas bygget med filen, raden och felet.

## K45 — Kommunens projektsidor tas in som handlingar

Hur och varför står i
[ADR-0068](decisions/0068-projektsidornas-filer-blir-handlingar-under-ett-eget-organ.md)
och [Projektsidorna](03-ARKITEKTUR.md#projektsidorna). Issue
[#254](https://github.com/moggleif/kommunhandlingar/issues/254).

- **Givet** en kommun vars webbplats har en lista med projekt, där varje
  projekt har en egen sida med filer, och en kommunfil som anger listan
  och organet projekten står under
- **När** upptäckten körs
- **Så** blir varje fil på varje projektsida, på alla listans sidor, en
  kandidat av typen handlingar under det organet, med dagen filen lades
  upp som datum och projektets och filens namn som namn.
- **Givet** en fil som står på flera projektsidor, eller på en mötessida
  och en projektsida
- **När** upptäckten körs
- **Så** blir den en enda kandidat, och mötessidan går före. En fil som
  redan finns i poolen stannar på sin plats (K9).
- **Givet** en lista eller projektsida som inte går att hämta eller läsa
- **När** upptäckten körs
- **Så** blir sidans filer inga kandidater den körningen, adressen och
  orsaken står i sammanfattningen, och upptäckten fortsätter, så att
  mötena hämtas ändå.
- **Givet** en projektsida med en länk till en sida under sig, en nivå
  ner ([#262](https://github.com/moggleif/kommunhandlingar/issues/262))
- **När** upptäckten körs
- **Så** är sidan under ett eget projekt: varje fil på den blir en
  kandidat med den sidans namn, och en fil som också står på projektsidan
  blir projektsidans. Sidor längre ner följs inte. En sida under som inte
  går att hämta eller läsa står i sammanfattningen som en projektsida.

## K46 — Detaljplanerna länkar till kommunens projekt

Hur och varför står i
[ADR-0069](decisions/0069-projekten-kopplas-till-detaljplanerna-i-en-fil-skriven-for-hand.md)
och [Projekten](03-ARKITEKTUR.md#projekten). Issue
[#261](https://github.com/moggleif/kommunhandlingar/issues/261).

- **Givet** en kommun med en fil som kopplar detaljplaner till projekt på
  kommunens lista med projekt (K45), en rad per plan
- **När** webbplatsen byggs
- **Så** har planens kort på detaljplanssidan en länk till kommunens
  projektsida och en lista med projektets dokument i poolen, med dagen de
  lades upp, och "tolkad" när planen och projektet inte gäller samma
  fastighet eller projektet är ett planprogram. Dokumentets titel är
  källans filnamn.
- **Givet** ett projekt vars namn är början av ett annat projekts namn i
  filen
- **När** webbplatsen byggs
- **Så** står varje dokument bara under det längsta projektet som dess
  namn börjar med.
- **Givet** ett projekt utan dokument i poolen
- **När** webbplatsen byggs
- **Så** står det på kortet att dokumenten inte finns i poolen, och bygget
  fortsätter.
- **Givet** en fil med fel rubriker, eller en rad med fel antal fält, en
  tom plan, en plan som står två gånger, ett organ utan lista med
  projekt, ett projekt som inte är en eller två delar av en adress, eller
  `tolkad` som varken är tomt eller `ja`
- **När** webbplatsen byggs
- **Så** stoppas bygget med filen, raden när det finns en, och felet.
- **Givet** en rad med en plan som inte finns bland detaljplanerna
- **När** webbplatsen byggs
- **Så** stoppas bygget med filen och planen.

## K47 — Poolen har ett index och en ingång för AI

Hur och varför står i
[ADR-0070](decisions/0070-indexet-och-ingangen-byggs-med-webbplatsen.md)
och [Steg 3: indexet](03-ARKITEKTUR.md#steg-3-indexet). Issue
[#56](https://github.com/moggleif/kommunhandlingar/issues/56).

- **Givet** en kommunfil och poolens dokument under `data/<kommun>/`
- **När** webbplatsen byggs
- **Så** har kommunen ett index i JSON Lines på webbplatsen med en rad per
  dokument, i sökvägarnas ordning. Raden har dokumentets hela front matter,
  med `null` som `null`, listor som listor och tal som tal, och dessutom
  dokumentets sökväg i repot, dess sida på webbplatsen och namnen på dess
  tabeller.
- **Givet** ett dokument utan tabeller
- **När** webbplatsen byggs
- **Så** har dess rad en tom lista med tabeller.
- **Givet** webbplatsen
- **När** den byggs
- **Så** har den en `llms.txt` i roten som säger vad poolen är, hur
  kvaliteten och de obekräftade talen ska läsas, var fälten förklaras, och
  för varje kommun länkar till indexet, kommunens översikt, varje organs
  sida och kommunens filer skrivna för hand som finns. Den länkar också
  Giffås `llms.txt`, ingången till projektets alla sajter.
- **Givet** en sida på webbplatsen
- **När** en AI-chatt läser den utan att köra skript
- **Så** länkar sidfoten till `llms.txt` i webbplatsens rot.

## K48 — Protokollen går att läsa paragraf för paragraf

Hur och varför står i
[ADR-0071](decisions/0071-protokollen-delas-per-paragraf-vid-bygget.md)
och [Paragraferna och ärendena](03-ARKITEKTUR.md#paragraferna-och-ärendena).
Issue [#266](https://github.com/moggleif/kommunhandlingar/issues/266).

- **Givet** ett protokoll i poolen vars paragrafer börjar på en egen rad med
  `§` och numret
- **När** webbplatsen byggs
- **Så** har kommunen en fil i JSON Lines på webbplatsen med en rad per
  paragraf, i sökvägarnas och protokollets ordning. Raden har organet,
  datumet, sammanträdets löpnummer, paragrafens nummer, rubrik och diarienummer, beslutet, sidan
  paragrafen börjar på, den sidans kvalitet och om dess tal är
  obekräftade, och länkar till dokumentet i repot och till sidan på
  webbplatsen.
- **Givet** webbplatsen
- **När** den byggs
- **Så** länkar `llms.txt` till varje kommuns paragrafer och säger när
  beslutet är `null`.
- **Givet** ett protokoll som räknar upp paragraferna i en
  innehållsförteckning eller i närvarolistan innan de kommer
- **När** paragraferna läses ut
- **Så** blir varje paragraf en rad, och uppräkningen ingen.
- **Givet** ett protokoll som har en fortsättningssida som upprepar
  paragrafens nummer, eller ett diarienummer från en annan myndighet i
  paragrafens rubrik
- **När** paragraferna läses ut
- **Så** blir fortsättningen en del av paragrafen, och bara nämndens egna
  diarienummer, de efter `Dnr` på rubrikraden eller på en egen rad, kommer
  med.
- **Givet** en paragraf som saknar rubriken Beslut på sin första sida,
  eller vars beslut når sidans slut
- **När** paragraferna läses ut
- **Så** är beslutet `null`, hellre än gissat eller kapat.
- **Givet** ett protokoll som konverteras
- **När** det skrivs till poolen
- **Så** är `arenden` paragrafernas diarienummer som de står i protokollet,
  sorterade och utan dubbletter; `[]` när paragraferna saknar
  diarienummer, och `null` när inga paragrafer hittas. Andra dokument
  har `arenden: null`.
- **Givet** ett dokument vars `arenden` inte stämmer med dess paragrafer,
  till exempel konverterat av en äldre version eller granskat för hand
- **När** datakontrollen körs
- **Så** faller den och säger vad fältet borde vara, och ett kommando
  skriver om bara den raden, utan att hämta PDF:en.

## K49 — Partiernas gruppmöten står i kalendern

Issue: [#269](https://github.com/moggleif/kommunhandlingar/issues/269).
Hur och varför står i
[ADR-0072](decisions/0072-gruppmotena-raknas-fram-ur-kommunstyrelsens-datum.md)
och [Kalendern](03-ARKITEKTUR.md#kalendern).

- **Givet** en kommunfil som säger att partierna har gruppmöte en viss
  veckodag före ett organs sammanträden, och en kalenderfil med organets
  sammanträden
- **När** webbplatsen byggs
- **Så** har kalendern ett gruppmöte den närmaste sådana veckodagen före
  varje sammanträde i organet, från dagen webbplatsen byggs, utan att
  gruppmötena står i kalenderfilen.
- **Givet** ett nytt sammanträde i organet i kalenderfilen
- **När** webbplatsen byggs
- **Så** får det sitt gruppmöte av sig självt.
- **Givet** ett gruppmöte i kalendern
- **När** det visas
- **Så** ser det annorlunda ut än organens sammanträden, med texten
  "Gruppmöte" och tiden, sidan säger att det är en vana hos partierna och
  inget beslutat sammanträde, och det kan väljas bort som ett organ.
  Gruppmötena räknas inte bland sammanträdena under Kvalitet.
- **Givet** en kommunfil utan gruppmöten
- **När** webbplatsen byggs
- **Så** har kalendern inga gruppmöten och ingen text om dem.
- **Givet** en kommunfil vars gruppmöte gäller ett organ som inte finns,
  eller en veckodag som inte är en av måndag till söndag
- **När** kommunfilen läses
- **Så** stoppas läsningen med felet.

## K50 — Målsidan i tre perspektiv

Issue: [#271](https://github.com/moggleif/kommunhandlingar/issues/271).
Bygger på K29 och K35. Hur och varför står i
[ADR-0073](decisions/0073-malsidan-far-tre-perspektiv-att-valja-mellan.md)
och [Mål och direktiv](03-ARKITEKTUR.md#mål-och-direktiv).

- **Givet** sidan om ett organs mål och direktiv med JavaScript
- **När** den visas
- **Så** står under sammandraget och urvalet en väljare med tre
  perspektiv: Tidslinje, Ett år i taget och Målkort. Ett perspektiv visas
  åt gången, och utan val är det tidslinjen.
- **Givet** ett valt perspektiv, och i Ett år i taget ett valt år
- **När** besökaren kopierar adressen eller går bakåt och framåt i
  webbläsaren
- **Så** står valet i adressen (`?vy=tidslinje`, `?vy=ar&ar=2025`,
  `?vy=kort`), samma adress visar samma perspektiv och år, och bakåt och
  framåt går mellan valen.
- **Givet** ett mål som väljs i tidslinjen
- **När** besökaren klickar på det
- **Så** byter sidan till målkorten och visar målets kort med historiken
  öppen.
- **Givet** urvalet (alla, de som gäller det senaste året, ett slag, de som
  bytt rubrik)
- **När** besökaren väljer
- **Så** gäller valet i alla tre perspektiven.
- **Givet** Ett år i taget
- **När** perspektivet visas
- **Så** finns en knapp per år för kommunens år (K60), och utan
  val är målens senaste år valt. För året står årets antal, ett kort per mål
  med årets rubrik, formulering, status och källa, märkt när målet är nytt
  för året, vilka mål som fanns året innan men inte i år, och protokollens
  uppföljningar och dragningar om målen det året med paragraf och länk.
  Ett kommunmåls fokusområden står i dess kort, och för sig ett år då
  kommunmålet saknas, så att inget av årets mål utelämnas.
- **Givet** ett år i Ett år i taget som är en lucka i poolen, ett år med
  dokument men utan mål, eller ett år vars föregående år är en lucka
- **När** året visas
- **Så** säger sidan att året är en lucka eller att poolens dokument inte
  har några mål det året, och efter en lucka säger den inte vad som är nytt
  eller försvann, eftersom det inte går att veta. Ett år utan protokoll med
  text säger det i stället för att visa noll uppföljningar.
- **Givet** sidan utan JavaScript
- **När** den visas
- **Så** står alla tre perspektiven efter varandra och Ett år i taget som
  ett avsnitt per år, nyast först. Väljarna visas inte.

## K51 — Ljust och mörkt tema

Issue: [#271](https://github.com/moggleif/kommunhandlingar/issues/271).
Hur och varför står i
[ADR-0074](decisions/0074-webbplatsen-har-ljust-och-morkt-tema.md)
och [Webbplatsen](03-ARKITEKTUR.md#webbplatsen).

- **Givet** en sida på webbplatsen
- **När** den visas för en besökare vars webbläsare eller system är inställt
  på mörkt
- **Så** är sidan mörk, och för en besökare med ljust eller ingen
  inställning ljus.
- **Givet** en sida med JavaScript
- **När** den visas
- **Så** står en knapp med en ikon för mörkt tema i sajtraden från
  Giffås gemensamma meny: mitt på raden på smal skärm och längst till
  höger på bred
  ([ADR-0083](decisions/0083-temaknappen-i-giffas-sajtrad.md)). Ett klick
  byter tema, och valet gäller på alla sidor, på projektets andra sajter
  och vid nästa besök tills besökaren byter igen.
- **Givet** mörkt tema
- **När** sidan visas
- **Så** går text, länkar, statusikoner, faser, grafer, tidslinjen,
  korten och kalendern att läsa, och statusfärgerna skiljs åt som i ljust
  tema. Färgen bär aldrig informationen ensam.
- **Givet** en sida utan JavaScript, eller i en webbläsare utan stöd för
  två värden per färg
- **När** den visas
- **Så** följer den läsarens inställning, eller är ljus, och knappen visas
  inte.

## K52 — Ett dokument stoppar inte körningen, och arkivets dokument konverteras om

Issues: [#274](https://github.com/moggleif/kommunhandlingar/issues/274) och
[#84](https://github.com/moggleif/kommunhandlingar/issues/84).
Hur och varför står i
[ADR-0075](decisions/0075-ett-dokument-far-en-egen-tidsgrans.md),
[ADR-0076](decisions/0076-arkivet-konverterar-om-sina-egna-dokument.md)
och [Körning och incheckning](03-ARKITEKTUR.md#körning-och-incheckning).

- **Givet** ett dokument vars konvertering inte är klar efter 30 minuter
- **När** gränsen nås, före budgetens hårda gräns (K11)
- **Så** avbryts konverteringen, dokumentet skrivs som `ej-konverterad`
  med `fel: tidsgrans`, sammanfattningen visar adressen, och körningen går
  vidare till nästa kandidat.
- **Givet** ett dokument med text som konverteras om med samma sha256 (K8)
- **När** omkonverteringen når dokumentets gräns
- **Så** lämnas dokumentets `.md` orörd, sammanfattningen visar adressen,
  och nästa körning försöker igen. En ny version med en annan sha256
  skrivs som `fel: tidsgrans` över den gamla, som i K9.
- **Givet** ett dokument med `fel: tidsgrans` och samma `kalla_url` som
  kandidaten
- **När** en senare körning når kandidaten
- **Så** hämtas och konverteras det bara om omkonverteringen är påslagen
  och poolen har en nyare version än den i dokumentets `pipeline` (K8,
  K86: ett dokument utan sidor berörs av varje ny version); annars är det
  oförändrat.
- **Givet** att budgetens hårda gräns kommer före dokumentets 30 minuter
- **När** den nås
- **Så** läggs dokumentet åt sidan som i K11, utan att något skrivs.
- **Givet** en kommunfil med `omkonvertera = true` och ett fullständigt
  dokument ur arkivet som inte är granskat (K34) och som en version efter
  den i dess `pipeline`, fram till den som körs, kan ändra (K86)
- **När** arkivets kandidat med samma källnyckel och samma `kalla_url`
  tas
- **Så** hämtas kopian och konverteras om som i K8, efter arkivets
  luckor. Ett dokument från en levande källa ersätts fortfarande aldrig av
  en kopia ur arkivet (K16).

## K53 — Mötessidorna först, och en logg över varje ny version

Issue: [#276](https://github.com/moggleif/kommunhandlingar/issues/276).
Hur och varför står i
[ADR-0077](decisions/0077-motessidorna-forst-och-en-versionslogg.md)
och [Versionsloggen](03-ARKITEKTUR.md#versionsloggen).

- **Givet** en schemalagd eller manuell körning
- **När** den startar
- **Så** hämtas det nya och ändrade i kommunernas levande källor först, i en
  egen del som checkar in på en egen gren och öppnar en egen PR när den är
  klar, utan att vänta på omkonverteringen eller arkivet; de körs sedan
  ovanpå den grenen, med en egen gren och PR.
- **Givet** att den första delen faller
- **När** körningen fortsätter
- **Så** börjar den andra delen från den första delens gren, om något
  sparats där innan den föll (K11), och annars från `main`, och tar de
  levande källorna igen; går de igenom där körs arkivet.
- **Givet** ett dokument från en levande källa som poolen inte har, eller som
  har fått en ny adress eller ett nytt innehåll
- **När** steg 2 har tagit in det, också när det inte gick att hämta eller
  när steg 2 stoppas av ett fel efter det
- **Så** har `versioner/<kommun>.csv` fått en rad med när körningen såg det,
  organ, datum, typ, källnyckel, adress, sha256 och dokumentets sökväg.
- **Givet** en körning där inget kommit eller ändrats, en omkonvertering
  eller ett dokument ur arkivet
- **När** steg 2 är klart
- **Så** får loggen ingen rad, och utan ändringar pushas ingen gren.

## K54 — Ett sammanträde punkt för punkt

Issue: [#277](https://github.com/moggleif/kommunhandlingar/issues/277),
fortsättning i [#283](https://github.com/moggleif/kommunhandlingar/issues/283).
Hur och varför står i
[ADR-0078](decisions/0078-sammantradet-punkt-for-punkt-ur-kallelsen.md),
[ADR-0113](decisions/0113-varje-sammantrade-med-kallelse-far-sin-sida.md)
och [Sammanträdets sida](03-ARKITEKTUR.md#sammanträdets-sida).

- **Givet** ett sammanträde i vilket organ som helst som har en kallelse
  i poolen, från året i kommunfilens `sammantradessidor` eller, utan det
  fältet, vilket år som helst
- **När** webbplatsen byggs
- **Så** har sammanträdet en egen sida, och rubriken för sammanträdet på
  organets sida länkar dit. Överst står en rad per dokument från
  sammanträdet, med länk. Sedan kommer dagordningen, en punkt i taget, i
  kallelsens ordning.
- **Givet** en punkt på dagordningen
- **När** sidan byggs
- **Så** visar punkten sitt nummer, sin rubrik, sitt diarienummer och
  förslaget till beslut som de står i kallelsen, sammanfattningen ur
  tjänsteskrivelsen och vilka sidor i handlingarna som hör till punkten,
  med länk, och beslutet i protokollets paragraf med samma diarienummer,
  med länk. Ingen text skrivs av webbplatsen.
- **Givet** en punkt vars handling, sammanfattning, förslag eller beslut
  inte går att hitta
- **När** sidan byggs
- **Så** säger punkten det, i stället för att visa en gissning eller
  utelämna punkten.
- **Givet** en punkt med ett diarienummer
- **När** sidan byggs
- **Så** har punkten en historik: alla paragrafer i poolen, i alla organ,
  med samma diarienummer eller med ett diarienummer som står i punktens
  handling, med datum, organ, paragraf och rubrik och länk till sidan; och
  de kort på organens sidor över tid (lokalbehov, initiativ, handlingsplaner,
  redovisningar, detaljplaner, granskningar) som har ett steg i en sådan
  paragraf, med länk till kortet.
- **Givet** ett steg vars källsida också har en paragraf med ett annat
  diarienummer
- **När** kortet kopplas till punkten
- **Så** är kopplingen märkt `tolkad`.
- **Givet** en kallelse där diarienumret är delat över raderna i cellen
  (`GA-2026-` och `00059`) eller följs av föredragande och tid, och där
  rubriken följs av `Föredragande:` med namn
- **När** dagordningen läses
- **Så** är punktens diarienummer det hela numret (`GA-2026-00059`), och
  rubriken slutar före föredragandena.
- **Givet** en tjänsteskrivelse som skriver numret efter `Diarienummer`
  med förledet två gånger (`VO VO-2026-00191`) eller med mellanslag
  kring förledets bindestreck (`VO- 2026-00017`, `KS -2025-00357`)
- **När** handlingens sidor söks
- **Så** är numret `VO-2026-00191`, `VO-2026-00017` och `KS-2025-00357`,
  och punkten får
  sin handling (ADR-0110, issue
  [#289](https://github.com/moggleif/kommunhandlingar/issues/289)).
- **Givet** en äldre kallelse där rubriken följs av klockslaget som
  `Klockan 13.00-13.30`, `(kl. 14.10-14.20)`, `Tid: 19:30 – 19:45`,
  `ca 13.00-15.00` eller `Kl.14.00-14.05`
- **När** dagordningen läses
- **Så** slutar rubriken före klockslaget.
- **Givet** ett sammanträde med kallelse men utan handlingar i poolen,
  eller med handlingar som inte gick att hämta eller läsa
- **När** sidan byggs
- **Så** säger sidan vilket av dem det är, i stället för hur många
  punkters handling som hittades.
- **Givet** ett sammanträde vars kallelse inte gick att hämta
- **När** sidan byggs
- **Så** säger sidan det, i stället för att dagordningen inte gick att
  läsa.
- **Givet** ett sammanträde utan kallelse i poolen, eller före året i
  `sammantradessidor`
- **När** webbplatsen byggs
- **Så** har det ingen egen sida, och organets sida listar dess dokument
  som förut.
- **Givet** en punkt utan diarienummer i kallelsen, som "Val av
  justerare"
- **När** sidan byggs
- **Så** säger punkten att den inte har något diarienummer, och varken
  beslut eller historik söks.

## K55 — En sida som är för tung att läsa gör inte hela dokumentet okonverterat

Issue: [#275](https://github.com/moggleif/kommunhandlingar/issues/275).
Hur och varför står i
[ADR-0079](decisions/0079-en-sida-med-fler-an-en-halv-miljon-tecken-lases-inte.md)
och [Konvertering och kvalitet](03-ARKITEKTUR.md#konvertering-och-kvalitet).

- **Givet** en sida vars textlager har fler än 500 000 tecken
- **När** dokumentet konverteras
- **Så** läses sidan inte: den blir `ej-konverterad`, står i
  `tal_obekraftade` och i `figurer`, och dokumentets övriga sidor
  konverteras som vanligt.
- **Givet** en sida med högst 500 000 tecken
- **När** dokumentet konverteras
- **Så** läses den som förut.

## K56 — Kalendern länkar till sammanträdets sida

Issue: [#283](https://github.com/moggleif/kommunhandlingar/issues/283).
Sidan står i [K54](#k54--ett-sammanträde-punkt-för-punkt) och
[Sammanträdets sida](03-ARKITEKTUR.md#sammanträdets-sida).

- **Givet** ett sammanträde i kalendern som har en egen sida, också ett
  kommande vars kallelse finns i poolen
- **När** kalendern byggs
- **Så** länkar rutan i månadsvyn och organet i listan till sidan.
- **Givet** ett sammanträde utan egen sida
- **När** kalendern byggs
- **Så** står det som förut, utan länk.

## K57 — Handlingarna på Formpipe Meetings Plus

Issue: [#292](https://github.com/moggleif/kommunhandlingar/issues/292).
Hur och varför står i
[ADR-0080](decisions/0080-meetings-plus-las-motessidorna-nyast-forst.md)
och [Meetings Plus](03-ARKITEKTUR.md#meetings-plus).

- **Givet** en källa på Meetings Plus med organets sida i kommunfilen
- **När** upptäckten körs
- **Så** blir varje PDF på varje möte som sidan listar en kandidat:
  kallelsen och protokollet med sina typer och bilagorna under
  ärendepunkterna som `bilaga`, alla med mötets datum.
- **Givet** en organsida som också länkar till möten under en annan
  organsida bredvid sin egen, som när organet bytt namn
- **När** upptäckten körs
- **Så** blir de mötena organets på samma sätt som mötena under den egna
  sidan, utom de som ligger under ett annat organs sida i källan.
- **Givet** en bilaga under protokollet med samma filnamn som en bilaga
  under kallelsen
- **När** mötet läses
- **Så** blir bara kallelsens en kandidat. En bilaga som bara står under
  protokollet blir en kandidat.
- **Givet** ett möte som står som samlingsmöte i kommunfilen
- **När** mötet läses
- **Så** ger kommunfilens mönster varje fils typ och datum ur filnamnet.
  En fil vars filnamn inget datum ger står i poolen som saknad (K114).
- **Givet** en fil som inte är en PDF
- **När** mötet läses
- **Så** blir den ingen kandidat och nämns i sammanfattningen.
- **Givet** en mötessida som inte går att hämta
- **När** upptäckten körs
- **Så** läses de andra mötena ändå, mötessidan nämns i sammanfattningen
  med orsaken, och organet får ingen kandidat med mötets datum förrän en
  senare körning hämtar sidan.
- **Givet** kandidater från Meetings Plus
- **När** kandidatlistan skrivs
- **Så** står de efter övriga levande kandidater, med det nyaste mötet
  först över alla organ.
- **Givet** ett samlingsmöte som inte ligger direkt under en organsida
  bredvid någon i källan, eller vars sista del inte har något datum
- **När** kommunfilen läses
- **Så** stoppas körningen innan något hämtas.

## K58 — Menyn följer projektets gemensamma form

Hur och varför står i
[ADR-0081](decisions/0081-menyn-i-projektets-gemensamma-form.md),
[ADR-0082](decisions/0082-en-kommuns-grupper-ar-menyns-poster.md),
[ADR-0084](decisions/0084-handlingar-och-protokoll-i-menyn.md) och
[Webbplatsen](03-ARKITEKTUR.md#webbplatsen).

- **Givet** en sida på webbplatsen
- **När** den byggs
- **Så** har den en `nav class="sajtmeny"` med sajtens namn som länk till
  startsidan och en lista med högst sex poster. Med flera kommuner är
  posterna en undermeny för varje kommun och sist avvikelserna, så att
  fem kommuner ryms.
- **Givet** en webbplats med en enda kommun, som Kungsbackas eller ett
  eget datarepo
- **När** den byggs
- **Så** heter sajten som kommunen, i menyn och sist i varje sidas titel,
  och ingen sidas rubrik upprepar namnet: statussidan heter "Poolens
  status" och kalendern "Kalender". Med flera kommuner heter den
  "Kommunhandlingar", och rubrikerna slutar med kommunens namn.
- **Givet** en webbplats med en enda kommun
- **När** menyn byggs
- **Så** är posterna först "Handlingar och protokoll", en länk till
  startsidan, sedan "Kalender" när kommunen har en, en undermeny per
  grupp i kommunfilen med dess organ utan utskott ("Organen" när filen
  saknar grupper), och sist "Om poolen" med "Poolens status" och
  "Avvikelser".
- **Givet** en webbplats med en enda kommun
- **När** den byggs
- **Så** är startsidan kommunens översikt med tabellen över organen och
  rubriken "Handlingar och protokoll", och `<kommun>.html` finns kvar med
  samma innehåll. Stigen överst på organens, dokumentens och
  sammanträdenas sidor börjar med "Handlingar och protokoll" i stället för
  kommunens namn. Kalendern har ingen stig, eftersom den och översikten
  står bredvid varandra i menyn. Med flera kommuner listar startsidan kommunerna.
- **Givet** en sida vars rubrik är sajtens namn
- **När** den byggs
- **Så** är sidans titel bara namnet, inte namnet två gånger.
- **Givet** en webbplats med flera kommuner och en av dem
- **När** menyn byggs
- **Så** har kommunens undermeny först gruppen "Översikt" med "Alla organ"
  (kommunens sida), "Kalender" när kommunen har en och "Poolens status",
  och sedan en grupp per grupp i kommunfilen med dess organ, utan
  utskott. En kommunfil utan grupper ger gruppen "Organen".
- **Givet** en sida i menyn
- **När** sidan visas
- **Så** är dess länk märkt `aria-current="page"`.
- **Givet** en sida på webbplatsen
- **När** den byggs
- **Så** laddar den `/giffa/sajter.css` och `/giffa/sajter.js`, som lägger
  raden till projektets övriga sajter ovanför menyn; utan skriptet står
  menyn som en lista.

## K59 — Lokaler, remisser och överenskommelser steg för steg

Hur och varför står i
[ADR-0085](decisions/0085-lokaler-remisser-och-overenskommelser-som-spar.md)
och [Lokaler, remisser och
överenskommelser](03-ARKITEKTUR.md#lokaler-remisser-och-överenskommelser).
Issue [#314](https://github.com/moggleif/kungsbackakommun/issues/314).

- **Givet** en kommun med en fil med lokaler och investeringar, remisser
  och yttranden eller överenskommelser och vårdval, där varje rad är ett
  steg med år, fas, en text och en sida i vilket organs dokument som helst
  i poolen som källa
- **När** webbplatsen byggs
- **Så** har varje organ med rader en sida om slaget, i översikten och
  flikarna som de andra sidorna över tid (K39), med en tidslinje och kort
  som redovisningarna (K42).
- **Givet** en fil med en okänd fas eller något annat som stoppar en
  annan spårfil
- **När** webbplatsen byggs
- **Så** stoppas bygget med filen, raden och felet.
- **Givet** en kommun där inget organ har ett visst slags sida, mål och
  direktiv inräknade
- **När** kommunens översikt byggs
- **Så** har tabellen ingen kolumn för den sidan.
- **Givet** sidorna om granskningar och handlingsplaner
- **När** de visas för en region
- **Så** säger texten "revisionen", "styrelsen" och "gemensamma planer",
  inget som bara gäller en kommun.

## K60 — Alla sidor över tid visar samma år

Hur och varför står i
[ADR-0086](decisions/0086-alla-sidor-over-tid-visar-samma-ar.md) och
[Åren på sidorna över tid](03-ARKITEKTUR.md#åren-på-sidorna-över-tid).

- **Givet** en kommun vars äldsta dokument i poolen är från 2013 och en
  webbplats som byggs 2026
- **När** ett organs sida om mål och direktiv eller om ett spår över tid
  byggs
- **Så** har tidslinjen, korten och, på målsidan, grafen, tabellen och Ett
  år i taget en kolumn för varje år 2013–2026, också när organets egna
  rader bara finns några av åren.
- **Givet** en rad i någon av kommunens filer med ett år före poolens
  första år eller efter byggåret, som en budget för nästa år
- **När** sidorna byggs
- **Så** börjar eller slutar alla kommunens sidor över tid med det året.
- **Givet** ett år på målsidan utan dokument från organet och utan mål
- **När** sidan byggs
- **Så** är året en lucka i poolen om det inte ligger efter byggåret.
- **Givet** en målsida vars sista år med mål ligger före kommunens sista år
- **När** den visas
- **Så** står rutan bredvid grafen, urvalet "Gäller" och förvalet i Ett år
  i taget för målens sista år, och Ett år i taget jämför inte målens
  första år med året innan.

## K61 — Kolumner utan streck mellan cellerna hålls isär

Hur och varför står i
[ADR-0087](decisions/0087-kanten-mellan-tva-cellrutor-ar-en-cellgrans.md)
och [Konvertering och kvalitet](03-ARKITEKTUR.md#konvertering-och-kvalitet).
Issue [#318](https://github.com/moggleif/kungsbackakommun/issues/318).

- **Givet** en tabell där varje cell är en fylld ruta och två kolumner
  bara skiljs av att deras rutor möts kant i kant, utan något streck
  emellan
- **När** dokumentet konverteras
- **Så** står kolumnerna i var sin kolumn i tabellen, och texten i den
  ena flätas inte ihop med texten i den andra.
- **Givet** en tabell med streck där en rad har en färgad bakgrund över
  hela bredden
- **När** dokumentet konverteras
- **Så** ger bakgrunden ingen ny cellgräns, som förut.
- **Givet** en tabell där varje cell är en fylld ruta och raderna bara
  skiljs av att deras rutor möts, utan vågrätt streck emellan
- **När** dokumentet konverteras
- **Så** står raderna på var sin rad i tabellen.
- **Givet** två fyllda rutor med text och ett mellanrum emellan, så att
  de inte möts
- **När** dokumentet konverteras
- **Så** blir de ingen tabell, som förut.

## K62 — Protokollens paragrafer går att söka från sajtraden

Hur och varför står i
[ADR-0089](decisions/0089-sokindex-over-protokollens-paragrafer.md)
och [Paragraferna och ärendena](03-ARKITEKTUR.md#paragraferna-och-ärendena); sökningen själv i Giffås K28.

- **Givet** poolens protokoll
- **När** webbplatsen byggs
- **Så** finns `sok.json` i webbplatsens rot med en grupp per kommun,
  *Protokollen i* och kommunens namn (dokumentens grupp står i K96), och
  en post per paragraf, nyast först, med
  paragrafens rubrik, länken till dess sida i protokollet, organet,
  datumet, paragrafens nummer och diarienumren.
- **Givet** knappen *Sök* i projektets sajtrad
- **När** någon söker på ett ord i en paragrafs rubrik, ett diarienummer
  eller ett organ
- **Så** står paragrafen bland träffarna under poolens namn.
- **Givet** en kommun utan protokoll
- **När** webbplatsen byggs
- **Så** har kommunens grupp inga poster.

## K71 — En regions fullmäktigemål heter regionmål

Hur och varför står i
[ADR-0098](decisions/0098-regionmal-ar-ett-eget-slag.md)
och [Mål och direktiv](03-ARKITEKTUR.md#mål-och-direktiv).

- **Givet** en målfil med en rad med slaget `regionmål`
- **När** webbplatsen byggs
- **Så** står målet på organets sida om mål och direktiv som Regionmål,
  i urvalet, i tidslinjen och i antalet per år, och inte som kommunmål
  eller nämndmål.

## K72 — En inskannad bild märks som bild, och en vriden sida läses

Hur och varför står i
[ADR-0099](decisions/0099-inskannade-bilder-markas-och-vridna-sidor-vands.md)
och [Inskannade sidor som inte blir text](03-ARKITEKTUR.md#inskannade-sidor-som-inte-blir-text).
En sida som inte gick att läsa ska vara en sida som en människa behöver
läsa: inte ett foto, en karta eller en tom sida.

- **Givet** en inskannad sida som till största delen är ett foto, en
  karta eller en ritning, och där OCR inte når tröskeln
- **När** sidan konverteras
- **Så** blir sidan `bild`, står i `figurer` och i `tal_obekraftade`,
  och ingen text skrivs; ett dokument vars övriga sidor är `ok` eller
  `tom` blir `full`.

- **Givet** en inskannad sida med text och en bild på en del av sidan,
  där OCR inte når tröskeln med bilden kvar
- **När** sidan konverteras
- **Så** målas bildytan vit och sidan läses om; når den tröskeln blir
  sidan `ocr` med texten utanför bilden, och står i `figurer`.

- **Givet** en inskannad sida som läses med OCR och har en bildyta, som
  ett foto eller en karta
- **När** sidan konverteras
- **Så** står den i `figurer`, också när OCR nådde tröskeln.

- **Givet** en inskannad sida som ligger på sidan eller upp och ner, där
  OCR inte når tröskeln
- **När** sidan konverteras
- **Så** vänds den efter Tesseracts riktning och läses om; når den
  tröskeln blir sidan `ocr`.

- **Givet** en inskannad sida där OCR inte når tröskeln, nästan inget
  är mörkt och Tesseract inte hittar något ord, som en färgad baksida
  eller en sida med bara en liten logga
- **När** sidan konverteras
- **Så** blir sidan `tom`.

- **Givet** en skanning av brus, text som är för dålig för OCR, eller en
  sida med bara en namnteckning
- **När** sidan konverteras
- **Så** blir sidan inte `bild` eller `tom`; vad den blir står i K73.

- **Givet** omkonvertering i kommunfilen och ett dokument som är `full`
  i en äldre version av poolen
- **När** steg 2 körs
- **Så** konverteras det om bara när en senare version kan ändra det, som
  varje annat dokument (K86 ersätter här ADR-0099:s undantag för `full`).

## K73 — Varje sida har känd inläsning

Hur och varför står i
[ADR-0100](decisions/0100-sakra-rader-lases-och-resten-ar-ointressant.md)
och [Inskannade sidor som inte blir text](03-ARKITEKTUR.md#inskannade-sidor-som-inte-blir-text).
Issue [#344](https://github.com/moggleif/kungsbackakommun/issues/344).
Varje sida ska vara läst, tom, en bild eller märkt med varför den inte är
läst. Kartor, ritningar, handskrift, omslag och för liten text lagras
inte, men tryckt text som går att läsa säkert ska bli sökbar.

- **Givet** en inskannad textsida där OCR inte når tröskeln för att en
  underskrift, en logga, en karta eller prickrader drar ner säkerheten,
  men där minst 30 ord står på rader som Tesseract läst säkert
- **När** sidan konverteras
- **Så** blir sidan `ocr` med de säkra raderna, och det som inte lästes
  säkert skrivs inte.

- **Givet** en inskannad plankarta vars bestämmelser står på högkant
- **När** sidan konverteras och inte når tröskeln
- **Så** läses den också vriden 90° åt båda hållen, och den läsning som
  ger flest ord på säkra rader gäller.

- **Givet** en inskannad sida där OCR inte når tröskeln och färre än 30
  ord står på säkra rader, till exempel en ljus karta, en ritning,
  handskrift, ett omslag, för liten text eller en skanning som är för
  dålig för OCR
- **När** sidan konverteras
- **Så** blir den `bild` om den till största delen är en jämn bildyta och
  `tom` om den är nästan tom (K72), och annars `ointressant`; ingen text
  skrivs, och ett dokument vars övriga sidor är `ok`, `tom` eller `bild`
  blir `full`.

- **Givet** en inskannad sida där Tesseract fallerar i en vriden läsning
- **När** sidan läses rad för rad
- **Så** blir sidan `ej-konverterad`.

- **Givet** en granskning för hand (K34) av en sida som inte har någon
  text att lagra
- **När** granskaren märker den
- **Så** får sidan kvaliteten `ointressant` och ingen text.

- **Givet** poolen för en kommun
- **När** `python -m kommunhandlingar.kand_inlasning data` körs
- **Så** står hur många av kommunens sidor som har känd inläsning, alltså
  inte är `ej-konverterad`, andelen i procent, antalet sidor per
  sidkvalitet och antalet dokument utan sidor. Statussidan på
  webbplatsen visar samma andel (K14).

## K74 — Gränssnittet mot ett datarepo flyttas inte tyst

Vad som är gränssnitt står i
[Gränssnittet mot datarepon](03-ARKITEKTUR.md#gränssnittet-mot-datarepon).
Issue [#357](https://github.com/moggleif/kungsbackakommun/issues/357).
Ett eget datarepo, som Region Hallands, installerar en fast version av
paketet och kör dess kommandon.

- **Givet** en ändring som byter namn på, flyttar eller tar bort ett
  kommando, en flagga, en slutkod, en importerad funktion eller ett
  paketdata som ett datarepo använder
- **När** testerna körs i det här repot
- **Så** faller ett test, innan ett datarepo höjer sin version.

## K75 — Testernas täckning syns i varje körning

Hur och varför står i
[ADR-0102](decisions/0102-tackningen-mats-i-ci-med-ett-golv.md).
Issue [#349](https://github.com/moggleif/kungsbackakommun/issues/349).

- **Givet** en körning av kontrollen "Ren kod och tester"
- **När** testerna körs
- **Så** står täckningen per modul, med grenar, i körningens
  sammanfattning, sorterad med den lägsta först, och också de rader som
  körs i datakontrollens arbetsprocesser räknas.

- **Givet** en ändring som tappar så många tester att den totala
  täckningen hamnar under golvet i `pyproject.toml`
- **När** kontrollen körs
- **Så** faller den.

## K76 — Allt över målen i Ren kod går att lista

Ersatt av [K87](#k87--koden-håller-målen-i-ren-kod-och-ci-faller-annars):
när CI håller målen behövs ingen lista över det som ligger över dem
([ADR-0108](decisions/0108-ci-haller-malen-for-koden.md)). Issue
[#350](https://github.com/moggleif/kungsbackakommun/issues/350).

## K77 — En omkörning av konverteringen ändrar inte ett enda tecken

Hur det prövas står under
[Ögonblicksbilden av konverteringen](03-ARKITEKTUR.md#ögonblicksbilden-av-konverteringen).
Issue [#351](https://github.com/moggleif/kungsbackakommun/issues/351).

- **Givet** PDF-fixturerna och facit-utdragen och deras sparade
  ögonblicksbild: kvalitetsfälten i front matter, `.md` och varje CSV
- **När** en ändring av koden flyttar, lägger till eller tar bort ett
  enda tecken i någon av dem, också ett blanktecken eller ordningen
  mellan två tabeller
- **Så** faller ett test och visar raden som skiljer.

- **Givet** en sida som läses med OCR
- **När** testet körs, med eller utan Tesseract och i vilken version som
  helst
- **Så** jämförs bara att sidan gick till OCR, inte vad Tesseract läste.

- **Givet** en ändring som ska ändra utdatan
- **När** någon skriver om ögonblicksbilden med kommandot i
  [01-BIDRA.md](01-BIDRA.md#ögonblicksbilden-av-konverteringen)
- **Så** syns varje ändrat tecken i diffen.

## K78 — En ändring av webbplatsbygget syns sida för sida

Hur det prövas står under
[Ögonblicksbilden av webbplatsen](03-ARKITEKTUR.md#ögonblicksbilden-av-webbplatsen).
Issue [#352](https://github.com/moggleif/kungsbackakommun/issues/352).

- **Givet** en liten påhittad pool med dokument, kalender, mål,
  uppföljningar, varje slags spår, projekt och avvikelser, och webbplatsen
  byggd ur den med en fast byggtid och sparad som en ögonblicksbild
- **När** en ändring av koden flyttar, lägger till eller tar bort ett
  enda tecken i någon fil som bygget skriver, eller en fil tillkommer
  eller försvinner
- **Så** faller ett test och visar filen som skiljer och var.

- **Givet** en ändring som bara flyttar kod
- **När** testet körs
- **Så** är det grönt utan att ögonblicksbilden skrivs om.

- **Givet** en ändring som ska ändra sidorna
- **När** någon skriver om ögonblicksbilden med kommandot i
  [01-BIDRA.md](01-BIDRA.md#ögonblicksbilden-av-webbplatsen)
- **Så** syns varje ändrat tecken i diffen.

- **Givet** ögonblicksbilden
- **När** en sida i bilden länkar med en relativ adress till en fil som
  inte finns där
- **Så** faller ett test och visar sidan och länken
  (`tests/test_lankar.py`, issue
  [#388](https://github.com/moggleif/kungsbackakommun/issues/388)).

## K79 — Steg 2:s kommando gör det nattkörningen räknar med

Prövas i `tests/test_hamta_kommando.py` utan nät, med en påhittad klient
och klocka. Issue
[#353](https://github.com/moggleif/kungsbackakommun/issues/353).

- **Givet** en kandidatlista i en arbetskatalog
- **När** `python -m kommunhandlingar.hamta` körs
- **Så** skrivs utfallet ut, ett antal per rad, och `versioner/<kommun>.csv`
  får en rad per nytt dokument, men ingen rad med `--arkiv` (K53).

- **Givet** en körning med `--del` där delens minuter tar slut medan
  kandidater väntar inom budgeten
- **När** delen slutar
- **Så** är slutkoden 4, de provade kandidaternas källnycklar står i
  `.provade`-filen, och nästa del tar bara de som väntar (K11, ADR-0088).
  När inga kandidater väntar är slutkoden 0.

- **Givet** `omkonvertera` i kommunfilen
- **När** steg 2 startas med eller utan `--utan-omkonvertering`
- **Så** har steg 2 omkonverteringen påslagen bara när kommunfilen
  säger det och flaggan saknas (K8, K53).

- **Givet** en kommunfil som inte följer schemat
- **När** kommandot körs
- **Så** stoppas det med "Stoppad: " och felet, och en felkod.

## K80 — Steg 1:s kommando gör det nattkörningen räknar med

Prövas i `tests/test_upptack_kommando.py` utan nät, med en påhittad klient.
Issue [#354](https://github.com/moggleif/kungsbackakommun/issues/354).

- **Givet** en kommunfil och en arbetskatalog utanför repot
- **När** `python -m kommunhandlingar.upptack` körs
- **Så** skrivs kandidatlistan till `<kommun>.kandidater.json` och
  sammanfattningen ut; med `--arkiv` skrivs i stället arkivets lista till
  `<kommun>.arkiv.kandidater.json`, och arkivets noteringar står i
  sammanfattningen (K2, K16).

- **Givet** en källsida som inte svarar
- **När** kommandot körs
- **Så** står "Stoppad: " och adressen på standard ut, och slutkoden är 3,
  som nattkörningen går vidare vid (ADR-0061).

- **Givet** en arbetskatalog i repot
- **När** kommandot körs
- **Så** stoppas det med "Stoppad: " och felet, och en annan felkod än 3.

## K81 — Facit, figurtolkningen och poolens kommandon prövas genom sin ingång

Kommandona `facit`, `tolkning`, `kand_inlasning`, `arenden`,
`maska_poolen` och `datakontroll` prövas i `tests/test_facit_kommando.py`,
`tests/test_tolkning_kommando.py` och `tests/test_poolkommandon.py`, utan
nät och i temporära kataloger.
Issue [#355](https://github.com/moggleif/kungsbackakommun/issues/355), med
`--urval` från [#376](https://github.com/moggleif/kungsbackakommun/issues/376).

- **Givet** ett urval med ett dokument och en `matt.csv` med en äldre rad
- **När** `python -m kommunhandlingar.facit --spara` körs
- **Så** står måtten för dokumentet och totalt på standard ut, och raden
  för poolens version läggs till i `matt.csv` medan den äldre står kvar
  (K20).

- **Givet** `--urval` med en katalog som inte finns
- **När** `python -m kommunhandlingar.facit` körs
- **Så** stoppar det med ett fel som namnger katalogen.

- **Givet** `--sidor 3,5` eller `--sidor 0` till `tolkning rendera`
- **När** argumenten tolkas
- **Så** blir det sidorna 3 och 5, respektive ett fel om att sidorna
  räknas från 1.

- **Givet** en pool med ett dokument som har otolkade figurer
- **När** `python -m kommunhandlingar.tolkning lista` körs
- **Så** skrivs dokumentet och de otolkade sidorna (K15).

- **Givet** ett original som har ändrats eller inte går att hämta
- **När** `python -m kommunhandlingar.tolkning rendera` körs
- **Så** stoppas det med "Stoppad: " och felet.

- **Givet** en pool med två kommuner
- **När** `python -m kommunhandlingar.kand_inlasning` körs
- **Så** skrivs en rad per kommun, i namnordning (K73).

- **Givet** ett protokoll med ett diarienummer som saknas i `arenden` och
  ett personnummer i texten
- **När** `arenden` och sedan `maska_poolen` körs
- **Så** skriver vart och ett att ett dokument ändrades (K48, K17).

- **Givet** fel antal argument till `kand_inlasning`, `arenden`,
  `maska_poolen` eller `datakontroll`
- **När** kommandot körs
- **Så** stoppas det med kommandots användningstext.

## K82 — Webbplatsens kommando har en ingång som går att pröva

Prövas i `tests/test_webbplats_kommando.py`, i temporära kataloger.
Issue [#356](https://github.com/moggleif/kungsbackakommun/issues/356).

- **Givet** modulen `kommunhandlingar.webbplats.__main__`
- **När** den importeras
- **Så** byggs ingenting.

- **Givet** en arbetskatalog med en kommunfil och en tom avvikelsefil
- **När** `python -m kommunhandlingar.webbplats <utkatalog> <repoadress> <avvikelsefil>`
  körs i den, som ett datarepo kör det
- **Så** skrivs kommunens översikt och sidan med avvikelserna i
  utkatalogen (K14, K33).

- **Givet** fel antal argument
- **När** kommandot körs
- **Så** stoppas det med kommandots användningstext.

## K83 — Webbplatsens skript håller samma gränser som koden och har test

Skripten i `src/kommunhandlingar/webbplats/*.js` kontrolleras av ESLint
och prövas i `tests/js/`, i jsdom. Hur står under
[Webbplatsens skript](03-ARKITEKTUR.md#webbplatsens-skript).
Issue [#359](https://github.com/moggleif/kungsbackakommun/issues/359).

- **Givet** ett skript med en funktion över 15 rader, en fil över 150
  rader, fler än 3 parametrar, nästling över 2 eller komplexitet över 5,
  eller ett test i JavaScript över testernas gränser (30, 250, 4, 3 och 8)
- **När** kontrollen körs i CI
- **Så** faller den och pekar ut raden, som för Python ("Ren kod –
  strikt" i AGENTS.md, K87).

- **Givet** kalendern i ögonblicksbilden av webbplatsen (K78) och en fast
  klocka
- **När** `kalender.js` körs på den
- **Så** visas innevarande månad, eller den första eller sista när
  klockan ligger utanför, listan från idag med dagens sammanträde,
  bläddringen, tidigare sammanträden och urvalet av organ som K22 och
  K32 säger, också när månad och dag har en siffra.

- **Givet** målsidan och initiativsidan i ögonblicksbilden
- **När** `mal.js` och `perspektiv.js` körs på dem
- **Så** visar urvalet bara de valda målen och döljer tomma rubriker,
  ett kommunmåls kort visas med sina fokusområden, historiken öppnas när
  ett mål väljs, också igen, och perspektivet och året följer adressen
  och historiken, som K29, K35 och K50 säger.

- **Givet** ett skript som ändras så att ett av fallen ovan inte längre
  stämmer
- **När** testerna körs
- **Så** faller ett test.

## K84 — Väg H bekräftar tal på skannade sidor bara när kalibreringen inte hittar något fel

Väg H i ADR-0005 läser en skannad sida med RapidOCR och Tesseract, och en
tredje läsning avgör en rad där de är oense. Innan regeln får gälla
poolen kalibreras den mot textlagersidor, med textlagret som facit. Hur
står under [Väg H och kalibreringen](03-ARKITEKTUR.md#väg-h-och-kalibreringen),
och varför i [ADR-0105](decisions/0105-vag-h-kalibreras-mot-textlagersidor.md).
Issue [#411](https://github.com/moggleif/kungsbackakommun/issues/411).

- **Givet** en rad där RapidOCR och Tesseract har samma tal i samma ordning
- **När** väg H avgör raden
- **Så** är raden bekräftad, utan en tredje läsning.

- **Givet** en rad där de två har olika tal
- **När** väg H avgör raden
- **Så** läses raden en tredje gång, och raden är bekräftad bara när den
  tredje läsningen har samma tal som en av de två, och minst ett tal.

- **Givet** en rad med ett upphöjt tecken, som en fotnotssiffra eller
  tvåan i m², eller en rad som själv står upphöjd bredvid en högre rad
- **När** väg H avgör raden
- **Så** är raden aldrig bekräftad, vad läsningarna än säger.

- **Givet** en rad vars ruta går in i en annan ruta på samma rad
- **När** väg H avgör raden
- **Så** är raden aldrig bekräftad, eftersom den kan ha läst en bit av
  grannens tal.

- **Givet** en rad där en siffra står direkt intill en bokstav i någon av
  de två läsningarna, som `K1.` för `Kl.`, eller före ett snedstreck och
  en bokstav, som `1/s` för `l/s`
  ([ADR-0138](decisions/0138-kalibreringen-mater-ett-fryst-urval.md))
- **När** väg H avgör raden
- **Så** är raden aldrig bekräftad.

- **Givet** en rad där `o` eller `O` står utan en bokstav intill i någon
  av de två läsningarna, som `Årskurs o` för `Årskurs 0` i ett typsnitt
  med gemena siffror, eller `o-5` och `o,5 %`, men inte `t.o.m.` eller
  ett `o` först på raden som punkt i en punktlista
  ([ADR-0116](decisions/0116-vag-h-och-ett-o-som-kan-vara-en-nolla.md))
- **När** väg H avgör raden
- **Så** räknas den som en rad som kan ha tal och är aldrig bekräftad,
  så att sidan får obekräftade tal.

- **Givet** poolens data och ett fast frö
- **När** `python -m kommunhandlingar.kalibrering <data> <ut>` körs
- **Så** mäts väg H på 300 sidor med textlager och bekräftade tal, högst
  tre ur varje dokument och en gång per PDF, och samma frö ger samma
  sidor. En PDF vars sha256 ändrats i källan, eller som inte går att
  hämta, mäts inte, står i rapporten och ersätts av nästa dokument i
  urvalet.

- **Givet** att färre sidor än det begärda antalet gick att mäta
- **När** kalibreringen är klar
- **Så** säger rapporten att kravet inte är prövat, och kommandot
  avslutas med kod 1.

- **Givet** en sida i kalibreringen som väg H bekräftar, och en rad på den
  med andra tal än textlagret, med ett upphöjt tecken i textlagret, med
  tal som ingen läsning såg, eller textlagrets tal utanför alla rader
- **När** kalibreringen är klar
- **Så** står raden i `rapport.md` med sina läsningar, och kommandot
  avslutas med kod 1, så att arbetsflödet faller.

- **Givet** ett blanksteg i textlagret som börjar inne i ett synligt
  tecken, som kalkylarkets utfyllnad ovanpå `730`
- **När** kalibreringen läser radens facit
- **Så** är det inget mellanrum, och facit är `730`.

- **Givet** ett tecken i textlagret utanför sidan, som grannsidans
  sidnummer i en PDF ur ett uppslag, ett tecken under en överstrykning
  med tjock penna eller en svart ruta, eller ett tecken som hör till två
  raders rutor
  ([ADR-0138](decisions/0138-kalibreringen-mater-ett-fryst-urval.md))
- **När** kalibreringen läser facit
- **Så** räknas tecknet utanför sidan och tecknet under pennan inte, och
  tecknet i två rutor hör bara till den rad vars mitt är närmast i
  höjdled.

- **Givet** en rad med två tecken tryckta ovanpå varandra, som ett
  sidnummer ovanpå en tabellcell
- **När** kalibreringen mäter den
- **Så** räknas den som `utan-facit`.

- **Givet** en bekräftad rad som läst `1193` där textlagret har `1 193`
- **När** kalibreringen jämför den med facit
- **Så** är raden `ratt`, eftersom tusentalens mellanslag är form.

- **Givet** en rad som rör en bild på sidan, eller som har en vriden
  eller spegelvänd siffra i textlagret
- **När** kalibreringen mäter den
- **Så** räknas den som `utan-facit`, eftersom textlagret inte har
  bildens tal och de vridna siffrornas ordning inte är textens.

## K85 — En skannad sida får bekräftade tal när väg H bekräftar dem

[ADR-0106](decisions/0106-skannade-sidor-far-vag-hs-tal.md). Hur det är
byggt står i
[03-ARKITEKTUR.md](03-ARKITEKTUR.md#väg-h-och-kalibreringen).

- **Givet** en skannad sida vars första läsning med Tesseract når
  tröskeln utan att sidan läses om, och där väg H bekräftar varje rad som
  kan ha tal (K84) och inget tal står utanför raderna
- **När** sidan konverteras
- **Så** är den `ocr`, står inte i `tal_obekraftade`, och dokumentets
  `pipeline` nämner RapidOCR och onnxruntime. Det gäller också en sida
  där ingen av läsningarna ser något tal.

- **Givet** en sådan sida med en rad som RapidOCR och den tredje
  läsningen bekräftat, med andra tal än Tesseracts
- **När** sidan konverteras
- **Så** står RapidOCR:s text i stället för Tesseracts ord på raden, och
  resten av sidans text är Tesseracts.

- **Givet** en sida där en sådan rads ord inte står i följd på en av
  Tesseracts rader, där Tesseracts text inte är dess ord rad för rad,
  eller där talen i den färdiga texten inte är de bekräftade talen, lika
  många gånger
- **När** sidan konverteras
- **Så** läses den som förut och står i `tal_obekraftade`.

- **Givet** en skannad sida där väg H inte bekräftar en rad, där ett tal
  står utanför raderna, eller som lästs om (bildyta, vridning, ord på
  högkant eller säkra rader)
- **När** sidan konverteras
- **Så** står den i `tal_obekraftade`, som förut (ADR-0005).

- **Givet** ett dokument vars `pipeline` nämner RapidOCR och en `ocr`-sida
  som inte står i `tal_obekraftade`
- **När** datakontrollen körs
- **Så** är det inget fel. I ett dokument vars `pipeline` inte nämner
  RapidOCR är det ett fel, som förut.

- **Givet** en miljö där RapidOCR:s modeller inte finns och inte går att
  hämta
- **När** steg 2 startar
- **Så** stoppas körningen innan något dokument läses, som när Tesseract
  saknas.

## K86 — Bara det som en ny version kan ändra konverteras om

[ADR-0107](decisions/0107-omkonvertering-efter-vad-versionen-kan-andra.md).
Issue [#450](https://github.com/moggleif/kungsbackakommun/issues/450). Hur
det är byggt står i
[03-ARKITEKTUR.md](03-ARKITEKTUR.md#inkrementell-körning).
En omkonvertering som inte kan ändra något kostar en hämtning och en
körning i onödan, och en som uteblir lämnar text som en senare version
skulle ha rättat.

- **Givet** poolens version i `pyproject.toml`
- **När** testerna körs
- **Så** har versionen en rad i `src/kommunhandlingar/omkonvertering.toml`
  som säger vad den kan ändra: `alla`, sidkvaliteter eller
  `tal_obekraftade`, och raderna står i versionsordning.

- **Givet** omkonvertering i kommunfilen och ett fullständigt, ogranskat
  dokument, också ett som är `full`, och en version efter den i dess
  `pipeline`, fram till poolens, vars rad är `alla`, har en sidkvalitet
  som en av dokumentets sidor har, eller är `tal_obekraftade` när
  dokumentet har en sida med obekräftade tal
- **När** steg 2 når kandidaten
- **Så** hämtas och konverteras dokumentet om som i K8.

- **Givet** ett sådant dokument som ingen version efter dess egen, fram
  till poolens, kan ändra
- **När** steg 2 når kandidaten
- **Så** hämtas det inte, och `pipeline` och resten av dokumentet står
  kvar orörda.

- **Givet** ett dokument från en nyare version än poolens
- **När** steg 2 når kandidaten
- **Så** hämtas det inte.

- **Givet** ett dokument som är `ej-konverterad` och saknar sidor, eller
  har en sida som är `ej-konverterad`
- **När** poolen har en nyare version än dokumentets
- **Så** hämtas och konverteras det om, eftersom felet kan ha varit
  tillfälligt.

## K87 — Koden håller målen i Ren kod, och CI faller annars

[ADR-0108](decisions/0108-ci-haller-malen-for-koden.md). Issue
[#395](https://github.com/moggleif/kungsbackakommun/issues/395). Hur
gränserna kontrolleras står i
[01-BIDRA.md](01-BIDRA.md#allt-grönt-före-incheckning). Målen i "Ren kod –
strikt" i `AGENTS.md` prövades förut bara i granskningen, och det som
låg över dem togs bort i #347; utan en spärr växer det tillbaka.

- **Givet** en funktion i `src/` eller `scripts/`, i Python eller i
  webbplatsens skript, med fler än 15 rader, fler än 3 parametrar,
  nästling över 2 eller komplexitet över 5
- **När** kontrollen körs i CI
- **Så** faller den och pekar ut funktionen, utom när raden har ett
  undantag med skäl.

- **Givet** en fil i `src/` eller `scripts/`, i Python eller i
  webbplatsens skript, med fler än 150 rader
- **När** kontrollen körs i CI
- **Så** faller den; en fil får inget undantag.

- **Givet** ett test i `tests/` som ligger över målen men inom testernas
  gränser (30 rader per funktion, 250 per fil, 4 parametrar, nästling 3
  och komplexitet 8)
- **När** kontrollen körs i CI
- **Så** godkänns det, och över testernas gränser faller det.

## K88 — Upptäckten når varje källa genom samma gränssnitt

[ADR-0109](decisions/0109-kallorna-bakom-ett-gransnitt.md). Issue
[#370](https://github.com/moggleif/kungsbackakommun/issues/370). Hur
gränssnittet ser ut står i
[03-ARKITEKTUR.md](03-ARKITEKTUR.md#källorna). En ny
publiceringsplattform ska bara behöva sin adapter, ett omslag med
gränssnittets delar och en rad i registret i `adaptrar/kallor.py`, inte
ändringar i upptäckten, konfigurationen och webbplatsen. En projektsidas
fil jämförs med mötessidorna i samma Sitevision-källa.

- **Givet** en källa på en plattform som upptäckten inte känner, med ett
  levande fynd, ett arkiv och en ordning
- **När** steg 1 körs för det levande och för arkivet
- **Så** kommer källans kandidater med i sin ordning, och upptäckten
  importerar ingen enskild adapter.

- **Givet** Kungsbackas och regionens kommunfiler och samma svar från
  källorna
- **När** steg 1 körs före och efter gränssnittet, för det levande med
  inspelade svar och för arkivet med testernas fixturer
- **Så** blir kandidatlistorna och sammanfattningarna identiska, och
  kommunfilernas format är oförändrat.

## K89 — Ett rutnät som inte går ihop till en tabell märker sidan osäker

[ADR-0111](decisions/0111-rutnat-som-inte-gar-ihop-marker-sidan-osaker.md).
Issue [#319](https://github.com/moggleif/kungsbackakommun/issues/319). Hur
det prövas står i
[Konvertering och kvalitet](03-ARKITEKTUR.md#konvertering-och-kvalitet).

- **Givet** ett rutnät av linjer med minst två rader och två kolumner,
  där ett ord inom rutnätets yta inte står i någon cell, till exempel en
  riskmatris där en kolumn saknar högerkant under rubrikraden
- **När** dokumentet konverteras
- **Så** blir rutnätet ingen CSV, texten står kvar i sidans text, och
  sidan märks `tabell-osaker`, också när texten inte har några siffror.
- **Givet** samma rutnät där varje ord står i en cell
- **När** dokumentet konverteras
- **Så** blir det en säker tabell, och sidan kan vara `ok`, som förut.
- **Givet** ett rutnät som inte går ihop, där texten ändå läses som en
  tabell utan lodräta linjer
- **När** dokumentet konverteras
- **Så** märker rutnätet inte sidan, eftersom ingen text ur det står kvar
  i sidans text.

## K91 — Fokusområden under ett kommunmål som bytt rubrik

Issue: [#185](https://github.com/moggleif/kungsbackakommun/issues/185).
Bygger på K27 och K35. Hur och varför står i
[ADR-0114](decisions/0114-fokusomraden-under-ett-omdopt-kommunmal.md)
och [Mål och direktiv](03-ARKITEKTUR.md#mål-och-direktiv).

- **Givet** ett kommunmål som en budget skriver på ett sätt ("Ett
  medskapande samhälle och öppen attityd") och en uppföljning på ett annat,
  med budgetens rubrik i den andras grupp, och fokusområden på budgetens
  sida med budgetens rubrik som huvudmål
- **När** webbplatsen byggs
- **Så** står fokusområdena under kommunmålets spår, i tidslinjen och i
  kortet, och samma fokusområde kan ha båda rubrikerna som huvudmål.
- **Givet** ett fokusområdes spår med huvudmål i två olika kommunmåls
  spår, eller ett huvudmål som inte är ett kommunmål i ett kommunmåls spår
- **När** webbplatsen byggs
- **Så** stoppas bygget när hela filen är läst, och felet säger vilket
  fokusområde och organ det gäller.

## K92 — Det hämtade och nattkörningens gren kan inte ta sig förbi sina gränser

[ADR-0115](decisions/0115-sakerhetsgranser-for-hamtning-och-nattkorning.md).
Issue [#348](https://github.com/moggleif/kungsbackakommun/issues/348).
Poolen läser filer och sidor från internet med tolkar som kan ha fel.
Det som hämtas ska inte kunna läsa lokala filer, fylla disken eller
minnet, eller föra in kod i `main`.

- **Givet** en adress som inte börjar med `https://`, till exempel
  `http:`, `file:` eller `ftp:`
- **När** den ska hämtas
- **Så** hämtas ingenting, inte heller `robots.txt`, och orsaken är
  `inte-https`.

- **Givet** en sida större än 50 MB eller en fil större än 1 GiB
- **När** den hämtas
- **Så** avbryts läsningen vid taket, inget nytt försök görs, och
  orsaken är `for-stor`.

- **Givet** en PDF-sida som i 300 dpi skulle bli en större bild än
  Pillows gräns för en dekompressionsbomb (dubbla `MAX_IMAGE_PIXELS`,
  lite mer än en A0)
- **När** dokumentet konverteras
- **Så** renderas sidan inte: den blir `ej-konverterad` och står i
  `figurer`, och dokumentets övriga sidor läses som vanligt. Tolkningen
  av figurer renderar den i en så liten skala att bilden håller sig under
  Pillows varningsgräns.

- **Givet** en gren från nattkörningen som ändrar något utanför `data/`,
  `versioner/` och `hamtningslage/`, flyttar en fil dit från annat håll, lägger en
  symbolisk länk eller en undermodul där, eller har en merge-commit
- **När** jobbet som pushar grenen och öppnar PR:en körs
- **Så** pushas grenen inte, ingen PR öppnas, ingen automatisk merge slås
  på, och jobbet faller med grenens namn i sammanfattningen.

- **Givet** en gren från nattkörningen som fått en ny commit efter att
  jobbet prövat den
- **När** GitHub ska merga PR:en automatiskt
- **Så** mergas den inte, eftersom mergen bara gäller den prövade
  commiten.

- **Givet** en ändring i en PR
- **När** CI kör "Ren kod och tester"
- **Så** faller den om en PDF är incheckad utanför `tests/fixtures/` eller
  en extern action står på en tagg i stället för en commit, och
  npm-paketen installeras utan sina installationsskript.

## K94 — Beroendenas egna beroenden installeras i låsta versioner

[ADR-0117](decisions/0117-transitiva-beroenden-installeras-ur-lasfiler.md).
Issue [#482](https://github.com/moggleif/kungsbackakommun/issues/482).
En ny version av ett paket som projektet bara använder genom ett annat ska
inte nå CI eller nattkörningen utan en ändring i repot.

- **Givet** ett jobb i CI, nattkörningen, webbplatsen eller kalibreringen
- **När** det installerar projektets Python-paket
- **Så** installeras varje paket i trädet, också setuptools som paketet
  byggs med, i versionen i `uv.lock`, och varje fil prövas mot sin hash.

- **Givet** en ändring av ett beroende i `pyproject.toml` utan en ny
  `uv.lock`, eller i `package.json` utan en ny `package-lock.json`
- **När** CI kör "Ren kod och tester"
- **Så** faller den innan paketen ur den låsfilen installeras.

- **Givet** npm-paketen för webbplatsens skript och Markdown-lint
- **När** CI installerar dem
- **Så** installeras de ur `package-lock.json`, och varje paket prövas mot
  sin `integrity`.

- **Givet** de installerade Python-paketen
- **När** CI letar efter kända sårbarheter
- **Så** granskas de versioner som står i `uv.lock`.

## K95 — Jobben som läser det hämtade kan inte pusha

[ADR-0118](decisions/0118-nattkorningens-tolkning-utan-skrivratt.md).
Issue [#483](https://github.com/moggleif/kungsbackakommun/issues/483).
Nattkörningens jobb läser PDF:er och sidor från internet med tolkar som
kan ha fel. En fil som tar över en tolk ska inte kunna skriva i repot.

- **Givet** nattkörningens jobb för mötessidorna eller arkivet
- **När** det hämtar och konverterar
- **Så** har det bara läsrätt till repot och ingen token i utcheckningen,
  och det som checkats in lämnas vidare som en artefakt, inte som en push.

- **Givet** ett av de jobben som checkat in något, också om det fallit
  efter en incheckad del
- **När** det slutar
- **Så** pushar ett eget jobb, på en ny runner som inte kör något ur
  repot eller ur det hämtade, commitarna på körningens gren, efter
  prövningen i K92, och öppnar PR:en.

- **Givet** ett grennamn från jobbet som läst det hämtade som inte är
  den här körningens och delens gren
- **När** jobbet som pushar körs
- **Så** pushas ingenting, och jobbet faller.

- **Givet** mötenas jobb som checkat in något
- **När** arkivets jobb startar
- **Så** har mötenas gren redan pushats och prövats, och ingenting pushar
  till den efter att dess PR öppnats.

## K96 — Poolens dokument går att söka från sajtraden, och hela texten på GitHub

Hur och varför står i
[ADR-0119](decisions/0119-dokumenten-i-sokindexet-och-texten-pa-github.md)
och [Paragraferna och ärendena](03-ARKITEKTUR.md#paragraferna-och-ärendena).
Issue [#67](https://github.com/moggleif/kungsbackakommun/issues/67).
Sökningen i K62 hittar bara protokollens paragrafer. Den som söker ska
också hitta dokumenten, och se om de är osäkra innan de öppnas.

- **Givet** poolens dokument
- **När** webbplatsen byggs
- **Så** har `sok.json` för varje kommun också en grupp *Dokumenten i*
  och kommunens namn, med en post per dokument, nyast först, med
  dokumentets typ och namn, länken till dokumentets sida, organet,
  datumet och kvaliteten.
- **Givet** ett dokument med obekräftade tal eller osäkra tabeller
- **När** det står bland träffarna
- **Så** säger posten, som dokumentets rad på organets sida, på hur
  många sidor talen är obekräftade och tabellerna osäkra.
- **Givet** knappen *Sök* i projektets sajtrad
- **När** någon söker på ett ord i dokumentets namn, dess typ, organet
  eller datumet i klartext
- **Så** står dokumentet bland träffarna under poolens namn.
- **Givet** kommunens översikt
- **När** den visas
- **Så** länkar den till en sökning i hela texten i kommunens mapp i
  repot på GitHub, och säger att den kräver inloggning och inte söker i
  de största filerna.

## K110 — En kommunfil prövas med ett kommando

Hur och varför står i
[ADR-0133](decisions/0133-kommunfilen-provas-med-ett-kommando.md) och
[Gränssnittet mot datarepon](03-ARKITEKTUR.md#gränssnittet-mot-datarepon).
Issue [#516](https://github.com/moggleif/kungsbackakommun/issues/516).
Ett datarepo ska kunna pröva sin kommunfil i kontrollen på varje PR utan
att skriva Python i arbetsflödet.

- **Givet** en eller flera kommunfiler som följer schemat (K1)
- **När** `python -m kommunhandlingar.konfiguration <kommunfil> …` körs
- **Så** står en rad per fil med filen, kommunens namn och antalet organ,
  och slutkoden är 0.
- **Givet** en kommunfil som inte följer schemat, inte är giltig TOML eller
  inte är UTF-8
- **När** kommandot körs
- **Så** stoppar det med "Stoppad: ", filen och felet, utan traceback, och
  slutkoden är skild från 0.
- **Givet** inga kommunfiler
- **När** kommandot körs
- **Så** stoppar det med användningstexten.

## K113 — Text som inte står rakt och ändrar en tabell märker sidan osäker

Hur och varför står i
[ADR-0136](decisions/0136-tecken-som-inte-star-rakt-i-en-tabell.md) och
[Konvertering och kvalitet](03-ARKITEKTUR.md#konvertering-och-kvalitet).
Issue [#479](https://github.com/moggleif/kungsbackakommun/issues/479).
En cell läses som rak text, så ett tecken på högkant, snett eller upp och
ned i den kan stå i fel ordning i CSV:n, och sådan text intill en tabell
kan få den att tappa en rad.

- **Givet** en tabell med linjer där `73` står upp och ned i en cell
- **När** dokumentet konverteras
- **Så** märks sidan `tabell-osaker`, och sidans tal är obekräftade, så
  att cellens `37` aldrig står i en tabell märkt `ok`.
- **Givet** en tabell där en kolumnrubrik står på högkant
- **När** dokumentet konverteras
- **Så** märks sidan `tabell-osaker`, också när rubriken saknar siffror.
- **Givet** en tabell utan linjer som tappar en rad för att text på
  högkant står intill den
- **När** dokumentet konverteras
- **Så** märks sidan `tabell-osaker`.
- **Givet** samma tabell där allt står rakt, eller där text på högkant
  står i marginalen utan att ändra tabellen
- **När** dokumentet konverteras
- **Så** märker tabellen inte sidan, och sidan kan vara `ok`, som förut.

## K114 — En fil i ett samlingsmöte utan datum i filnamnet står i poolen som saknad

Hur och varför står i
[ADR-0137](decisions/0137-odaterade-filer-i-samlingsmoten-registreras-som-saknade.md)
och [Meetings Plus](03-ARKITEKTUR.md#meetings-plus).
Issue [#513](https://github.com/moggleif/kungsbackakommun/issues/513).
Ett samlingsmöte (K57) läser typ och datum ur filnamnet, och en fil vars
filnamn inget datum ger nämndes förut bara i körningens sammanfattning.

- **Givet** en PDF i ett samlingsmöte vars filnamn inget mönster ger ett
  datum, som `Revisionsrapport IT-säkerhet.pdf`
- **När** upptäckten och steg 2 körs
- **Så** står den i poolen som en `bilaga` under samlingsmötets datum, med
  kvalitet `ej-hamtad`, `fel: utan-datum` och filens adress i
  `kalla_url`, och originalet hämtas inte.
- **Givet** samma fil i nästa körning
- **När** steg 2 körs
- **Så** skrivs dokumentet inte om.
- **Givet** en fil i ett samlingsmöte vars filnamn ger ett datum
- **När** upptäckten körs
- **Så** blir den en kandidat med filnamnets typ och datum och hämtas, som
  förut.
- **Givet** ett filnamn i ett samlingsmöte som ett mönster matchar men
  som inte ger ett giltigt datum, som `Protokoll 2018-31-08.pdf`
- **När** upptäckten körs
- **Så** blir det ingen kandidat, och orsaken nämns i sammanfattningen,
  som förut.
- **Givet** ett dokument med `fel: utan-datum`
- **När** webbplatsen byggs
- **Så** räknas dess datum inte som ett sammanträde och ger ingen lucka
  (K7), men dokumentet står på organets sida med orsaken och källänken.

## K115 — Kalibreringen i en PR mäter ett fryst urval

Hur och varför står i
[ADR-0138](decisions/0138-kalibreringen-mater-ett-fryst-urval.md)
och [Väg H och kalibreringen](03-ARKITEKTUR.md#väg-h-och-kalibreringen).
Issue [#543](https://github.com/moggleif/kungsbackakommun/issues/543).
Kalibreringen (K84) valde förut sidorna ur poolen i varje körning, så att
den föll i en PR utan kodändring när nattkörningen lagt till dokument.

- **Givet** en kalibrering
- **När** den är klar
- **Så** står dokumenten som gav mätta sidor, med de sidor som prövades,
  och en reserv av dem som stod närmast i tur i `urval.csv` i
  utkatalogen. Ett dokument som inte gick att hämta, eller vars sha256
  ändrats, står inte där.
- **Givet** ett sådant urval och `--urval <fil>`
- **När** kalibreringen körs
- **Så** mäts dokumenten i urvalet i tur och ordning, oavsett vad poolen
  innehåller, tills det begärda antalet sidor är mätt.
- **Givet** en PR som ändrar väg H, mätningen, OCR-läsningen, urvalet
  eller beroendena
- **När** arbetsflödet körs
- **Så** mäts det frysta urvalet i `src/kommunhandlingar/kalibrering/urval.csv`.
- **Givet** den första dagen i månaden, eller en körning för hand med
  "poolen" vald
- **När** arbetsflödet körs
- **Så** mäts ett nytt urval ur poolen med det fasta fröet, så att nya
  sorters sidor prövas för sig.

## K116 — En omdirigering tillbaka till samma adress med en kaka följs en gång

Hur och varför står i
[ADR-0139](decisions/0139-kakprovet-foljs-en-gang.md)
och [Hämtningen](03-ARKITEKTUR.md#hämtningen).
Issue [#550](https://github.com/moggleif/kungsbackakommun/issues/550).
Kungsbacka kommuns webbplats svarar ibland en del av GitHubs maskiner med
307 tillbaka till samma adress och en kaka som gäller i fem sekunder. Den
som skickar kakan tillbaka får svaret. Klienten följde inga
omdirigeringar, så upptäckten stoppades i 19 av 100 nattkörningar och 136
dokument i en kalibrering gick inte att hämta.

- **Givet** ett anrop, till `robots.txt` eller någon annan adress, som får
  307 med en `Location` som är samma adress, också med annan
  procentkodning, och minst en kaka i `Set-Cookie`
- **När** det sker
- **Så** görs samma anrop igen direkt, utan att vänta intervallet, med
  kakorna i `Cookie` och samma User-Agent, och svaret på det gäller.
- **Givet** att det andra anropet också får en sådan 307
- **När** det sker
- **Så** följs den inte, och orsaken är `http-307` som förut (K10).
- **Givet** en 307 till en annan adress, eller utan kaka
- **När** det sker
- **Så** följs den inte (K10).
- **Givet** ett anrop efter ett följt prov
- **När** det görs till samma värd
- **Så** väntar det intervallet från det andra anropet. Kakan sparas inte
  till nästa anrop.

## K117 — Lokalbehoven för hela kommunen på en sida, med budgeten för nya lokaler

Hur och varför står i
[ADR-0140](decisions/0140-lokalbehoven-for-hela-kommunen.md)
och [Lokalbehoven för hela kommunen](03-ARKITEKTUR.md#lokalbehoven-för-hela-kommunen).
Issue [#561](https://github.com/moggleif/kungsbackakommun/issues/561).
Lokalförsörjningen är gemensam för kommunens nämnder: fullmäktige beslutar
om lokalplanen i budgeten och om investeringsbudgeten för nya lokaler.
Lokalbehoven följs per nämnd (K36), och det gick inte att se alla
nämndernas behov på ett ställe eller bredvid budgeten.

- **Givet** en kommun med en lokalbehovsfil
- **När** webbplatsen byggs
- **Så** har kommunen en sida om lokalbehoven för hela kommunen, där alla
  organs behov står i en tidslinje och på kort, som på nämndens sida (K36),
  i kommunfilens ordning och med organets namn på raden och kortet.
- **Givet** sidan för hela kommunen
- **När** besökaren väljer ett urval
- **Så** går det att välja ett organ, en fas, eller de behov som står i
  respektive nämnds senaste lokalbehov. Sammandraget räknar behoven per
  fas och per organ.
- **Givet** en kommun med en fil om budgeten för nya lokaler, där varje
  rad är ett belopp i miljoner kronor för en post och ett planår, med en
  sida i ett dokument i poolen som källa
- **När** sidan för hela kommunen visas
- **Så** står beloppen överst, en tabell per post med en rad per budget
  (källans sammanträde) och en kolumn per planår, och varje belopp länkar
  till källans sida.
- **Givet** sidan för hela kommunen
- **När** kommunens sida eller en nämnds lokalbehovssida visas
- **Så** länkar den till sidan för hela kommunen.
- **Givet** en budgetfil med ett planår som inte är fyra siffror, ett
  belopp som inte är ett tal, en tom post, en källa som inte är en sida i
  ett av kommunens organs dokument i poolen, en post, ett planår eller ett
  belopp som inte står som ett eget tal på källans sidor, samma post och
  planår två gånger för samma sammanträde, eller en budgetfil utan kommunfil
- **När** webbplatsen byggs
- **Så** stoppas bygget med filen, raden och felet.

## K118 — Sammanträdets sida i kallelsens avsnitt, länkad till de andra sammanträdena

Hur och varför står i
[ADR-0141](decisions/0141-sammantradenas-sidor-lankas-till-varandra.md)
och [Sammanträdets sida](03-ARKITEKTUR.md#sammanträdets-sida).
Issue [#562](https://github.com/moggleif/kungsbackakommun/issues/562).
Ett ärende i fullmäktige har beretts i nämnden, i kommunstyrelsens
arbetsutskott och i kommunstyrelsen, som alla har en sida punkt för punkt
(K54). Historiken visade paragraferna, men inte punkterna på de andra
sammanträdenas sidor, och dagordningen stod utan kallelsens indelning.

- **Givet** en kallelse där en rad i dagordningens tabell saknar nummer
  och har text bara i ärendets cell, som "Beslutsärenden", "Valärenden"
  eller "Interpellations- och frågedebatt"
- **När** sammanträdets sida byggs
- **Så** står punkterna efter raden under den som rubrik, till nästa
  sådan rad, också en punkt som konverteringen skrev som löptext, och
  punkterna före den första står utan rubrik.
- **Givet** en sådan rad med ett klockslag, som "Paus 14:40-14:50" eller
  "Lunch Kl 11:35-12:05", eller en rad med text i förslagets cell, som
  "Val av justerare"
- **När** sidan byggs
- **Så** är raden ingen rubrik.
- **Givet** ett sammanträde med en dagordning
- **När** sidan byggs
- **Så** står först en översikt med en rad per punkt under avsnittens
  rubriker: numret, rubriken med länk till punkten och, när beslutet
  finns i protokollet, beslutets paragraf.
- **Givet** en paragraf i en punkts historik som är beslutet för en punkt
  på ett annat sammanträdes sida
- **När** sidan byggs
- **Så** länkar raden i historiken också till den punkten.
- **Givet** en paragraf som är beslutet för flera punkter
- **När** sidan byggs
- **Så** länkar ingen historik eller hänvisning till någon av punkterna,
  bara till paragrafen i protokollet.
- **Givet** ett förslag i kallelsen som hänvisar till en paragraf med
  datum och nummer, som `KS 2026-08-25, § 188`, och en paragraf i punktens
  historik med det datumet och numret, och ingen annan
- **När** sidan byggs
- **Så** länkar hänvisningen till paragrafens punkt på det sammanträdets
  sida, eller, utan en sådan punkt, till paragrafen i protokollet. En
  hänvisning utan en sådan paragraf, eller med två, står kvar som text.

## K119 — Motioner och interpellationer att följa på organets sida

Hur och varför står i
[ADR-0142](decisions/0142-motioner-och-interpellationer-att-folja.md),
[Interpellationer](03-ARKITEKTUR.md#interpellationer) och
[Att följa](03-ARKITEKTUR.md#att-följa).
Issue [#562](https://github.com/moggleif/kungsbackakommun/issues/562).
Fullmäktiges motioner följdes steg för steg (K37), men det gick inte att
se vilka som var nya, vilka som bereddes och vilka som var avgjorda utan
att läsa hela sidan. Interpellationerna fanns inte alls.

- **Givet** en kommun med en fil `interpellationer/<kommun>.csv`, där
  varje rad är ett steg för en interpellation: `anmald` med partiet som
  avsändare, `bordlagd`, `besvarad` eller `avskriven` (sedan K121 med
  avsändaren i varje steg), med en sida i ett protokoll som källa
- **När** webbplatsen byggs
- **Så** får varje organ med rader en sida "Interpellationer" som
  initiativärendenas (K37), och bygget stoppas med raden när texten eller
  partiet inte står på källans sida. Två interpellationer med samma ämne
  är två kort.
- **Givet** ett organ med motioner, initiativärenden eller
  interpellationer
- **När** organets sida byggs
- **Så** står överst "Att följa", med en ruta per slag och tre kolumner:
  de nya, som bara har det första steget (väckt eller anmäld), de
  pågående och de avslutade, som har ett avslutande steg (bifall, avslag,
  besvarat, uppföljning eller genomfört för initiativen, besvarad eller
  avskriven för interpellationerna). Varje kolumn har antalet, och varje
  rad sakens namn med länk till kortet, avsändaren och det senaste steget
  med sammanträdets datum, eller stegets år när källan är ett senare
  dokument. De avslutade visas fem i taget, de senaste först;
  alla står på slagets sida.
- **Givet** en ny eller pågående sak vars senaste steg är mer än ett år
  äldre än det senaste steget bland organets saker av slaget
- **När** organets sida byggs
- **Så** står den inte i listan, men räknas i kolumnens antal och i en
  rad under listan, eftersom att inget nytt steg står i poolen kan vara
  en lucka i poolen.
- **Givet** ett organ utan sådana rader
- **När** organets sida byggs
- **Så** har den ingen ruta "Att följa".

## K120 — Året lokalen ska vara klar enligt lokalplanen, behov för behov

Hur och varför står i
[ADR-0143](decisions/0143-aret-lokalen-ska-vara-klar.md)
och [Lokalbehov](03-ARKITEKTUR.md#lokalbehov).
Issue [#565](https://github.com/moggleif/kungsbackakommun/issues/565).
Kommunbudgetens lokalplan markerar för varje löpnummer det år lokalen ska
vara klar att tas i bruk, i en kolumn per år. Det är kommunens
prioritering i tid, och den flyttas mellan budgetarna. Markeringen har
ingen kolumn i poolens text.

- **Givet** ett behov som står i en budgets lokalplan med en markering i
  ett eller flera års kolumner
- **När** lokalbehovsfilen skrivs
- **Så** har behovet steget `klar` det året budgeten kom, med åren som
  värde, löpnumrets rad som text och lokalplanens sida som källa.
- **Givet** ett steg `klar`
- **När** webbplatsen byggs
- **Så** står det med en egen form i tidslinjen och på kortet på nämndens
  sida och på sidan för hela kommunen, och varje år i värdet ska stå på
  källans sida.
- **Givet** sidan för hela kommunen och behov med steget `klar`
- **När** den visas
- **Så** finns en tabell med en rad per sådant behov och en kolumn per
  budget, där varje år länkar till källans sida.
- **Givet** ett steg `klar` utan värde, med något annat än årtal åtskilda
  av komma, eller med ett år som inte står på källans sida
- **När** webbplatsen byggs
- **Så** stoppas bygget med filen, raden och felet.

## K121 — Frågorna följs, och korten och punkterna hänger ihop

Hur och varför står i
[ADR-0144](decisions/0144-fragor-och-kortens-lank-till-punkten.md),
[Interpellationer](03-ARKITEKTUR.md#interpellationer),
[Frågor](03-ARKITEKTUR.md#frågor) och
[Sammanträdets sida](03-ARKITEKTUR.md#sammanträdets-sida).
Issue [#568](https://github.com/moggleif/kungsbackakommun/issues/568).
Efter K118 och K119 gick det att gå från en punkt till korten, men inte
tillbaka. Punkter som val och anmälningar sades sakna en handling som de
aldrig väntades ha. Interpellationer vars anmälan inte stod i poolen fick
ingen avsändare, och frågorna till fullmäktige följdes inte alls.

- **Givet** ett steg på ett kort på sidorna över tid, vars källa är en
  sida i ett protokoll som bara en paragraf täcker, och paragrafen är
  beslutet för en punkt på ett sammanträdes sida
- **När** webbplatsen byggs
- **Så** länkar steget, efter källan, också till punkten. Täcker flera
  paragrafer sidan länkas ingen punkt, eftersom det inte går att säga
  vilken av dem steget gäller.
- **Givet** en punkt utan egen handling och utan förslag till beslut i
  kallelsen, som ett val, en anmälan eller information
- **När** sammanträdets sida byggs
- **Så** står att punkten inte har någon egen handling i handlingarna,
  och att punkter utan förslag ofta inte har det. "Ingen egen handling
  hittad" står bara där punkten har ett förslag, eller där förslaget
  inte gick att läsa.
- **Givet** ett steg för en interpellation
- **När** webbplatsen byggs
- **Så** har varje steg, inte bara anmälan, partiet som källan anger vid
  steget som avsändare, och bygget stoppas när det saknas eller inte
  står på källans sida. En interpellation utan anmälan i poolen får då
  sin avsändare ur svaret eller bordläggningen.
- **Givet** en kommun med en fil `fragor/<kommun>.csv`, där varje rad är
  ett steg för en fråga: `anmald`, `bordlagd` eller `besvarad`, med
  partiet som avsändare och en sida i ett protokoll som källa
- **När** webbplatsen byggs
- **Så** får varje organ med rader en sida "Frågor" som
  interpellationernas, och frågorna står i "Att följa" (K119) med
  `besvarad` som avslutande steg. En fråga som anmäls och besvaras vid
  samma sammanträde har båda stegen på samma sida.

## K122 — Kalenderns rutor ryms i sin cell

Hur står i [Kalendern](03-ARKITEKTUR.md#kalendern).
Issue [#575](https://github.com/moggleif/kungsbackakommun/issues/575).
Rutan har organets förkortning (K22), som är organets id. Kungsbackas id
är korta, men Region Hallands är upp till 25 tecken, och rutan lade sig
då över dagen bredvid.

- **Givet** ett sammanträde i ett organ vars förkortning är längre än
  cellen är bred
- **När** kalendersidan visas, på bred skärm som i mobilen
- **Så** ryms rutan i sin cell, i månadsvyn som i listan, och texten
  bryts inne i rutan i stället för att gå över i cellen bredvid. En
  förkortning som ryms i cellen bryts inte.

## K123 — Sammanträdets sida länkar inspelningen

Hur står i [Inspelningarna](03-ARKITEKTUR.md#inspelningarna).
Issue [#578](https://github.com/moggleif/kungsbackakommun/issues/578).
Region Halland sänder regionfullmäktige och lägger inspelningarna på en
egen sida, och datarepot har en rad per inspelning i en fil skriven för
hand ([ADR-0146](https://github.com/moggleif/regionhalland/pull/102)).

- **Givet** en kommun med en fil `inspelningar/<kommun>.csv` som har en
  rad för ett sammanträde med en egen sida (K54)
- **När** webbplatsen byggs
- **Så** har sammanträdets sida, efter dokumenten, en länk till
  inspelningen med plattformens namn, sändningens längd när filen har
  den, en länk till textningen när filen har den, och källan. Ett
  sammanträde utan rad har inget om inspelningar.

- **Givet** en rad i filen med ett organ som inte står i kommunfilen, ett
  datum som inte är ÅÅÅÅ-MM-DD, ett sammanträde utan mapp i poolen, en
  okänd plattform, en adress, textning eller källa som inte börjar med
  `https://`, en längd som inte är ett heltal i sekunder, eller ett
  sammanträde som redan har en rad
- **När** webbplatsen byggs
- **Så** stoppas bygget med filen, raden och vad som är fel.

## K124 — Inspelningens textning lagras som text

Hur står i [Textningarna](03-ARKITEKTUR.md#textningarna).
Issue [#579](https://github.com/moggleif/kungsbackakommun/issues/579).
Region Hallands inspelning av regionfullmäktige 2026-04-29 har en svensk
textning hos plattformen, och textning är text som poolen kan lagra
(ADR-0001).

- **Givet** en rad i `inspelningar/<kommun>.csv` med en textning
- **När** `python -m kommunhandlingar.textning <kommunfil>` körs
- **Så** hämtas textningen artigt och skrivs som Markdown i
  `textningar/<kommun>/<organ>/<år>/<datum>.md`, med front matter som
  säger varifrån den kom, och en replik per stycke med tiden i
  inspelningen. Personuppgifter maskas som i poolen (K17).

- **Givet** en textning med samma adress och sha256 som filen redan har
- **När** kommandot körs igen
- **Så** skrivs filen inte om. En ny adress eller ett nytt innehåll
  skriver om den.

- **Givet** en textning som inte är WebVTT, en adress som inte går att
  hämta, eller en kommun utan inspelningsfil
- **När** kommandot körs
- **Så** stoppas det med "Stoppad: " och vad som är fel, och ingen fil
  skrivs för den raden.

## K125 — Hämtningsläget går att läsa utifrån

Hur står i [Hämtningsläget](03-ARKITEKTUR.md#hämtningsläget).
Issue [#662](https://github.com/moggleif/kungsbackakommun/issues/662).
PolitikSveriges startsida visar på en karta hur långt hämtningen kommit i
varje kommun och region, och behöver talen från varje datarepo.

- **Givet** en kandidatlista ur de levande källorna
- **När** steg 2 är klart, eller en del av det
- **Så** står det i `hamtningslage/<kommun>.json` hur många dokument
  källorna har, och hur många av dem som är hämtade. Ett dokument som
  väntar eller inte gick att hämta är hittat men inte hämtat. En fil som
  upptäckten inte kunde göra till en kandidat är inte hittad.

- **Givet** arkivets kandidatlista
- **När** steg 2 körs med `--arkiv`
- **Så** ändras inte filen: arkivet fyller luckor i det som källorna inte
  längre har.
