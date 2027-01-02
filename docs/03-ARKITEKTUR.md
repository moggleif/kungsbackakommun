# Arkitektur

Det här beskriver hur poolen är tänkt att byggas. Upptäckten (steg 1)
och hämtningen och konverteringen (steg 2) finns som kod; indexet (steg 3)
byggs med webbplatsen ([Steg 3: indexet](#steg-3-indexet)). Där koden
finns är det koden som gäller, och dokumentet rättas efter den.
*Varför* står i [docs/decisions/](decisions/).

## Flödet

```text
kommuner/<kommun>.toml
        │
        ▼
1. upptäck   adaptrar per plattform  →  kandidatlista: organ, datum, typ, URL,
                                         källa, källnyckel, filnamn, delar, namn
        │
        ▼
2. hämta och konvertera, ett dokument i taget
             jämför med front matter →  hoppa över, eller:
             artig HTTP-klient        →  PDF i en temporär fil utanför repot
             konvertering             →  .md + tabeller som .csv, personuppgifter
                                         maskade, PDF:en raderas
        │
        ▼
3. indexera   med webbplatsen         →  index över alla dokument och llms.txt
```

Steg 1 och 2 är egna kommandon; steg 3 körs när webbplatsen byggs. Steg 1
läser bara kommunfilen och källorna; steg 2 läser kandidatlistan och
dessutom poolens front matter, som är tillståndet; steg 3 läser poolens
front matter, kommunfilen och filerna skrivna för hand. Kandidatlistan skrivs till en arbetskatalog utanför repot
och tas fram på nytt vid varje körning. Steg 1 och 2 körs två gånger:
först för de levande källorna och sedan, med `--arkiv`, för arkivet
([Arkivet](#arkivet)).

### Inkrementell körning

Hur och varför står i
[ADR-0004](decisions/0004-inkrementell-korning-poolen-ar-tillstandet.md).

- **Poolen är tillståndet.** Det finns ingen separat tillståndsfil. Steg 2
  läser front matter i `data/<kommun>/` och slår upp varje kandidat på
  `kallnyckel` och `tidigare_kallnycklar`.
- **Adressen är signalen.** Vilka kandidater som hämtas står i K8. Adressen
  jämförs som sträng; adaptern ger alltid samma form av samma adress.
- **Upptäckten ger högst en kandidat per källnyckel.** Finns filen på flera
  adresser väljer adaptern den som gäller, annars skulle körningarna
  turas om att hämta varandras adresser. Valet är stabilt: en ny kopia av
  oförändrat innehåll, till exempel en ny ögonblicksbild i Internet
  Archive, ger inte en ny kandidat. Hur arkivet väljer kopia står i
  [Arkivet](#arkivet).
- **PDF:en finns bara medan dokumentet behandlas.** Den hämtas till en
  temporär fil utanför repot och raderas när dokumentet är konverterat,
  även om konverteringen misslyckas.
- **Tabellerna först, `.md` sist.** Tabellkatalogen ersätts som helhet, så
  att inga tabeller från en äldre version blir kvar. Sedan skrivs `.md`
  till en temporär fil i samma katalog, med ett namn som inte slutar på
  `.md`, som byter namn till den rätta. Avbryts körningen
  emellan står nya tabeller bredvid den gamla `.md`; dess `kalla_url` är
  då fortfarande den gamla, så nästa körning gör om dokumentet. En sådan
  körning checkas aldrig in (se nedan).
- **Det som en senare version kan ändra konverteras om**, när
  kommunfilen har `omkonvertera = true` (K8, K86,
  [ADR-0019](decisions/0019-omkonvertering-efter-poolens-version.md),
  [ADR-0107](decisions/0107-omkonvertering-efter-vad-versionen-kan-andra.md)).
  Utan den räknas versionen inte, som före ADR-0019. Tabellen
  `src/kommunhandlingar/omkonvertering.toml` säger för varje version av
  poolen vad den kan ändra: `alla`, sidkvaliteter (dokumentet har en sida
  med en av dem i `kvalitet_per_sida`) eller `tal_obekraftade`
  (dokumentet har en sida med obekräftade tal). Ett fullständigt dokument
  som en version efter den i dess `pipeline`, fram till poolens, berör
  hämtas igen från `kalla_url` och konverteras om, efter alla andra
  kandidater i samma lista; versionerna jämförs som tal. Ett dokument som
  ingen sådan version berör lämnas orört, med sin `pipeline`, eftersom
  varje senare version skriver samma sak för det. Ett dokument från en
  nyare version än poolens lämnas också orört, och ett dokument som är
  `ej-konverterad` utan sidor, eller som har en sida som är
  `ej-konverterad`, berörs av varje ny version. Prövningen
  görs ur front matter, utan anrop, i varje körning. PDF:en sparas inte
  mellan körningarna; den hämtas igen. Ett granskat dokument konverteras
  inte om ([Granskade dokument](#granskade-dokument)).
- **Det som en gång tagits in tas inte bort** (K12,
  [ADR-0007](decisions/0007-poolen-ar-en-ogonblicksbild.md)). Ett
  dokument står kvar när det försvinner ur källan, och historiken på
  `main` skrivs inte om.
- **Ett misslyckat hämtningsförsök** skriver aldrig över en fullständig
  `.md`. Har dokumentet ingen ger försöket en `.md` med kvalitet
  `ej-hamtad`, försökets tid i `hamtad` och orsaken i `fel` (K6); den bär
  också dokumentets plats. Den filen skrivs om bara när `fel` eller
  `kalla_url` ändras, så att en körning utan ändringar inte ger några
  diffar.

### Ordningen kandidaterna tas i

Vilken ordning står i K13, och hur och varför i
[ADR-0010](decisions/0010-ordningen-organ-for-organ.md). Ordningen
mellan organ är `[[organ]]`-listans ordning i kommunfilen; det finns
inget eget fält för den. Ordningen inom ett organ står i koden och är
densamma för alla kommuner. Arkivets lista tas nyast först
([ADR-0018](decisions/0018-wayback-sist-nyast-forst-och-bara-luckor.md)),
och så också kandidaterna från Meetings Plus, som har hela historiken
levande och står sist i den levande listan
([ADR-0080](decisions/0080-meetings-plus-las-motessidorna-nyast-forst.md)).

### Körning och incheckning

Hur och varför står i
[ADR-0006](decisions/0006-schemalagd-korning-i-actions-och-data-direkt-till-main.md)
och, för hur datat når `main`,
[ADR-0015](decisions/0015-nattkorningen-pa-egen-gren-och-pr.md) och
[ADR-0052](decisions/0052-nattkorningen-mergar-sin-pr-sjalv.md).
Vad en körning gör när budgeten tar slut, när kontrollerna faller och när
två startas står i K11.

- **Pipelinen är ett kommando** som inte vet var det körs.
  `.github/workflows/nattkorning.yml` startar det varje natt och för hand
  (`workflow_dispatch`), i en `concurrency`-grupp utan
  `cancel-in-progress`. Gruppen håller högst en körning i kö; en senare
  start ersätter den som väntar. Medan arkivet har kandidater som väntar
  startar schemat två körningar om dygnet; den andra raden i `cron` tas
  bort när arkivet är ikapp (ADR-0061). Körningen har två jobb
  ([ADR-0077](decisions/0077-motessidorna-forst-och-en-versionslogg.md)):
  `moten` kör upptäckten och steg 2 för varje kommunfil i `kommuner/`
  utan omkonvertering (`--utan-omkonvertering`), och checkar in; `arkiv`
  startar när dess gren pushats, från den eller, utan gren, från `main`.
  Grenen finns också när `moten` föll efter en incheckad del. Det gör upptäckten om och kör steg 2 för de
  levande källorna, som då har omkonverteringen kvar och det som kommit
  sedan mötenas jobb, och sedan detsamma med `--arkiv`. Varje
  jobb checkar in och får sin PR för sig. De levande källornas steg är
  samma i båda jobben, `.github/actions/levande`.
- **Steg 2 körs i delar om 15 minuter** (`hamta --del 15`,
  `.github/nattkorning/hamta_i_delar.sh`,
  [ADR-0088](decisions/0088-nattkorningen-sparar-var-femtonde-minut.md)).
  Efter varje del kontrolleras det klara och checkas in
  (`.github/nattkorning/spara.sh`). Steg 2 avslutar med
  kod 4 när delen tog slut och kandidater väntar inom budgeten; då börjar
  nästa del. En kandidat som provats i en del står i
  `<kommun>[.arkiv].kandidater.provade` bredvid kandidatlistan och tas inte
  om i nästa del, så att ett dokument som inte går att hämta inte äter
  varje del. Faller en kontroll stoppar jobbet, och det som checkats in
  står kvar. Arkivets steg får falla utan att stoppa jobbet, så efter det
  checkas det in som kommit sedan den sista delen. Grenens namn bestäms
  när jobbet startar och har körningens försök med, så att en omkörning
  får en egen gren. `.github/actions/grenen` lägger till sist, också när
  jobbet fallit, jobbets commitar sedan utcheckningen i en git-bundle i
  en artefakt med grenens sista led som namn, som sparas i sju dagar, och
  ger grenens namn och bas som output.
  Stoppas upptäckten i en kommuns levande källor av en källsida (kod 3)
  hoppar jobbet över kommunens levande steg 2, skriver det i
  sammanfattningen och går vidare (ADR-0061); upptäckten skriver inget i
  `data/`. Ett annat fel i upptäckten stoppar jobbet. Ett fel i arkivets steg
  stoppar inte jobbet (`continue-on-error`), så att det levande ändå
  kontrolleras och checkas in.
- **Varje körning börjar från en ren utcheckning av `main`**, och arkivet
  från mötenas gren, så att arkivets gren bygger på den och de två PR:erna
  inte krockar.
- **Tidsbudget, räknat från varje jobbs start** (`hamta --start`). Efter 5
  timmar startas inget nytt dokument. Efter 5 timmar och 30 minuter
  avbryts det pågående dokumentet (`SIGALRM`), utom medan det skrivs: då
  skrivs det klart. Ett avbrutet dokument har inte skrivit något, eftersom
  allt skrivs efter hämtning och konvertering och PDF:en ligger utanför
  repot. Det nämns i sammanfattningen, och körningen går vidare till
  kontrollerna. Varje dokument har också en egen gräns: tar
  konverteringen mer än 30 minuter avbryts den, och dokumentet skrivs som
  `ej-konverterad` med `fel: tidsgrans` innan körningen tar nästa
  kandidat (K52,
  [ADR-0075](decisions/0075-ett-dokument-far-en-egen-tidsgrans.md)). En
  omkonvertering av samma original som når gränsen lämnar ett dokument
  med text orört, och nästa körning försöker igen.
  Kommer den hårda gränsen först går den före. Resten av tiden fram till
  Actions gräns på 6 timmar per jobb är till för kontrollerna och artefakten. Budgeten är vår egen och följer
  GitHubs gräns ([Actions limits](https://docs.github.com/en/actions/reference/limits),
  kontrollerat 2026-10-07); ändrar GitHub gränsen ändras budgeten.
- **Datakontrollerna körs innan något checkas in**, och sedan att bara
  filer under `data/`, `versioner/` och `hamtningslage/` har ändrats och
  att inget av dem är binärt. Faller något checkas ingenting mer in.
- **Varje jobb får en egen gren**,
  `nattkorning/<datum>-<körningens id>-<försök>-moten` och `-arkiv`, och datat
  når `main` genom en PR, där "Ren kod och tester" kör samma
  kontroller. Har körningen inte ändrat något pushas ingen gren. Mergen
  till `main` bygger om webbplatsen. Grenen får sin PR också när jobbet
  fallit efter en incheckad del, eftersom varje incheckad del klarat
  kontrollerna, men inte när körningen avbrutits för hand: då pushas
  ingenting, och det incheckade finns bara i artefakten (ADR-0118).
- **Jobben som läser det hämtade kan inte pusha** (K95,
  [ADR-0118](decisions/0118-nattkorningens-tolkning-utan-skrivratt.md)).
  `moten` och `arkiv` har `contents: read` och checkar ut med
  `persist-credentials: false`. Grenen pushas, och PR:en öppnas, i ett
  eget jobb på en ny runner, utan utcheckning, som får grenens namn och
  bas som jobb-output och delen, `moten` eller `arkiv`, från anroparen.
  Det är ett återanvänt workflow, `.github/workflows/nattkorning-pr.yml`,
  som båda jobben anropar, och det enda med `contents: write`. Jobbet
  hämtar `main`s och basens commits och träd utan filinnehåll, och sedan
  bundlens commitar ur artefakten, och kör ingenting ur repot. Det pushar
  ingenting om grennamnet inte är körningens och delens, i något försök,
  eller om grenen
  ändrar något annat än vanliga filer i `data/`, `versioner/` och
  `hamtningslage/` eller har en merge-commit (K92, ADR-0115). Annars pushar det grenen med jobbets
  egen token.
- **Körningen öppnar PR:en själv** när hemligheten `NATTKORNING_TOKEN`
  finns, och slår på automatisk merge för den prövade commiten, i samma
  jobb som pushar; bara det jobbet får hemligheten. Utan hemligheten
  öppnar en människa eller agent PR:en från den pushade grenen.
  Arkivets jobb startar när mötenas PR-jobb är klart och checkar ut
  mötenas gren medan dess PR kan mergas; det förutsätter att GitHub inte
  tar bort grenar efter merge (*Automatically delete head branches* är
  avslaget). Ingenting pushar till mötenas gren efter dess PR-jobb.

Datakontrollerna, i körningen och i CI
(`python -m kommunhandlingar.datakontroll data`, utom binärerna):

- Inga binärer utom små testfixturer (ADR-0001).
- Varje `.md` under `data/` har front matter enligt
  [Front matter](#front-matter).
- Sökvägen stämmer med front matter: kommun, organ, år, datum, löpnummer,
  typ och namn enligt [Katalogstruktur](#katalogstruktur).
- Varje `.tabeller/`-katalog har sin `.md`, och varje CSV i den följer
  [Tabeller](#tabeller).
- Inga temporära filer finns under `data/`.
- Front matter hänger ihop: `ej-hamtad` har ett `fel` och inga
  originalfält, `sidor` stämmer med `kvalitet_per_sida`, och varje sida
  som är `ocr`, `bild` eller `ej-konverterad` står i `tal_obekraftade`,
  utom i ett granskat dokument och utom en `ocr`-sida i ett dokument vars
  `pipeline` nämner RapidOCR, där väg H kan ha bekräftat talen, och
  `granskad` är `null` eller ett datum
  ([Granskade dokument](#granskade-dokument)).
- Figurerna och tolkningarna hänger ihop, och varje tal i en tolkad CSV
  står i sidans text, enligt [Tolkade figurer](#tolkade-figurer).
- Ingen text eller tabell har styrtecken (#257); de skrivs som `�`.
- Ingen text eller tabell har personuppgifter som maskningen skulle ta
  bort, enligt [Personuppgifter](#personuppgifter).

Bara i körningen, eftersom en vanlig PR ändrar kod och dokument: att
körningen bara har ändrat filer under `data/`, `versioner/` och
`hamtningslage/`.

### Gränssnittet mot datarepon

Ett eget datarepo, som Region Hallands, installerar en fast version av
paketet ur `kodversion.txt` och kör kommandona i sina arbetsflöden
([ADR-0080](decisions/0080-meetings-plus-las-motessidorna-nyast-forst.md)).
Gränssnittet är det som datarepona och nattkörningen här anropar;
`tests/test_granssnitt.py` faller om något av det flyttas eller byter
namn (K74):

- `python -m kommunhandlingar.upptack <kommunfil> <arbetskatalog>` med
  `--arkiv` och `--start <sekunder sedan 1970>`, och slutkoden 3 när
  källan stoppade.
- `python -m kommunhandlingar.hamta <kommunfil> <arbetskatalog>` med
  `--arkiv`, `--start`, `--del <minuter>` och `--utan-omkonvertering`,
  och slutkoden 4 när delen tog slut.
- `python -m kommunhandlingar.datakontroll <data>`, med slutkoden 1 vid
  fel.
- `python -m kommunhandlingar.webbplats <utkatalog> <repoadress> <avvikelsefil>`,
  körd i repots rot; argumenten låses i `tests/test_webbplats_kommando.py`
  (K82).
- `python -m kommunhandlingar.konfiguration <kommunfil> …`, som läser
  varje kommunfil med `las` och stoppar med "Stoppad: ", filen och felet
  när en inte följer schemat (K110,
  [ADR-0133](decisions/0133-kommunfilen-provas-med-ett-kommando.md)).
- `python -m kommunhandlingar.textning <kommunfil>`, som skriver inspelningarnas textning och stoppar med "Stoppad: " (K124).
- `from kommunhandlingar.konfiguration import las`.
- `hamtningslage/<kommun>.json`, som steg 2 skriver och PolitikSveriges
  startsida läser ([Hämtningsläget](#hämtningsläget), K125).
- Katalogerna: kommunfilen ligger i en katalog i repots rot, och
  `hamtning.toml` och `data/` ligger i roten.
- Paketdatat: varje fil i `webbplats/` som inte är Python följer med
  paketet genom mönstren i `pyproject.toml`.

Ändras något i listan behöver datarepona ändras när de höjer sin version.

### Hämtningsläget

Hur och varför står i
[ADR-0149](decisions/0149-hamtningslaget-skrivs-av-steg-2.md) (K125).

`hamtningslage/<kommun>.json` skrivs när steg 2 utan `--arkiv` är klart,
också efter en del, och har två heltal:

| Fält      | Värde                                                            |
| --------- | ---------------------------------------------------------------- |
| `hittade` | Antalet källnycklar i den senaste upptäckten av de levande källorna. |
| `hamtade` | Hur många av dem som är källnyckel, nu eller tidigare, för ett dokument i poolen med en annan `kvalitet` än `ej-hamtad`. |

Filen har ingen tid, så att en körning utan ändringar inte ger en PR. En
fil som upptäckten inte kunde göra till en kandidat räknas inte som
hittad. Är `hittade` 0 är läget okänt, inte 0 %.

### Versionsloggen

Hur och varför står i
[ADR-0077](decisions/0077-motessidorna-forst-och-en-versionslogg.md) (K53).

`versioner/<kommun>.csv` har en rad för varje version av ett dokument som
poolen sett i en levande källa sedan 2026-11-15. Steg 2 utan `--arkiv`
läser poolens front matter före och efter, och skriver en rad för varje
källnyckel som efter steg 2 inte fanns före eller har en annan
`kalla_url` eller `sha256` än före, också när steg 2 stoppas av ett fel.
Raderna läggs till sist i filen; inget skrivs om.

| Kolumn       | Värde                                                         |
| ------------ | ------------------------------------------------------------- |
| `sedd`       | när steg 2 var klart, UTC i ISO 8601                          |
| `organ`      | ur front matter                                               |
| `datum`      | ur front matter                                               |
| `typ`        | ur front matter                                               |
| `kallnyckel` | ur front matter                                               |
| `kalla_url`  | ur front matter, som där (en lista för ett dokument i delar)  |
| `sha256`     | ur front matter, tomt när dokumentet inte gick att hämta      |
| `dokument`   | sökvägen under `data/`, som bär härkomsten (ADR-0009)          |

Den första raden för en källnyckel är när poolen först såg dokumentet, de
följande när det byttes ut eller, efter ett försök som inte gick att
hämta, när det gick. Samma `sha256` på två rader är en ny adress med
samma innehåll, eller, med samma adress, ett dokument som tagits bort ur
poolen för hand för att hämtas igen
([ADR-0079](decisions/0079-en-sida-med-fler-an-en-halv-miljon-tecken-lases-inte.md)). Inget av det, eller dagar före och efter mötet, lagras.

## Datamodell

```text
Kommun ── Organ (KF, KS, nämnd, utskott)    giltighetsperiod, föregångare
            └── Sammanträde (datum, löpnummer om flera samma dag)
                  └── Dokument (kallelse | handlingar | protokoll | bilaga)
                        │   namn, källnyckel, ärenden (diarienummer)
                        └── Version (sha256, hämtad, källa)
```

- Organ är data, inte kod: de byter namn och slås ihop.
- **Identitet** ([ADR-0003](decisions/0003-dokumentets-identitet-och-datamodell.md)).
  Ett dokument identifieras av sin plats i modellen – organ, datum,
  löpnummer, typ och namn – och känns igen på adapterns källnyckel
  (Sitevisions nod-id, Episervers adress, filens sökväg på Meetings Plus)
  när adressen eller filnamnet ändras. En ny sha256 är en ny version och skriver över filen;
  git-historiken är versionshistoriken.
- Platsen bestäms första gången källnyckeln hittas och följer sedan
  källnyckeln. `<lopnr>` används när två sammanträden hålls samma dag.
  `<namn>` används alltid för bilagor, handlingar uppdelade per ärende och
  filer från projektsidorna (ADR-0068), och annars bara när platsen redan
  är upptagen. Reglerna står i ADR-0003.
- `<namn>` bildas ur källans rubrik eller filnamn: små bokstäver, å och ä
  blir `a`, ö blir `o`, andra diakritiska tecken tas bort, allt som inte är
  bokstav eller siffra blir bindestreck, flera bindestreck i rad blir ett,
  och bindestreck först och sist tas bort. Namnet kortas till högst 80
  tecken, vid sista bindestrecket om det finns ett. Blir namnet tomt, eller
  ger två rubriker samma namn, får dokumentet ett löpnummer som namn: `2`,
  `3`, …; en kandidat med ett namn från adaptern (ADR-0068) får löpnumret
  efter namnet: `<namn>-2`.
- Ärendet är ett attribut, `arenden` i [front matter](#front-matter).
  Diariet är en källa till mötesdokument, inte till egna dokument.

## Katalogstruktur

```text
src/kommunhandlingar/
  konfiguration.py kommunfilen läses och kontrolleras, också som kommando (K110)
  organ.py         organen i kommunfilen och deras kontroller
  schema.py        kontrollerna av fält och värden i kommunfilen
  fel.py           konfigurationsfel och "ingen kandidat"
  monster.py       mönstren: typ och datum ur en text, och mönstrens grupper
  kandidat.py      kandidaten, upptäcktens fynd (kandidater, avvisade och
                   noteringar), ordningen (K13, K16) och listan: sökväg, skriv, läs
  adaptrar/        en modul per publiceringsplattform (sitevision, ciceron, …)
                   eller arkiv (wayback);
                   gemensamt.py sidans länkar och kontrollen av tabellen
                   organ → sida, som fler plattformar använder,
                   wayback.py Internet Archive: frågorna, valet av bästa
                   kopia, kopians adress och kontrollen av kapade kopior,
                   sitevision_html.py läser mötessidan och ger källnyckeln,
                   sitevision.py tolkar den,
                   sitevision_arkiv.py läser sidorna och filerna ur arkivet,
                   sitevision_projekt.py listan med projekt och projektsidorna,
                   meetingsplus_html.py läser Meetings Plus sidor,
                   meetingsplus.py tolkar dem,
                   kallor.py registret och gränssnittet som upptäckten
                   når varje källa genom (K88)
  upptack.py       steg 1: hämtar källsidorna och skriver kandidatlistan
  arkivupptackt.py steg 1 för arkivet, inom tidsbudgeten (K16)
  hamtning/        artig HTTP-klient: robots.txt, intervall och nya försök
                   klient.py håller intervallet, robots.txt och försöken,
                   svar.py läser svaret och översätter fel till nytt försök
                   eller Hamtfel, hamtare.py det anroparna behöver
                   (Lasare för sidor, Hamtare för filer), robots.py
                   tolkar robots.txt, installningar.py läser hamtning.toml
  hamta.py         steg 2: tar kandidatlistan in i poolen, ett dokument i taget
  provning.py      steg 2:s körning över kandidaterna tills tiden går ut
  versionslogg.py  versionsloggen: nya och ändrade dokument efter steg 2 (K53)
  behandla.py      steg 2 för en kandidat: hoppa över, hämta eller konvertera
  utfall.py        vad steg 2 gjorde med en kandidat: text och om det loggas,
                   och körningens räkning av utfallen
  placering.py     var kandidaten hamnar: egen plats, en rivals eller en ny
  poolskrivning.py stegets typer (Steg2, Dokument), dokumentets fält och
                   skrivningen till poolen
  original.py      originalet hämtas, ett dokument i delar slås ihop (ADR-0049)
  pool.py          poolens dokument i ordning; front matter uppslagen på källnyckel
                   och sökväg. Bara här gås poolens `.md` igenom
  plats.py         sökvägen och namnet för ett nytt dokument (ADR-0003)
  skrivning.py     `.md` och tabellkatalog, tabellerna först och `.md` sist
  sidmarkor.py     sidmarkören `<!-- sida N -->`: skrivs, läses och delar texten
  frontmatter.py   front matter läses, skrivs och ändras; bara här delas texten
                   och tolkas `null` och året
  paragrafer.py    ett protokoll delat per paragraf (K48), med paragrafinnehall.py
                   och diarienummer.py
  arenden.py       `arenden` ur paragraferna, och kommandot som fyller poolen
  tidsbudget.py    budgetens hårda gräns, som inte avbryter en skrivning,
                   och dokumentets egen gräns (ADR-0075)
  datakontroll*.py datakontrollerna av allt under data/ (K11)
  kommando.py      läser `<data>` åt kommandona som tar en enda katalog, eller
                   stoppar med användningstexten
  tolkning.py      arbetslistan och renderingen av figurerna (K15)
  textning.py      inspelningarnas textning som Markdown (K124); läser
                   inspelningsfilen med webbplats/inspelningar.py
  vtt.py           repliker ur en textning i WebVTT (K124)
  konvertering/    pdf → md: sidans väg, text, tabeller och kvalitet
  facit/           konverteringen mätt mot facit för ett urval (K20)
  webbplats/       startsidan, statussidorna, organens och dokumentens sidor,
                   kalendern, målen, lokalbehoven, initiativärendena,
                   handlingsplanerna, redovisningarna, detaljplanerna med
                   sina projekt, granskningarna, investeringarna,
                   remisserna, överenskommelserna och avvikelserna, och
                   indexet, paragraferna och llms.txt (steg 3)
kommuner/<kommun>.toml
kalender/<kommun>.csv  sammanträdena i kalendern, skrivna för hand (K22)
inspelningar/<kommun>.csv  inspelade sammanträden, skrivna för hand (K123)
textningar/<kommun>/<organ>/<år>/<datum>.md  en inspelnings textning, skriven av kommandot (K124)
versioner/<kommun>.csv varje ny version från en levande källa, skriven av steg 2 (K53)
hamtningslage/<kommun>.json hittade och hämtade dokument, skriven av steg 2 (K125)
mal/<kommun>.csv       nämndernas mål och direktiv, skrivna för hand (K26)
uppfoljningar/<kommun>.csv  nämndernas uppföljningar av målen i protokollen (K28)
lokalbehov/<kommun>.csv  nämndernas lokalbehov steg för steg, skrivna för hand (K36)
lokalbudget/<kommun>.csv  budgeten för nya lokaler per planår, skriven för hand (K117)
initiativ/<kommun>.csv   nämndernas initiativärenden steg för steg, skrivna för hand (K37)
handlingsplaner/<kommun>.csv  nämndernas handlingsplaner steg för steg, skrivna för hand (K38)
redovisningar/<kommun>.csv  nämndernas redovisningar steg för steg, skrivna för hand (K42)
detaljplaner/<kommun>.csv  detaljplanerna steg för steg, skrivna för hand (K44)
projekt/<kommun>.csv     detaljplanernas projekt på kommunens webbplats, skrivna för hand (K46)
granskningar/<kommun>.csv  revisionens granskningar steg för steg, skrivna för hand (K43)
investeringar/<kommun>.csv  lokaler och investeringar steg för steg, skrivna för hand (K59)
remisser/<kommun>.csv  remisser och yttranden steg för steg, skrivna för hand (K59)
overenskommelser/<kommun>.csv  överenskommelser och vårdval steg för steg, skrivna för hand (K59)
interpellationer/<kommun>.csv  fullmäktiges interpellationer steg för steg, skrivna för hand (K119)
hamtning.toml
data/<kommun>/<organ>/<år>/<datum>[-<lopnr>]/<typ>[-<namn>].md
data/<kommun>/<organ>/<år>/<datum>[-<lopnr>]/<typ>[-<namn>].tabeller/<sida>[-<sista sida>]-<nr>.csv
data/<kommun>/<organ>/<år>/<datum>[-<lopnr>]/<typ>[-<namn>].tabeller/<sida>-<nr>.tolkad.csv
scripts/          verktyg för utvecklingen, t.ex. storlekskontrollen
tests/fixtures/
tests/fixtures/facit/<dokument>/  utdrag.pdf, facit.toml och en CSV per tabell
tests/fixtures/facit/matt.csv     måtten per version av poolen
```

## Kommunkonfigurationen

Hur och varför står i
[ADR-0008](decisions/0008-kommunkonfigurationen-i-toml.md). En kommun är en
fil, `kommuner/<kommun>.toml`, och filnamnet är `kommun` i front matter.
Filen läses med `tomllib`. Ordningen på `[[organ]]` är den ordning
organen hämtas i (K13). Exemplet är påhittat:

```toml
namn = "Exempelby kommun"

[[organ]]
id = "bun"
namn = ["Barn- och ungdomsnämnden", "Förskole- och skolnämnden"]
fran = 2019-01-01
# foregangare = ["…"]       # id för organ i samma fil

[[kalla]]
adapter = "…"
# … adapterns egna fält, till exempel startadresser (Sitevision nedan)

[[kalla.monster]]
typ = "protokoll"
regex = '^Protokoll för (?P<organ>.+?)\s+(?P<ar>\d{4})-(?P<manad>\d{2})-(?P<dag>\d{2})'
```

| Fält                   | Betyder                                                      |
| ---------------------- | ------------------------------------------------------------ |
| `namn`                 | Kommunens namn.                                              |
| `omkonvertera`         | `true`: dokument som en senare version av poolen kan ändra konverteras om ([Inkrementell körning](#inkrementell-körning)). Utelämnas annars. |
| `organ.id`             | Organets katalog i `data/` och `organ` i front matter.       |
| `organ.namn`           | Alla namn källorna använt för organet, minst ett.            |
| `organ.fran`, `till`   | Giltighetsperioden, som datum. Ett utelämnat värde är öppet åt det hållet. |
| `organ.foregangare`    | Id för organ som gick upp i det här (datamodellen). Varje id finns i filen. |
| `organ.hor_till`       | Id för organet det här är utskott till, så att de får samma färgton i [kalendern](#kalendern) och utskottet står under organet på kommunens sida. Utelämnas annars. |
| `sidor_med_text`       | Typerna vars dokument visar texten på sin sida på [webbplatsen](#webbplatsen), som `["kallelse", "protokoll"]`. Övriga dokuments sidor visar härkomsten och länkar till `.md` i repot. Utelämnas när alla ska visa texten. |
| `grupper`              | Rubrikerna som delar in kommunens sida ([Webbplatsen](#webbplatsen)), i sin ordning. Utelämnas när sidan inte ska delas in. |
| `organ.grupp`          | Gruppen ur `grupper` som organet står i. Krävs med grupper för varje organ utan `hor_till`, och utelämnas för utskott. |
| `sammantradessidor`    | Första året sammanträdena får en sida punkt för punkt ([Sammanträdets sida](#sammanträdets-sida)), för alla organ. Utelämnas när alla år ska ha den. |
| `gruppmote`            | Partiernas gruppmöten i [kalendern](#kalendern): `fore` (organets id), `veckodag` (`måndag` … `söndag`) och `tid` (texten som visas). Utelämnas när kommunen inte har några. |
| `kalla.adapter`        | Adaptern som läser källan.                                   |
| `kalla.monster`        | Hur adaptern översätter en rubrik, ett filnamn eller en sökväg till organ, datum och typ. |
| `kalla.manader`        | Månadernas namn i källan, januari först. Utelämnas när källan skriver månaden med siffror. |
| `monster.regex`        | Ett reguljärt uttryck med de namngivna grupperna `organ`, `ar` (fyra siffror, eller två för 2000-talet), `manad` och `dag`, och `typ`, var och en när källan har den. |
| `monster.typ`          | Dokumenttypen, när uttrycket inte har gruppen `typ`.         |

- **Id** för kommun och organ är katalognamn: små bokstäver a–z, siffror
  och bindestreck.
- **Källorna står i prioritetsordning.** Varje adapter anger vilka fält
  den har utöver `adapter` och `monster`; de beskrivs under adaptern
  nedan. `adapter` är `sitevision`, `episerver` eller `meetingsplus`.
- **Datumet** byggs av grupperna `ar`, `manad` och `dag`, så att ordningen
  och skiljetecknen i källan står i mönstret och inte i koden. `manad` är
  siffror eller ett av namnen i `manader`, utan hänsyn till versaler.
- **Det ett mönster inte ger, ger adaptern ur källan.** Ett mönster har
  `ar`, `manad` och `dag` tillsammans eller inte alls, och gruppen `organ`
  bara när adaptern inte vet organet. Varifrån adaptern tar resten står
  under adaptern nedan.
- **Mönstren prövas i ordning** var som helst i texten, och det första
  som matchar gäller, också när det sedan inte ger någon kandidat.
- **Ett organnamn** jämförs med organens `namn` utan hänsyn till
  versaler och med flera blanksteg i rad som ett. Bara organ vars
  giltighetsperiod omfattar datumet räknas.
- **Ingen kandidat** blir det av en rubrik som inget mönster matchar, ett
  organnamn som inget organ har på datumet, ett datum som är ofullständigt,
  inte finns, inte har fyrsiffrigt år eller har ett okänt månadsnamn, och
  en typ som inte är `kallelse`, `handlingar`, `protokoll` eller `bilaga` (utan
  hänsyn till versaler). Var och en nämns i körningens sammanfattning.
- **Körningen stoppas innan något hämtas** när filen inte följer
  schemat: ett fält som varken schemat eller adaptern har, ett id som
  inte är ett katalognamn eller som två organ delar, ett organ utan
  namn, en föregångare som inte finns, ett mönster med en annan grupp än
  `organ`, `ar`, `manad`, `dag` och `typ`, med bara några av `ar`,
  `manad` och `dag` eller med en grupp adaptern inte tar, ett mönster med
  både eller ingen av gruppen och fältet `typ`, en månadslista som inte
  har tolv olika namn, ett värde av fel slag (text, lista, datum), och
  två organ med samma namn och överlappande giltighetsperiod.
- **Ett organ som byter namn** får ett namn till. Ett organ som ersätts av
  ett nytt blir ett nytt organ, med det gamla som föregångare; de kan ha
  samma namn om perioderna inte överlappar.

### Källorna

Hur och varför står i
[ADR-0109](decisions/0109-kallorna-bakom-ett-gransnitt.md), och beteendet
i K88. Varje `kalla` i kommunfilen blir en källa i `Kommun.kallor`, i
filens ordning, genom registret `ADAPTRAR` i `adaptrar/kallor.py`: adapterns
tolkning av posten och ett omslag med samma gränssnitt för alla
plattformar.

| Del                     | Vad den ger                                                  |
| ----------------------- | ------------------------------------------------------------ |
| `levande(hamta)`        | Källans levande fynd, med en hämtfunktion som sätter sidans adress på ett fel. |
| `arkivet(klient)`       | Arkivets fynd, med klienten ([Arkivet](#arkivet)).           |
| `bakat`                 | Om de levande kandidaterna står nyast först (Meetings Plus, ADR-0080). |
| `projektlistor()`       | Organ och adress till kommunens lista med projekt ([Projektsidorna](#projektsidorna)). |
| `organsida(organ)`      | Organets sida i källan, som luckorna länkar till, eller ingen. |

En ny plattform är adapterns moduler, ett omslag i `kallor.py` med de
fem delarna och en rad i `ADAPTRAR`. Det levande fyndet har inga
noteringar. En källa utan levande sidor (Episerver) eller utan arkiv
(Meetings Plus, och Sitevision utan `wayback`) ger ett tomt fynd. Steg 1 ordnar de
levande kandidaterna från källorna framåt i K13:s ordning först och
sedan de från källorna bakåt nyast först; arkivets ordnas alla nyast
först.

### Sitevision

Hur och varför står i
[ADR-0011](decisions/0011-sitevision-organ-fran-sidan-datum-och-rattelser.md).
Adaptern läser mötessidornas HTML, som den får som text. Varje möte är
en rubrik `<h3>` och varje år en `<h2>`, som i Kungsbackas mall. En
annan kommuns mall kan ha andra nivåer; då blir rubriknivån ett fält.
Mötets filer står antingen som länkar i filportleten
(`/download/18.<nod-id>/…`) eller som JSON i
`AppRegistry.registerInitialState`. Båda läses.

```toml
[[kalla]]
adapter = "sitevision"
wayback = ["bun"]
manader = ["januari", "februari", …, "december"]
rubrik = '^(?P<dag>\d{1,2}) (?P<manad>[a-zåäö]+) (?P<ar>\d{4})'

[kalla.sidor]
bun = "https://exempelby.se/…/barn-och-ungdomsnamndens-sammantraden"

[kalla.rattelser]
"sitevision:18.1a2b3c" = 2025-04-24   # belägg: kallelsens datum
```

| Fält              | Betyder                                                         |
| ----------------- | --------------------------------------------------------------- |
| `kalla.sidor`     | Organets id och adressen till dess mötessida. Organet är sidans. |
| `kalla.rubrik`    | Ett reguljärt uttryck med grupperna `ar`, `manad` och `dag`, som läser mötesrubriken. |
| `kalla.rattelser` | Källnyckel och det rätta datumet, för filer vars filnamn och rubrik anger olika datum. |
| `kalla.wayback`   | Organen vars mötessidor också läses ur Internet Archive ([Arkivet](#arkivet), [ADR-0027](decisions/0027-arkivet-slas-pa-per-organ.md)). Utelämnas annars. |

- **Källnyckeln** är `sitevision:` och nod-id:t. Adressen är länkens
  eller JSON-postens `uri` som sidan skriver den, gjord absolut; båda
  formerna kodar sökvägen på samma sätt. Filnamnet är adressens sista del,
  avkodad.
- **Mönstren** prövas mot filnamnet och har ingen grupp `organ`.
- **Datumet** är rättelsens, om filen har en. Annars filnamnets, om
  mönstret har ett, och rubrikens annars. Anger filnamnet och rubriken
  olika datum blir filen ingen kandidat (K2), utom i arkivets kopior när
  datumen är samma år och mer än en vecka isär: då gäller filnamnets
  (ADR-0062). Arkivets adapter sätter `arkiv` på källan för det. En rubrik som rubrikmönstret
  inte läser ("17 och 18 augusti 2026") ger inget datum, och filnamnets
  gäller ensamt. En rubrik som mönstret läser men vars datum inte finns
  eller vars månad är okänd ger ingen kandidat, som ett filnamn gör (K2).
- **En fil som står under flera möten** blir en kandidat: det första
  stället i sidans ordning som ger en kandidat gäller.

### Projektsidorna

Hur och varför står i
[ADR-0068](decisions/0068-projektsidornas-filer-blir-handlingar-under-ett-eget-organ.md),
och beteendet i K45. En kommuns lista med aktuella projekt, där varje
projekt har en egen Sitevision-sida med filer, läses av Sitevision-källan
när den har fältet `projekt`.

```toml
[kalla.projekt]
bun-projekt = "https://exempelby.se/…/aktuella-projekt"
```

| Fält             | Betyder                                                        |
| ---------------- | -------------------------------------------------------------- |
| `kalla.projekt`  | Organets id och adressen till listan med projekt. Utelämnas annars. |

- **Listan** och varje bläddringssida hämtas. En
  bläddringssida är en länk till listans adress med en enda parameter
  vars värde är ett tal från 2 (`?page12_…=2`); sida 1 är listan själv,
  och filtren, med fler parametrar, följs inte.
- **Ett projekt** är en länk på listan till en sida en nivå under listans
  adress, utan frågesträng, i listans ordning. En länk på en projektsida
  till en sida en nivå under den är också ett projekt, direkt efter
  projektsidan; sidor längre ner följs inte.
- **Ett fel stoppar aldrig upptäckten.** En lista eller projektsida som
  inte går att hämta eller läsa ger inga kandidater och står i
  sammanfattningen med adressen och orsaken; upptäckten fortsätter, och
  mötena hämtas.
- **Filerna** läses som på mötessidorna, i båda formerna. Varje fil blir
  en kandidat av typen `handlingar` under organet. Datumet är dagen,
  i svensk tid, i tidsstämpeln i filens adress; namnet är projektsidans
  sista del och filnamnet utan ändelse, bildat som andra namn
  ([Datamodell](#datamodell)). Kandidaten har namnet i fältet `namn`.
- **En fil som står på flera projektsidor** blir en kandidat från den
  första, och projektsidan går före sidorna under den; en fil som också
  står på en mötessida blir mötessidans.

### Episerver

Hur och varför står i
[ADR-0039](decisions/0039-episerver-ur-arkivet-med-mappar-och-monster.md),
och beteendet i K23. Episerver-generationerna finns bara i Internet
Archive, så adaptern läses bara i [arkivets](#arkivet) upptäckt. Den har
ingen mötessida; organ, typ och år står i sökvägen.

```toml
[[kalla]]
adapter = "episerver"
manader = ["jan", "feb", …, "dec"]
datum = ['(?P<ar>\d{4})-(?P<manad>\d{2})-(?P<dag>\d{2})', …]

[kalla.mappar]
bun = ["exempelby.se/globalassets/moten/barn-och-ungdom/"]

[[kalla.typer]]
typ = "protokoll"
regex = '(?i)^protokoll/'

[kalla.rattelser]
"episerver:exempelby.se/globalassets/…/1.pdf" = 2018-12-03   # belägg: kallelsen
```

| Fält              | Betyder                                                         |
| ----------------- | --------------------------------------------------------------- |
| `kalla.mappar`    | Organets id och dess mappar: adressprefix utan protokoll, som slutar på `/`. Ett organ utan mappar läses inte. |
| `kalla.typer`     | Mönster med `regex` och `typ`, utan grupper. Det första som matchar sökvägen under mappen ger typen. |
| `kalla.datum`     | Reguljära uttryck med grupperna `ar`, `manad` och `dag`. Det första som matchar sökvägen under mappen ger datumet. |
| `kalla.rattelser` | Källnyckel och datum, för filer vars datum mönstren inte läser rätt. |

- **Texten mönstren prövas mot** är sökvägen under mappen, avkodad:
  `Protokoll/2013/GV protokoll 20 nov.pdf`. Mappens år står alltså i
  texten, så att ett filnamn utan år kan få det därifrån.
- **Ett tvåsiffrigt år** är 2000-talets. `manad` är siffror eller ett av
  namnen i `manader`; ett mönster kan ta de tre första bokstäverna, så
  att `nov`, `november` och felstavningen `septemberi` läses.
- **Källnyckeln** är `episerver:` och adressen utan protokoll, `www` och
  port, med sökvägen avkodad och kodad igen med `%XX` för allt utom
  bokstäverna A–Z och a–z, siffror, `-._~` och `/`. Samma fil under
  flera adresser får samma nyckel, och nyckeln innehåller aldrig ett
  kommatecken följt av blanksteg.
- **Ingen kandidat** blir det av en fil som inget typ- eller datummönster
  matchar, eller vars datum inte finns, utan rättelse. Den nämns i
  sammanfattningen.
- **Ett möte i flera filer**
  ([ADR-0049](decisions/0049-ett-motes-filer-slas-ihop-till-ett-dokument.md)).
  Ett organs filer i samma mapp med samma datum och typ, till exempel
  handlingarna en fil per ärende, blir en kandidat. Filer i två mappar
  under samma organ slås inte ihop. Kandidatens `delar` är filernas
  adresser i sökvägarnas ordning, där en följd av siffror jämförs som ett
  tal (`del 2` före `del 10`), och ett blanksteg i en adress skrivs
  `%20`. Källnyckeln är mappens, mötets och typens:
  `episerver:<mapp><datum>/<typ>`. Kandidatens `url`, `kalla` och
  `filnamn` är den första delens. I steg 2 hämtas delarna en i taget och
  slås ihop till en PDF i den ordningen, som konverteras som ett
  dokument. En kapad del, eller en del som inte går att hämta, gör hela
  dokumentet `ej-hamtad`. En del som inte går att öppna gör det `ej-konverterad`
  med orsaken i `fel` (`krypterad` eller `trasig-pdf`).

### Meetings Plus

Hur och varför står i
[ADR-0080](decisions/0080-meetings-plus-las-motessidorna-nyast-forst.md),
och beteendet i K57. Formpipe Meetings Plus publika webb har en sida per
organ som listar alla dess möten, och en sida per möte med dess filer.
Adaptern läser organets sida och sedan varje mötes sida, som text.

```toml
[[kalla]]
adapter = "meetingsplus"
samlingsmoten = ["https://exempelby.se/committees/fullmaktige/mote-2014-01-01"]

[[kalla.monster]]
typ = "protokoll"
regex = '(?P<ar>\d{4})-(?P<manad>\d{2})-(?P<dag>\d{2})'

[kalla.sidor]
kf = "https://exempelby.se/committees/fullmaktige"
```

| Fält                  | Betyder                                                      |
| --------------------- | ------------------------------------------------------------ |
| `kalla.sidor`         | Organets id och adressen till organets sida. Organet är sidans. |
| `kalla.samlingsmoten` | Mötessidor som rymmer flera sammanträdens filer, oftast ett helt års protokoll. Varje adress ligger direkt under en organsida, en i källan eller en annan bredvid dem, och har ett datum i sista delen; ett avslutande `/` tas bort. Utelämnas annars. |
| `kalla.monster`       | Hur ett samlingsmötes filnamn ger typ och datum. Utelämnas utan samlingsmöten. |

- **Mötena** är länkarna på organets sida vars adress ligger direkt under
  en organsida, organets egen eller en annan bredvid den, och vars sista
  del har ett datum `ÅÅÅÅ-MM-DD`, som `mote-2026-09-30` eller
  `mote-2023-01-20-12741`. Datumet är mötets. Mötet hör till organet vars
  sida länkar till det, utom när det ligger under ett annat organs sida i
  källan. Ett organ som bytt namn länkar så till sina möten under den
  andra adressen.
  Sidans övriga länkar, till exempel menyn, är inga möten.
- **En mötessida som inte går att hämta** nämns i sammanfattningen med
  filnamnet `mötessidan` och felets orsak, och organets alla kandidater
  med mötets datum tas bort ur listan till nästa körning. En organsida som
  inte går att hämta stoppar upptäckten, som en Sitevision-sida
  ([Kandidatlistan](#kandidatlistan)).
- **Filerna** är mötessidans länkar som öppnar en fil
  (`downloadMode=open`) under `…/agenda/<fil>` eller `…/protocol/<fil>`.
  Länken som laddar ner samma fil, och zip-paketen, läses inte. En fil
  under mötessidans egen adress är kallelsen (`agenda`) eller protokollet
  (`protocol`); en fil under en annan adress är en bilaga till en
  ärendepunkt. Protokollets bilagor är oftast kallelsens igen under en
  annan adress, och bara de vars filnamn inte står bland kallelsens
  bilagor tas med.
- **Filnamnet** är länktexten när den slutar på en filändelse, annars
  adressens sista del, avkodad. En fil vars filnamn inte slutar på `pdf`,
  eventuellt följt av `-` och ett löpnummer, blir ingen kandidat.
- **Typen och datumet** är avsnittets och mötets. I ett samlingsmöte
  prövas mönstren mot filnamnet i stället, och ett mönster som matchar
  utan att ge ett giltigt datum avvisar filen. En fil där som inget
  mönster matchar, eller vars mönster saknar datum, blir en `bilaga` med samlingsmötets datum och hindret
  `utan-datum`, som steg 2 registrerar som saknad utan att hämta den
  (K114, [ADR-0137](decisions/0137-odaterade-filer-i-samlingsmoten-registreras-som-saknade.md)).
- **Källnyckeln** är `meetingsplus:` och filens sökväg, utan värd och
  frågesträng. Kandidatens `url` är länkens adress, gjord absolut, och
  `kalla` mötessidan.
- **Ordningen** är det nyaste mötet först över alla organ, efter
  övriga levande källors kandidater ([Ordningen kandidaterna tas i](#ordningen-kandidaterna-tas-i)).

`docs/kallor/<kommun>.md` beskriver hur kommunen publicerar, vad som är
belagt och hur, vad som är att verifiera och kända luckor. Organ,
adresser och mönster står i kommunfilen; källbeskrivningen länkar dit i
stället för att upprepa dem. Exempeladresser som belägg får stå kvar.

## Hämtningen

Hur och varför står i
[ADR-0013](decisions/0013-artig-hamtning-och-kandidatlistan.md). Allt
som hämtas går genom HTTP-klienten i `hamtning/`, med bara
standardbiblioteket.

`hamtning.toml` i roten gäller alla kommuner:

| Fält         | Betyder                                                         |
| ------------ | --------------------------------------------------------------- |
| `user_agent` | User-Agent i varje anrop: vem vi är och hur vi nås.             |
| `intervall`  | Minsta antalet sekunder mellan anrop till samma värd, räknat från slutet av det förra. |

- **Bara https** hämtas, och en sida läses högst 50 MB och en fil högst
  1 GiB (K92, ADR-0115). En annan adress ger orsaken `inte-https` utan
  att något hämtas, och en läsning över taket avbryts med orsaken
  `for-stor`, utan nytt försök.
- **Intervallet** hålls för varje värd för sig, över alla kommuner i
  körningen; en ny kommun på en ny värd ändrar alltså inte filen.
- **`robots.txt`** läses en gång per värd och körning, när den gick att
  hämta, och tolkas enligt RFC 9309: gruppen för vår produkt (User-Agent
  fram till första `/` eller mellanslag) gäller, annars gruppen `*`; den längsta regel som träffar
  sökvägen med frågesträng avgör, och `Allow` vinner vid lika längd. `*`
  och `$` stöds, och reglerna procentkodas innan de jämförs. Svarar
  `robots.txt` 4xx, utom 429, gäller inga regler. Går den inte att hämta
  hämtas ingenting från värden, med orsaken `robots-` och felet, och
  nästa adress på värden prövar den igen (ADR-0061). En stängd adress ger
  orsaken `robots`.
- **Nya försök** görs vid 429, 5xx, tidsgräns (60 sekunder), när servern
  stänger anslutningen utan svar och när svaret bryts av: efter 5, 10 och
  20 sekunder, eller den tid `Retry-After` anger, högst 300 sekunder.
  Efter det fjärde försöket är orsaken `http-<kod>`, `tidsgrans`,
  `tomt-svar` eller `avbrutet-svar`.
- **Inget nytt försök** görs vid andra 4xx och vid omdirigeringar, som
  inte följs, så att målet aldrig hämtas utan att prövas mot `robots.txt`
  och intervallet (utom kakprovet nedan). Orsaken är `http-<kod>`. En server som inte går att nå
  ger `anslutning`, och en sida som inte går att avkoda `teckenkodning`.
  Undantaget är `robots.txt`, där en omdirigering och `anslutning` också
  försöks igen, eftersom de har visat sig gå över (ADR-0061).
- **Kakprovet**: en 307 tillbaka till samma adress som sätter en kaka
  följs en gång, direkt och med kakan, eftersom kakan bara gäller några
  sekunder. Adresserna jämförs efter procentavkodning. Så prövar ett
  bot-skydd om klienten tar emot kakor; vilka källor som gör det står i
  källbeskrivningen. Ett andra prov följs inte, och kakan sparas inte
  (K116, ADR-0139).

### Kandidatlistan

`python -m kommunhandlingar.upptack kommuner/<kommun>.toml <arbetskatalog>`
läser `hamtning.toml` i samma repo som kommunfilen och stoppas om
arbetskatalogen ligger i repot. Det hämtar varje källsida, kör adaptern och skriver
`<arbetskatalog>/<kommun>.kandidater.json`: en lista i ordningen från
K13, en post per kandidat med fälten `organ`, `datum` (`ÅÅÅÅ-MM-DD`),
`typ`, `url`, `kalla`, `kallnyckel`, `filnamn`, `delar`, `namn` (tomt
utom för projektsidornas filer) och `hinder` (tomt utom för ett
samlingsmötes filer utan datum, ADR-0137). Sammanfattningen
skrivs ut: antal kandidater per organ och varje fil som inte blev
kandidat, med orsak och källsida. En källsida som inte går att hämta
stoppar upptäckten innan listan skrivs, med kod 3, utom i arkivet
([Arkivet](#arkivet)). Nattkörningen hoppar då över kommunens levande
steg 2 och går vidare (ADR-0061); ett annat fel ger kod 1 och stoppar
körningen.

### Arkivet

Hur och varför står i
[ADR-0018](decisions/0018-wayback-sist-nyast-forst-och-bara-luckor.md),
[ADR-0027](decisions/0027-arkivet-slas-pa-per-organ.md) och
[ADR-0039](decisions/0039-episerver-ur-arkivet-med-mappar-och-monster.md),
och beteendet i K16 och K23.
`python -m kommunhandlingar.upptack kommuner/<kommun>.toml <arbetskatalog>
--arkiv --start <N>` skriver `<arbetskatalog>/<kommun>.arkiv.kandidater.json`
i samma form som kandidatlistan, för de organ som står i en
Sitevision-källas `wayback` och för mapparna i en Episerver-källa.
Är tidsbudgetens mjuka gräns räknat från `--start` passerad blir listan
tom, och arkivet frågas inte. Nås den hårda gränsen (`SIGALRM`) under
upptäckten avbryts den, och listan blir tom.

- **CDX-tjänsten** (`https://web.archive.org/cdx/search/cdx`) ger
  arkivets kopior med status 200: för varje mötessida (`text/html`) och,
  med `matchType=prefix`, alla filer under `<värd>/download/`
  (`application/pdf`). En kopia hämtas med
  `https://web.archive.org/web/<tidsstämpel>id_/<adress>`, som ger den
  som den sparades, med originalets länkar.
- **Mötessidorna.** Den sista ögonblicksbilden från varje år läses, den
  nyaste först, med Sitevision-adapterns regler. Den första ögonblicksbild
  som ger en kandidat för ett nod-id gäller. Kandidatens `kalla` är
  ögonblicksbildens adress.
- **Kopian.** För varje nod-id tas den största tidsstämpeln i Sitevisions
  adress, sedan den största kopian (`length`) och vid lika den äldsta.
  Har arkivet ingen kopia av en fil på sidan blir den ingen kandidat, med
  orsaken `ingen kopia i arkivet`. `kalla_url` blir kopians adress.
- **Noteringar.** En fråga som inte besvaras efter klientens nya försök,
  eller som ger något annat än JSON (arkivet svarar ibland med en
  HTML-sida, "Temporarily Offline"), och en mötessida som arkivet inte har
  någon kopia av eller en ögonblicksbild som inte går att läsa, hoppas
  över och står i sammanfattningen efter
  "Arkivet:". Utan fillistan blir det inga kandidater alls.
- **Episerver-mapparna.** CDX-tjänsten ger, med `matchType=prefix`, alla
  PDF:er under varje mapp, men också under syskonmappar vars namn börjar
  likadant (`Kommunstyrelsens arbetsutskott/` för `Kommunstyrelsen/`).
  Bara filer vars avkodade sökväg börjar med mappen läses. Varje fil får sin största kopia och vid lika
  den äldsta ([Episerver](#episerver)). Kandidatens `kalla` är mappen. En
  mapp som arkivet inte svarar för står i sammanfattningen.

`python -m kommunhandlingar.hamta … --arkiv` läser arkivets lista, och
steg 2 gör som för de levande källorna med två skillnader:

- **Bara luckor.** En kandidat vars källnyckel finns i poolen utan
  `ej-hamtad`, vars plats har ett dokument från en levande källa, eller
  vars plats har ett dokument ur arkivet (`kalla_url` på
  `https://web.archive.org/web/`) vars källnyckel inte finns i arkivets
  lista, hämtas inte ("finns redan; arkivet fyller bara
  luckor"). Ett `ej-hamtad` med samma källnyckel fylls; misslyckas också
  arkivets försök står den levande källans försök kvar orört.
- **Arkivets egna dokument konverteras om** som de levande källornas, när
  kommunfilen har `omkonvertera = true`: ett dokument med samma
  källnyckel och samma `kalla_url` som kandidaten, som en senare version
  av poolen kan ändra (K86), hämtas igen och konverteras om, sist i arkivets lista (K52,
  [ADR-0076](decisions/0076-arkivet-konverterar-om-sina-egna-dokument.md)).
- **Två plattformar** ([ADR-0039](decisions/0039-episerver-ur-arkivet-med-mappar-och-monster.md),
  [ADR-0048](decisions/0048-hogst-kvalitet-vinner-mellan-plattformarna.md)).
  Plattformen är källnyckelns första del, före `:`. En kandidat ur
  arkivet hämtas inte när sammanträdet (organ och datum) har ett
  fullständigt dokument av samma typ från en annan plattform, utom när det
  är sammanträdets enda dokument av typen, utan namn, ur arkivet, och
  ingen nyckel från kandidatens plattform står bland dess tidigare
  källnycklar, och kandidaten är sin plattforms enda kandidat av typen för
  sammanträdet i listan. Då hämtas och konverteras kandidaten. Har den
  högre `kvalitet` (ordningen står i
  [Konvertering och kvalitet](#konvertering-och-kvalitet)) skrivs den på
  dokumentets plats och den gamla nyckeln flyttas till
  `tidigare_kallnycklar`; annars står dokumentet kvar och kandidatens
  nyckel läggs i dess `tidigare_kallnycklar` ("lika eller lägre kvalitet;
  det befintliga behålls"). En plats vars dokument ur arkivet är `ej-hamtad` från en
  annan plattform tas av kandidaten: den hämtas dit, och den gamla
  nyckeln flyttas till `tidigare_kallnycklar`. Ett dokument från en
  levande källa prövas inte.
- **Kapade kopior.** En hämtad kopia utan `%%EOF` bland de sista 1 024
  byten blir `ej-hamtad` med `fel: kapad`.

## Front matter

```yaml
---
kommun: kungsbacka
organ: ga
datum: 2025-10-16
lopnr: null
typ: protokoll
namn: null
kallnyckel: sitevision:18.4ac81f8819a0f459fef1dd70
tidigare_kallnycklar: []
arenden: [GA-2024-00194]
kalla_url: https://…/Protokoll….pdf
sha256: 3f9a…
bytes: 812345
sidor: 14
hamtad: 2026-10-06T13:40:12+00:00
konverterad: 2026-10-06T13:40:31+00:00
pipeline: kommunhandlingar <version> / <verktyg> <version> …
kvalitet: ocr
fel: null
kvalitet_per_sida: [ok, ok, ocr, tabell-osaker, …]
tal_obekraftade: [3]
figurer: [5, 9]
tolkade: [5]
granskad: null
---
```

Det här avsnittet äger schemat; värdena står i varje dokuments front
matter. Varje fält finns alltid, och ett fält som inte har något värde är
`null`. Varje fält står på en egen rad, och en lista skrivs
inom hakparenteser på samma rad, som i exemplet.

| Fält                   | Betyder                                                      | `null` när |
| ---------------------- | ------------------------------------------------------------ | ---------- |
| `kommun`               | Kommunens id, kommunfilens namn utan `.toml`.                | aldrig |
| `organ`                | Organets id i kommunfilen.                                   | aldrig |
| `datum`                | Sammanträdets datum, `ÅÅÅÅ-MM-DD`; för `fel: utan-datum` samlingsmötets datum i källan, inte dokumentets (ADR-0137). | aldrig |
| `lopnr`                | Sammanträdets löpnummer samma dag (ADR-0003).                | sökvägen saknar löpnummer |
| `typ`                  | `kallelse`, `handlingar`, `protokoll` eller `bilaga`.        | aldrig |
| `namn`                 | `<namn>` i sökvägen (ADR-0003).                              | sökvägen saknar namn |
| `kallnyckel`           | Adapterns källnyckel (ADR-0003).                             | aldrig |
| `tidigare_kallnycklar` | Källnycklar dokumentet haft tidigare (K9); `[]` när inga.     | aldrig |
| `arenden`              | Ett protokolls diarienummer ur paragraferna ([Paragraferna och ärendena](#paragraferna-och-ärendena)); `[]` när paragraferna saknar diarienummer. | dokumentet inte är ett protokoll, eller inga paragrafer hittas |
| `kalla_url`            | Adressen originalet hämtades från, eller försöktes hämtas från; för ett dokument i delar en lista med delarnas adresser i ordning (ADR-0049). | aldrig |
| `sha256`               | Originalets sha256; för ett dokument i delar en lista, en per del. | `ej-hamtad` |
| `bytes`                | Originalets storlek i byte; för ett dokument i delar en lista, en per del. | `ej-hamtad` |
| `sidor`                | Originalets antal sidor.                                     | `ej-hamtad`, filen gick inte att öppna, eller `fel: tidsgrans` |
| `hamtad`               | Tiden för hämtningen; för `ej-hamtad` det första misslyckade försöket, och för `fel: utan-datum` när dokumentet först registrerades. | aldrig |
| `konverterad`          | Tiden för konverteringen.                                    | `ej-hamtad` |
| `pipeline`             | Poolens version och verktygen som läste dokumentet (nedan).  | aldrig |
| `kvalitet`             | Dokumentets kvalitet (nedan).                                | aldrig |
| `fel`                  | Kort orsakskod, till exempel `http-404`, `kapad` eller `krypterad`. | originalet hämtades, gick att öppna och blev konverterat inom tidsgränsen |
| `kvalitet_per_sida`    | Varje sidas kvalitet, i sidordning (nedan).                  | `ej-hamtad`, filen gick inte att öppna, eller `fel: tidsgrans` |
| `tal_obekraftade`      | Sidor vars tal inte är bekräftade (nedan); `[]` när alla är det. | `ej-hamtad`, filen gick inte att öppna, eller `fel: tidsgrans` |
| `figurer`              | Sidor som kan ha en figur ([Figurer](#figurer)); `[]` när inga. | `ej-hamtad`, filen gick inte att öppna, `fel: tidsgrans`, eller dokumentet konverterades före version 0.3.0 |
| `tolkade`              | Sidor som har tolkats ([Tolkade figurer](#tolkade-figurer)); `[]` när inga. | när `figurer` är `null` |
| `granskad`             | Dagen dokumentet granskades för hand, `ÅÅÅÅ-MM-DD` ([Granskade dokument](#granskade-dokument)). | dokumentet inte är granskat, och alltid för `ej-hamtad` |

`kvalitet` och `fel` är tillsammans dokumentets status (K6). När kvalitet
är `ej-hamtad` finns inget original, och härkomsten är källänken,
källnyckeln och försöket
([ADR-0004](decisions/0004-inkrementell-korning-poolen-ar-tillstandet.md)).

### Konvertering och kvalitet

Reglerna och trösklarna står här; varför de valdes, och mätningarna bakom
dem, står i [ADR-0005](decisions/0005-konvertering-verktyg-ocr-och-kvalitet.md),
för tabellerna i [ADR-0016](decisions/0016-tabeller-utan-lodrata-linjer.md),
[ADR-0024](decisions/0024-tabeller-over-flera-sidor-slas-ihop.md)
och [ADR-0028](decisions/0028-tabeller-med-linjer-delas-efter-linjer-och-textrader.md)
och för figurerna i [ADR-0017](decisions/0017-figurer-marks-och-tolkas-i-efterhand.md).
Text och tabeller läses med pdfplumber. OCR görs med Tesseract och svensk
modell på sidor renderade med pypdfium2.

Innan textlagret läses tas varje mellanslag bort som börjar inne i en
siffra på samma rad och till mer än hälften täcks av den
([ADR-0036](decisions/0036-mellanslag-inne-i-en-siffra-tas-bort.md)). Ett
kalkylark lägger sådana mellanslag som utfyllnad i cellerna, och de
delar annars talet: `4 76,7` i stället för `476,7`. Ett mellanslag som
börjar före siffran skiljer den från texten framför och står kvar.

Text och tal märks var för sig. `kvalitet` och `kvalitet_per_sida` säger
hur texten lästes; `tal_obekraftade` säger på vilka sidor talen inte är
bekräftade och därför inte ska användas som data. Värdena, och mängderna
av dem som koden använder, står som konstanter i `konvertering/kvalitet.py`.

Varje sida får en kvalitet:

| Sida             | Betyder                                                          |
| ---------------- | ---------------------------------------------------------------- |
| `ej-konverterad` | Sidan har fler än 500 000 tecken, är för stor att rendera (K92), eller Tesseract fallerade eller blev inte klar på fem minuter. Ingen text från sidan skrivs. |
| `bild`           | Sidan skulle läsas med OCR, nådde inte tröskeln, gav för få säkra rader och är till största delen ett foto, en karta eller en ritning (K72). Ingen text från sidan skrivs. |
| `ointressant`    | Sidan skulle läsas med OCR, nådde inte tröskeln och gav för få säkra rader, och är inte en bild eller tom: en ritning, en ljus karta, handskrift, ett omslag eller för liten text (K73). Granskaren kan också sätta den för hand. Ingen text från sidan skrivs. |
| `ocr`            | Sidan lästes med OCR. Den får inga CSV:er.                       |
| `tabell-osaker`  | Textlagret är läst, men sidan har en osäker tabell, siffror ur en tabell med linjer som inte gick att läsa säkert, text ur ett rutnät som inte gick ihop till en tabell, eller text som inte står rakt och ändrar tabellerna. |
| `ok`             | Textlagret är läst, och sidans tabeller är säkra.                |
| `tom`            | Sidan har inga tecken och är, renderad, nästan helt vit, eller skulle läsas med OCR, nådde inte tröskeln, nästan inget på den är mörkt och Tesseract hittade inga ord (K72). |

Först räknas sidans tecken med pypdfium2. Har textlagret fler än 500 000
tecken läses sidan inte: den blir `ej-konverterad` och står i `figurer`
(K55,
[ADR-0079](decisions/0079-en-sida-med-fler-an-en-halv-miljon-tecken-lases-inte.md)).
Detsamma gäller en sida som i 300 dpi skulle bli en större bild än
Pillows gräns för en dekompressionsbomb, `2 × MAX_IMAGE_PIXELS`, lite mer
än en A0 (K92,
[ADR-0115](decisions/0115-sakerhetsgranser-for-hamtning-och-nattkorning.md)).
Annars prövas
sidan i den här ordningen, och den första regeln som stämmer gäller:

1. **Tom:** inga tecken, och sidan renderad i 72 dpi har högst 0,5 %
   pixlar som inte är vita → `tom`. Det gäller också en tom inskannad
   baksida och en sida med bara en ram eller ett streck.
2. **Skanning:** den yta som bilderna tillsammans täcker är minst 90 % av
   sidan, och sidan har färre än 50 synliga tecken. Osynlig text
   (renderingsläge 3, som ett tidigare OCR-lager har) räknas inte, och en
   stämpel eller ett diarienummer i synlig text hindrar inte → OCR.
3. **Oläsligt textlager:** mer än 1 % av textlagrets tecken är oläsliga
   (`(cid:…)`, styrtecken, ersättningstecken) → OCR.
4. **Inga tecken:** sidan har bilder eller ritad grafik men inga tecken →
   OCR, så att text som gjorts om till kurvor inte försvinner tyst.
5. **Annars** läses textlagret, hur kort det än är, och sidan blir `ok`
   eller `tabell-osaker`.

Ett styrtecken (Unicode Cc) utom radbrytning, vagnretur och tabb, som finns kvar i
text eller celler från ett textlager med färre oläsliga tecken än
tröskeln, skrivs som `�`. Annars blir filen binär för git, och
nattkörningen checkar inte in något
([#257](https://github.com/moggleif/kommunhandlingar/issues/257)).

- **OCR:** sidan renderas med pypdfium2 i 300 dpi och gråskala, utan
  annan förberedelse, och läses av Tesseract med svensk modell (`swe`).
  Det läser den inskannade sidan i `tests/fixtures/pdf/` rätt; den är
  ren och rak, och upplösningen är ännu inte prövad mot riktiga
  skanningar. Säkerheten är medelvärdet av Tesseracts säkerhet för de
  ord den känt igen (poster med säkerhet −1 räknas inte). Är den minst 70
  blir sidan `ocr`. Annars, och när Tesseract inte känner igen några ord,
  blir den `ocr` med de säkra raderna, `bild`, `ointressant` eller `tom` efter reglerna i
  [Inskannade sidor som inte blir text](#inskannade-sidor-som-inte-blir-text):
  en bildyta maskas och en vriden sida vänds innan sidan ger upp. Fallerar Tesseract på en sida, eller blir den inte
  klar på fem minuter, blir sidan `ej-konverterad` och felet skrivs ut;
  dokumentets övriga sidor behålls. Ord på högkant målas vita och sidan
  läses om ([Text på högkant](#text-på-högkant)). Saknas Tesseract, `swe` eller `osd`,
  eller går RapidOCR:s modeller inte att hämta, stoppas
  steg 2 innan något dokument läses, så att ingen sida märks
  `ej-konverterad` för att miljön saknar något. På en OCR-sida letas
  inga tabeller;
  hela sidans text är OCR-text, och den läses för sammanhangets skull,
  inte som data. Talen i OCR-texten står omärkta i texten; att de inte är
  bekräftade syns bara i `tal_obekraftade`. Väg H kan bekräfta dem
  ([Väg H och kalibreringen](#väg-h-och-kalibreringen)).
  Två fel som Tesseract gör
  i protokollen rättas i OCR-texten
  ([ADR-0055](decisions/0055-granskade-dokument-konverteras-inte-om.md)):
  ett eller flera `$` som står intill en siffra, med högst ett mellanslag
  emellan, blir lika många `§` (`$ 159` blir `§ 159`, `1-2 $$` blir
  `1-2 §§`), och på en rad som slutar med ett sidnummer blir
  punktutfyllnaden fyra punkter före numret
  (`dagordning..........sssssorss 3` blir `dagordning .... 3`).
  Utfyllnaden är minst fyra punkter i rad, med punkter och gemena
  bokstäver utan mellanslag framför när de börjar med två punkter
  (`..ssss.....`), följda av bara gemena bokstäver, mellanslag och `.,>-`
  fram till numret på samma rad. Tre punkter är en ellips och står kvar,
  också tidigare på en rad med utfyllnad.
- **`tal_obekraftade`** listar, med sidnummer från 1, varje sida vars tal
  inte är bekräftade: varje sida som är `ocr` och vars tal väg H inte
  bekräftat, varje sida som är
  `ej-konverterad`, eftersom talen på den inte är lästa, och varje sida
  med textlager där något tecken är oläsligt, eftersom tecknet kan ha
  varit en siffra. Det gäller också en sida med textlager där något
  tecken inne i en tabell står på högkant (inte `upright` i pdfplumber),
  eller där två tecken på samma rad täcker mer än halva det smalare av
  dem utan att stå intill varandra i textlagret, mellanslag oräknade, och
  utan att vara samma tecken, eftersom texten då inte går att läsa i
  ordning ([ADR-0038](decisions/0038-text-i-oordning-ger-obekraftade-tal.md)).
  Tecken på högkant utanför tabellerna räknas bara när något av dem är
  en siffra, eller när sidan läses annorlunda utan dem. En sida med text
  på högkant läses en gång till utan den texten, och allt utom texten på
  högkant ska bli likadant: sidans kvalitet, tabellerna cell för cell,
  figuren, raderna för tabeller över flera sidor, och texten fram till
  texten på högkant, där det som följer inte har några siffror
  ([Text på högkant](#text-på-högkant),
  [ADR-0103](decisions/0103-hogkant-utan-siffror-ger-bekraftade-tal.md)).
  Text som står snett eller upp och ned räknas som text på högkant
  ([ADR-0112](decisions/0112-snett-och-upp-och-ned-som-hogkant.md)).
  Övriga tal i ett läst textlager är bekräftade: de är de tal PDF:en
  innehåller. Det säger ingenting om vilken cell de hör
  till; det avgörs av reglerna för tabeller nedan. Talen på en sida som
  inte står i listan går att använda som data, och en tom lista betyder
  att det gäller varje tal i dokumentet.
- **En säker tabell** är avgränsad av ritade linjer: streck och fyllda
  rektanglar som är högst 2 punkter breda eller höga. Bredare fyllda ytor,
  som färgade rader och kolumner, är inga linjer. Men där två bredare
  fyllda ytor möts kant i kant, högst 1 punkt isär eller över
  varandra, och längs minst
  2 punkter, är den gemensamma kanten en linje, eftersom Word ritar varje
  cell som en egen ruta också där inget streck syns
  ([ADR-0087](decisions/0087-kanten-mellan-tva-cellrutor-ar-en-cellgrans.md)).
  Ytornas yttre kanter är fortfarande inga linjer. Tabellen har minst två
  rader och två kolumner och minst ett ord, varje ord inom dess yta har
  sin mittpunkt i en cell, och ingen cell rymmer mer än ett tal. Ett
  rutnät utan text, som stödlinjerna i ett diagram eller en tabell vars
  text är en bild, är ingen tabell
  ([ADR-0031](decisions/0031-ett-rutnat-utan-text-ar-ingen-tabell.md)).
  En tabell är avskuren, och fälls, när ett fält som är ett tal men inte
  ett årtal (1900–2099) står utanför den på samma höjd, med radens
  mittpunkt mellan tabellens över- och underkant, och inte i en annan
  tabell med linjer, också en som fällts
  ([ADR-0034](decisions/0034-en-avskuren-tabell-med-linjer-falls.md)).
  Orden utanför delas i fält som i
  [Tabeller utan lodräta linjer](#tabeller-utan-lodräta-linjer), så att
  ett tal i en mening inte räknas, med ett tvetydigt mellanrum räknat som
  en gräns. Så fälls en tabell vars linjer bara ramar in talen i några
  kolumner, medan etiketterna och den sista kolumnen står utanför. Står
  bara etiketterna utanför fälls den inte.
  En avskuren tabell delas inte, utan prövas som en tabell utan lodräta
  linjer, och dess siffror utanför de tabeller som lästs märker sidan
  `tabell-osaker`.
  En cell rymmer mer än ett tal när
  - två rader i den var för sig är ett tal (med eller utan förtecken,
    decimalpunkt, parentes eller någon av enheterna nedan), ett ensamt streck, eller
    en etikett på ett eller två ord utan siffror följd av ett tal, som
    `4 078⏎4 054`, `(2 100)⏎1 978`, `4 078⏎varav bidrag⏎4 054` eller
    `Utfall 2022⏎50,1`;
  - en rad bara består av tal och streck, med enheterna `%`, `kr`, `tkr`,
    `mkr`, `mnkr`, `mdkr` och `st`, oavsett skiftläge, borträknade,
    mellanslag, parenteser och snedstreck med mellanslag omkring som
    skiljetecken, och de tillsammans inte är ett tal (en decimalpunkt
    räknas som decimalkomma), som `65,0 70,0`, `1 234 (1 150)`,
    `74 984 kr 80%` eller `4 078 -`; eller
  - två fält på samma rad i cellen var för sig är ett tal eller ett
    streck, med fälten avgränsade som i tabellerna utan lodräta linjer
    och ett tvetydigt mellanrum räknat som en gräns, som `120   135`.

  En fotnotsstjärna direkt efter en siffra räknas bort, så att
  `4 078*⏎-2 001*` rymmer två tal, och likaså när tabellen delas.
  Stjärnan står kvar i cellen.

  Två rader eller kolumner som linjerna inte skiljer åt hamnar annars i
  samma cell. En sådan tabell delas när det går, enligt
  [Tabeller med linjer och flera tal i en cell](#tabeller-med-linjer-och-flera-tal-i-en-cell),
  och blir då en säker tabell. Annars blir den ingen CSV. Står en siffra ur den
  utanför de tabeller som lästs säkert, också när en del av den lästs
  som en tabell utan lodräta linjer, blir sidan `tabell-osaker`, och
  texten står kvar i sidans text.
- **Ett rutnät som inte går ihop** har minst två rader och två
  kolumner, men ett ord inom dess yta har mittpunkten utanför varje
  cell, som när en kolumn saknar högerkant under rubrikraden. Det blir
  ingen CSV, och texten blir löptext med kolumnerna ihopflätade på samma
  rad. Står ett tecken ur det, med eller utan siffror, utanför de
  tabeller som lästs, också de utan lodräta linjer, blir sidan
  `tabell-osaker` (K89,
  [ADR-0111](decisions/0111-rutnat-som-inte-gar-ihop-marker-sidan-osaker.md)).
- **Text som inte står rakt och ändrar tabellerna:** en cell läses som
  rak text, så text på högkant, snett eller upp och ned i den står i fel
  ordning: `73` upp och ned blir `37`, och en kolumnrubrik vriden moturs
  blir `ppoleB`. En sida med sådan text läses en gång till utan den
  ([Text på högkant](#text-på-högkant)). Står tabellerna inte likadant i
  de två läsningarna blir sidan `tabell-osaker`, och tabellerna skrivs som
  CSV ur den första läsningen, som förut (K113,
  [ADR-0136](decisions/0136-tecken-som-inte-star-rakt-i-en-tabell.md)).
- **En säker tabell utan lodräta linjer** läses ur de ord som står
  utanför tabellerna med linjer, enligt
  [Tabeller utan lodräta linjer](#tabeller-utan-lodräta-linjer).
- Båda sorterna skrivs som CSV enligt [Tabeller](#tabeller), numrerade
  tillsammans efter läget på sidan, och slås ihop med fortsättningen på
  nästa sida enligt [Tabeller över flera sidor](#tabeller-över-flera-sidor).
- **En osäker tabell** är minst tre talrader på sidan, var som helst
  utanför de säkra tabellerna. Raderna tas ur sidans text med bevarad
  uppställning, och fält skiljs åt av två eller fler mellanslag. En
  talrad har minst två fält som är tal. Ett tal är ett heltal, där
  tusentalen får skiljas med mellanslag eller hårt mellanslag, med
  eventuellt minustecken (`-`, `−` eller `–`), decimalkomma och
  procenttecken, med eller utan mellanslag före: `2027`, `-1 845`, `21,33`, `53%`,
  `53 %`, men inte `2026-08-11` eller `2023-00686`. En osäker tabell
  skrivs inte som CSV. Varje följd av talrader, där bara tomma rader får
  stå emellan, står i `.md` som ett eget kodblock märkt `osaker-tabell`,
  med uppställningen bevarad, och sidan blir `tabell-osaker`.
- **Talrader i linje** som inte blev någon tabell märker också sidan
  `tabell-osaker`
  ([ADR-0033](decisions/0033-talrader-i-linje-marker-sidan-osaker.md)).
  Raderna tas ur sidans ord utanför de säkra tabellerna, som i
  [Tabeller utan lodräta linjer](#tabeller-utan-lodräta-linjer), med ett
  tvetydigt mellanrum räknat som en fältgräns. En rad räknas när minst
  två av dess fält är tal som inte är årtal (1900–2099). Två rader står i linje när minst två av den enas tal har
  högerkanten högst 2 punkter från ett tal i den andra. Står en rad i
  linje med minst två andra blir sidan `tabell-osaker`. Så märks en
  tabell i en spalt bredvid löptext, vars rader delar textrad med
  spalten bredvid och därför varken blir en tabell utan lodräta linjer
  eller en osäker tabell i texten. Raderna står kvar i sidans text.

Dokumentets kvalitet följer av sidorna, och den första regeln som stämmer
gäller. Den sämsta sidan avgör:

| Dokument             | När                                                          |
| -------------------- | ------------------------------------------------------------ |
| `ej-hamtad`          | Filen gick inte att hämta (ADR-0004).                        |
| `ej-konverterad`     | Filen gick inte att öppna, eller ingen sida är `ok`, `tabell-osaker`, `ocr`, `bild` eller `ointressant`. |
| `delvis`             | Någon sida är `ej-konverterad`.                              |
| `ocr`                | Någon sida är `ocr`.                                         |
| `text-utan-tabeller` | Någon sida är `tabell-osaker`.                               |
| `full`               | Alla sidor är `ok`, `tom`, `bild` eller `ointressant`.       |

När filen inte gick att öppna står orsaken i `fel`: `krypterad` (filen
kräver lösenord för att öppnas; ett lösenord som bara begränsar utskrift
eller ändring hindrar inte), `trasig-pdf` (också en fil utan sidor) eller
`inte-pdf`, och `tidsgrans` när konverteringen inte blev klar på 30
minuter (ADR-0075); vilka fält som då är `null` står i
[Front matter](#front-matter). Har filen sidor men ingen av dem gick att
läsa är `fel` `null`, och `sidor`, `kvalitet_per_sida` och
`tal_obekraftade` visar sidorna som de är.

`pipeline` är poolens version ur `pyproject.toml` följd av de verktyg som
läste dokumentet, med version: alltid pdfplumber och pdfminer.six, och
pypdfium2, Tesseract och språkmodellens version, RapidOCR och
onnxruntime när någon sida
är `ocr`, `bild`, `ointressant` eller `ej-konverterad`, också en sida som är för tung att läsa
(K55) och aldrig prövades med OCR, till exempel
`kommunhandlingar 0.3.0 / pdfplumber 0.11.10 / pdfminer.six 20260107 /
pypdfium2 5.14.0 / tesseract 5.3.4 swe 4.1.0 / rapidocr 3.10.0 /
onnxruntime 1.32.0`. Dokument från före 0.16.0 nämner inte RapidOCR. För `ej-hamtad` har inget
verktyg läst dokumentet, och `pipeline` är bara poolens version.
Språkmodellens version är paketet `tesseract-ocr-swe`:s version utan epok
och revision; går den inte att läsa ur paketsystemet står `okänd`. En fil
som inte gick att öppna har lästs av pdfplumber och pdfminer.six.
Versionen höjs när en ändring i konverteringen ändrar vad den skriver,
och bara då, och samma ändring lägger till versionens rad i
`src/kommunhandlingar/omkonvertering.toml` med det den kan ändra. Med
`omkonvertera = true` hämtas och konverteras de dokument om som raden
berör ([ADR-0107](decisions/0107-omkonvertering-efter-vad-versionen-kan-andra.md)).
Raden är en överskattning och gäller allt som ändrats i konverteringen
sedan förra versionen: går ändringen inte att avgränsa ur front matter
står `alla`.
Verktygens versioner i `pipeline` ger ingen omkonvertering.

### Inskannade sidor som inte blir text

Varför står i
[ADR-0099](decisions/0099-inskannade-bilder-markas-och-vridna-sidor-vands.md)
(K72) och
[ADR-0100](decisions/0100-sakra-rader-lases-och-resten-ar-ointressant.md)
(K73). En sida som ska läsas med OCR läses först som förut, och sidans
**bildyta** räknas. Når sidan inte tröskeln prövas stegen nedan i
ordning, och det första som stämmer gäller.

**Bildytan.** Sidan renderas i 100 dpi i färg och delas i 48 × 48 rutor.
En ruta är bild när minst 30 % av den är mörk (gråvärde under 200) eller
minst 30 % färgad (största minus minsta färgkanal över 40, och inte
nästan vit), och högst 30 % av den täcks av ord som Tesseract läst med
säkerhet minst 50 och minst två tecken. Bildytan är den största ytan av
rutor som hänger ihop sida vid sida, räknad som den rektangel som
omsluter den, i andel av sidan. Ytan är **jämn** när medelavvikelsen i
gråvärde mellan intilliggande rutor i den, delad med rutornas
standardavvikelse, är under 0,8: i ett foto eller en karta liknar
grannrutorna varandra, i brus gör de inte det.

1. **Bildytan maskas:** är bildytan jämn och minst 4 % av sidan målas den
   vit och sidan läses om.
2. **Sidan vänds:** Tesseracts orienteringsdetektering (`--psm 0`, modellen
   `osd`) säger hur sidan ska vridas; säger den 90, 180 eller 270 grader
   med en säkerhet på minst 2, vänds sidan och läses om.
3. **Säkra rader** (K73): sidan läses rad för rad. En rad behålls när
   den har ett ord med minst tre bokstäver och medelvärdet av Tesseracts
   säkerhet för dess ord är minst 80; ett ord ur en punktutfyllnad (tre
   punkter i rad, eller bara punkter, komman och `s`) räknas inte. Raderna
   är Tesseracts egna (block, stycke, rad) ur den första läsningen. Sidan
   läses också vriden 90° åt båda hållen, för text på högkant som
   bestämmelserna i en plankarta, och den läsning som ger flest ord i
   säkra rader gäller. Ger den minst 30 ord blir sidan `ocr` med de
   raderna, i läsningens ordning; det som inte lästes säkert skrivs inte.
   Fallerar Tesseract i en vriden läsning blir sidan `ej-konverterad`.
4. **Bild:** är bildytan minst 60 % av sidan och jämn blir sidan `bild`.
5. **Nästan tom:** är högst 0,5 % av sidan mörk och hittade Tesseract
   inte ett enda ord, blir sidan `tom`. En namnteckning eller en kort rad
   som inte gick att läsa ger ord och blir därför inte `tom`.
6. **Annars** blir sidan `ointressant`: den har ingen text som ska
   lagras. Det gäller en ljus karta eller ritning, handskrift, ett omslag,
   för liten text och en skanning som är för dålig för att läsas säkert.

En sida som får text i steg 1, 2 eller 3 blir `ocr`. En OCR-sida med en
jämn bildyta på minst 4 % står i `figurer`, och en `bild` står alltid där.
En `bild` får ingen text och står i `tal_obekraftade`, eftersom talen i en
karta eller ett diagram inte är lästa. En `ointressant` sida får ingen
text, står inte i `figurer` och inte i `tal_obekraftade`, eftersom den
inte har några tal som lagras. En sida blir `ej-konverterad` här bara
när Tesseract fallerar eller inte blir klar.

### Väg H och kalibreringen

Varför står i
[ADR-0105](decisions/0105-vag-h-kalibreras-mot-textlagersidor.md) (K84)
och [ADR-0106](decisions/0106-skannade-sidor-far-vag-hs-tal.md) (K85).

**Läsningen** (`konvertering/radlasning.py`). Sidan renderas i 300 dpi i
gråskala, som en OCR-sida. RapidOCR, med sina förvalda modeller ur
PP-OCRv6, hittar raderna och läser dem. Tesseract läser hela sidan, och
varje ord hör till de rader vars ruta har ordets mittpunkt. En rad där
någon av de två har ett tal, eller ett `o` som kan vara en nolla, avgörs
(`vag_h.py`). Talen är det som ser ut som tal
(`2023-00686`, `12,5%`, `11/8`), i ordning, efter att minustecken och
alla sorters streck blivit bindestreck och mellanslag kring ett
tankstreck eller kolon mellan två siffror tagits bort, eftersom båda
motorerna läser `09: 35` som `09:35`. Ett bindestreck med mellanslag på
båda sidor räknas som ett tankstreck. En rad där en siffra står direkt
intill en bokstav i någon av läsningarna bekräftas inte, eftersom båda
motorerna läser `Kl.` som `K1.`, och inte heller en rad där en siffra står
före ett snedstreck och en bokstav, eftersom båda läser `l/s` som `1/s`
([ADR-0138](decisions/0138-kalibreringen-mater-ett-fryst-urval.md)).
Inte heller en rad där `o` eller `O` står utan en bokstav intill i någon av läsningarna (`Årskurs o`, `o-5`),
eftersom en nolla i ett typsnitt med gemena siffror läses så; en sådan
rad räknas som en rad som kan ha tal, så att sidan inte blir bekräftad.
`t.o.m.` och en punktlistas `o` först på raden räknas inte
([ADR-0116](decisions/0116-vag-h-och-ett-o-som-kan-vara-en-nolla.md)).
Är de två eniga är raden bekräftad. Annars
läses raden, med 15 pixlar marginal, av den latinska modellen ur
PP-OCRv5 i RapidOCR, och raden är bekräftad när den har samma tal som en
av de två, och minst ett.

**Skyddet mot upphöjda tecken** (`upphojt.py` och `morka_delar.py`)
gäller före avgörandet. Radens utsnitt delas i sammanhängande mörka
delar, de som hör till raderna ovanför och nedanför och streck som en
understrykning räknas bort, och delarna slås ihop till tecken. Ett tecken
som är lägre än radens tecken och slutar en bit ovanför baslinjen är
upphöjt, och en rad som RapidOCR hittat är upphöjd när den står bredvid
en högre rad och slutar en bit ovanför dess underkant. En rad med ett
upphöjt tecken och en upphöjd rad bekräftas aldrig. Trösklarna står i
modulernas docstring, och bara där. Inte heller en rad vars ruta går in i
en annan ruta på samma rad bekräftas, eftersom RapidOCR då kan läsa en
bit av grannens tal som ett eget.

**Sidan** är bekräftad när varje rad som kan ha tal är det och inget tal i
Tesseracts ord står utanför raderna.

**Kalibreringen** (`kalibrering/`). `urval.py` väljer sidor med `ok`, utan
obekräftade tal och med minst 15 tal i poolens text, ur dokument som är
en enda PDF på högst 20 MB. Dokumenten blandas med fröet, högst tre sidor
tas ur varje och en PDF som flera dokument pekar på tas en gång.
Dokumenten mäts i tur och ordning tills det begärda antalet sidor är
mätt, så att en PDF som inte går att hämta ersätts av nästa. Kommandot
skriver dokumenten som gav mätta sidor, och en reserv av dem som står
närmast i tur, i `urval.csv`, och med `--urval` mäts ett sådant urval i
stället för poolens. Det frysta urvalet i
`src/kommunhandlingar/kalibrering/urval.csv` är det som mäts i en PR, så
att bara en kodändring fäller kontrollen, medan ett nytt urval ur poolen
mäts en gång i månaden och för hand (K115, ADR-0138). PDF:en hämtas med
poolens hämtning (K10), och en PDF med annan sha256 än i
front matter mäts inte. `facit.py` och `matning.py` jämför varje rad med
talen i textlagrets tecken på raden (`facitsida.py`): tecken vars mitt i
sidled ligger i radens ruta och vars höjd till minst en tredjedel ligger
i den, eftersom en del typsnitt ritar tecknet ovanför den ruta pdfplumber
räknar fram. Hör ett tecken till flera rutor hör det till den vars mitt
är närmast i höjdled. Bara tecken som syns räknas: inte ett
tecken utanför sidan, som ett uppslags grannsida, och inte ett tecken
under en överstrykning eller en svart ruta, där minst hälften av
pixelraderna mitt i tecknet är enfärgat mörka. En rad med två tecken tryckta ovanpå varandra har
inget facit. En läsning utan tusentalens mellanslag (`1193` för
`1 193`) är rätt (ADR-0138). Mellan två
tecken räknas ett mellanslag när textlagret har ett eller när avståndet
syns, eftersom pdfplumbers ord ibland läser ihop det som står åtskilt.
Ett blanksteg som börjar inne i ett synligt tecken, som ett
kalkylarks utfyllnad ovanpå talet, är inget mellanrum (ADR-0116).
En rad med en vriden eller spegelvänd siffra i textlagret har inget
facit, eftersom tecknens ordning från vänster då inte är textens. Andra
vridna tecken hoppas över:

| Utfall       | Raden                                                          |
| ------------ | -------------------------------------------------------------- |
| `ratt`       | bekräftad, med textlagrets tal                                 |
| `fel`        | bekräftad, med andra tal                                       |
| `upphojt`    | bekräftad, men textlagret har ett upphöjt tecken på raden      |
| `utan-facit` | bekräftad, men rör en bild, har en vriden siffra eller text på text |
| `obekraftad` | inte bekräftad; orsaken står i `hur`                           |
| `missad`     | ingen läsning har ett tal, men textlagret har det              |
| `utanfor`    | textlagrets tal utanför alla rader och bilder, en rad per sida |

pdfplumber läser ihop en upphöjd siffra med ordet före (`118²` blir
`1182`), så facit kan inte avgöra om en sådan rad är rätt. Därför prövas
textlagrets tecken för sig, och en bekräftad rad med ett upphöjt tecken
i textlagret är alltid `upphojt`. En `fel`, `upphojt`, `missad` eller
`utanfor` på en bekräftad sida är en falsk bekräftelse. `rapport.md`
räknar utfallen och sidorna, också de bekräftade sidorna med rader utan
facit, och listar varje falsk bekräftelse. Kommandot avslutas med kod 1
när det finns en, eller när färre sidor än det begärda antalet gick att
mäta. `rader.csv` har varje rad med sina läsningar. Arbetsflödet
`kalibrering.yml` mäter det frysta urvalet i varje PR som ändrar regeln,
mätningen, OCR-läsningen, urvalet eller beroendena, och ett nytt urval ur
poolen den första i varje månad och för hand, och sparar filerna.

**I konverteringen** (`konvertering/bekraftade.py`). Väg H prövas på en
skannad sida vars första läsning med Tesseract når tröskeln utan att
sidan läses om: utan bildyta som maskas, utan vridning och utan ord på
högkant. Väg H får då Tesseracts TSV från samma läsning, så att orden
och rutorna hör till samma bild. Bekräftar väg H varje rad med tal, och
står inget tal i Tesseracts ord utanför raderna, får sidan Tesseracts
text med en ändring: på en rad som RapidOCR och den tredje läsningen
bekräftat (`tredje-och-rapid`) ersätts Tesseracts ord på raden med
RapidOCR:s text. Orden ska stå i följd på en av Tesseracts rader, och
Tesseracts text ska vara dess ord rad för rad. Sist ska talen i den
färdiga texten vara de bekräftade talen, lika många gånger vart och ett.
Går något av det inte ihop läses sidan som förut och står i
`tal_obekraftade`. En sida vars tal väg H bekräftat är `ocr` och står
inte i `tal_obekraftade`, och dokumentets `pipeline` nämner RapidOCR och
onnxruntime. Märkningen är per sida, men vilka sidor väg H bekräftat
skrivs inte för sig. Datakontrollen godtar därför varje `ocr`-sida
utanför `tal_obekraftade` i ett dokument vars `pipeline` nämner RapidOCR.
Den latinska modellen för den tredje läsningen följer inte med RapidOCR
utan hämtas första gången; steg 2 kontrollerar att båda motorerna går att
starta innan något dokument läses (`rapid.kontrollera`).

### Känd inläsning

Varför står i
[ADR-0100](decisions/0100-sakra-rader-lases-och-resten-ar-ointressant.md)
(K73). En sida har känd inläsning när den inte är `ej-konverterad`: den
är läst, tom, en bild eller märkt `ointressant`.
`python -m kommunhandlingar.kand_inlasning data` skriver för varje kommun
antalet sidor med känd inläsning av alla sidor, andelen i procent med två
decimaler, antalet sidor per sidkvalitet och antalet dokument utan sidor,
som inte gick att hämta eller öppna och därför inte räknas in. Samma
andel står på kommunens statussida (K14).

### Figurer

Varje sida som inte är `tom` prövas för figurer: diagram, kartor, scheman
och bilder. En sida som är för tung att läsa (K55) prövas inte, utan står
alltid i `figurer`. En sida som kan ha en figur står i `figurer`. Regeln får
hellre ta med en sida för mycket än missa en; den som tolkar sidan avgör
om det är en figur. Sidan står i `figurer` när något av det här gäller:

1. **En bild** täcker minst 2 % av sidan men mindre än 90 %. En mindre
   bild är oftast en logotyp, och en större är en skanning.
2. **Minst 8 ritade objekt** – kurvor, och rektanglar som är bredare
   och högre än 2 punkter, syns och inte har något tecken inom sig –
   ligger inom en rektangel som täcker minst 2 % av sidan. Ett vapen
   eller en ikon har många kurvor på en liten yta, och en tabell har
   linjer och rutor med text i.

Bilder och objekt med mittpunkten i en säker tabell räknas inte. Ett
rutnät utan text är ingen tabell, så det som står i det räknas. En
rektangel syns när den har en kantlinje eller en fyllning som inte är
vit. En stapel med talet inuti räknas inte, så ett diagram med talen i
staplarna kan missas. En sida som läses med OCR står i `figurer` när den
har en jämn bildyta på minst 4 % av sidan
([Inskannade sidor som inte blir text](#inskannade-sidor-som-inte-blir-text));
en tunn linjeritning i en skanning kan missas.

### Tabeller med linjer och flera tal i en cell

Varför står i
[ADR-0028](decisions/0028-tabeller-med-linjer-delas-efter-linjer-och-textrader.md).
En tabell med linjer där en cell rymmer mer än ett tal delas så här, och
blir en säker tabell bara när varje steg går ihop:

1. **Kolumnerna:** varje cells vänster- och högerkant i hela tabellen är
   en kolumngräns; kanter högst 2 punkter från varandra är en. Så delas
   en rad som saknar lodräta linjer, oftast rubrikraden, efter de linjer
   som finns i tabellens andra rader. Står två tal på samma textrad
   mellan två linjer, får den kolumnen gränser efter talen
   ([ADR-0029](decisions/0029-tal-i-linje-utan-lodrat-linje-blir-kolumner.md)):
   fälten med siffror grupperas så att fält som överlappar på bredden
   hamnar i samma grupp, från den första gruppen med ett tal. Varje
   grupp ska ha minst två tal, eller inget (en rubrik över en tom
   kolumn), och högst ett tal per textrad. Gränsen läggs mitt i
   mellanrummet mellan två grupper, och före den första gruppen när
   text står till vänster om den. Står gränserna i tabellens första
   kolumn ska text stå till vänster om talen. När tabellen är delad
   (steg 3 och 4) ska varje rad med siffror under den första ha en
   etikett i den delade tabellens första kolumn med text: en textrad
   utan siffror med ett ord på minst två bokstäver som inte är en
   enhet. Står text till vänster om tabellen i höjd med den, eller
   saknar en rad etikett, står etiketterna utanför tabellen, och den
   delas inte.
2. **Cellerna:** en cell som ligger inom en kolumn (med 2 punkters
   marginal) skrivs i den. En cell som går över flera kolumner delas
   rad för rad i fält, med fälten avgränsade som i tabellerna utan
   lodräta linjer och ett tvetydigt mellanrum räknat som en gräns. Varje
   fält ska ligga inom en kolumn. Ett fält utan siffror som går över en
   kolumngräns, som en etikett som är längre än sin kolumn eller en
   rubrik över två kolumner, skrivs i den första kolumn det täcker, men
   bara i tabellens första rad; ett fält med siffror som gör det gör att
   tabellen inte delas. En sådan cell delas bara när
   - den saknar tal, alltså siffror och streck som står för ett tal,
   - den går över hela tabellens bredd, eller
   - den får text i varje kolumn den täcker, och varje textrad i den,
     räknat över cellens kolumner, är bara tal (som `1,0 | 0,0`), bara
     text utan tal, eller text med siffror men utan fält som bara är ett
     tal (som rubriken `Bokslut 2025 | Budget 2026`). En cell med en
     sådan rubrikrad får bara stå i tabellens första rad.

   Ett ensamt tal, eller en textrad som blandar en etikett och ett tal,
   som `2026-27: 8 132`, i en cell som är sammanslagen över några
   kolumner gör att tabellen inte delas.
3. **Raderna:** en rad där en cell rymmer mer än ett tal delas nerifrån:
   den nedersta textraden i varje cell som inte är tom blir en egen
   rad, när de står på samma höjd (högst 3 punkter isär) och ingen av
   dem rymmer mer än ett tal. Det som står ovanför prövas på samma sätt.
   När inget i det rymmer mer än ett tal blir det en rad, om varje
   textrad med ett tal står på samma höjd och varje cell som inte är
   tom har en textrad på den höjden, eller en textrad ovanför och en
   under med höjden mitt emellan dem (högst 3 punkter och en sjättedel
   av avståndet ifrån), som en
   etikett som bryts runt sina tal; text utan tal kan stå på olika
   höjder. Ett tal är här en siffra, eller ett streck som står för ett
   tal. Så blir `4 078⏎4 054` två rader, och `Bokslut 2025⏎-1,3` med
   etiketten på värdets höjd en rubrikrad och en värderad.
4. **En rad utan flera tal i en cell** står som den är, med cellens
   textrader åtskilda av radbrytningar. Har den en cell som delats i
   steg 2 ska den uppfylla samma krav på höjd som ovan. Undantaget är
   tabellens första rad när dess första kolumn med text har högst en
   textrad: den antas vara en rubrik, vars rader kan stå på olika
   höjder, som `Prognos⏎2024` bredvid `2023`.

En etikett som står på en annan höjd än sina tal, tal ur olika rader
som skulle hamna på samma rad, två tal på samma textrad i en kolumn,
ett ord vars tecken står i olika celler, som etiketterna i ett diagram
vars rutnät läses som en tabell, eller en etikett som fortsätter på
nästa rad (regel 8 i [Tabeller utan lodräta
linjer](#tabeller-utan-lodräta-linjer)) gör att tabellen inte delas.
Skyddet gäller bara tabeller som delas: ett diagram med högst ett tal
per ruta blir en säker tabell som förut. En tom rad står kvar som i en
tabell med linjer.

Den delade tabellens kolumngränser för
[Tabeller över flera sidor](#tabeller-över-flera-sidor) är kolumnernas
vänsterkanter och tabellens högerkant, som för en tabell med linjer.
En tabell som inte delas prövas som förut: det som går att läsa som en
tabell utan lodräta linjer blir det, och resten står i sidans text.

### Tabeller utan lodräta linjer

Hur och varför står i
[ADR-0016](decisions/0016-tabeller-utan-lodrata-linjer.md). Reglerna
gäller sidans ord utanför tabellerna med linjer, med koordinater i
punkter. Ett ord delas där teckenstorleken ändras, så att en upphöjd
fotnotssiffra inte blir en del av talet framför. En tabell som inte
uppfyller alla regler blir ingen CSV; dess talrader står kvar i texten
och blir en osäker tabell som förut.

1. **Rader:** orden grupperas efter överkanten, med 3 punkters tolerans
   som i pdfplumbers text med uppställning, och sorteras från vänster.
2. **Fält:** två ord i följd hör till samma fält när mellanrummet är
   högst en halv teckenhöjd (den högre av ordens höjd), och till olika
   fält när det är minst en teckenhöjd. Ett mellanrum däremellan är
   tvetydigt. Så skiljs tusentalsmellanrummet i `4 078` från mellanrummet
   mellan två kolumner.
3. **Tabellrad:** första fältet är en etikett med minst en bokstav, minst
   ett fält följer, och varje följande fält är ett tal (enligt
   definitionen ovan) eller ett ensamt streck (`-`, `−` eller `–`).
   Inne i en följd (steg 4) är också en etikettrad, en rad med bara en
   etikett, en tabellrad
   ([ADR-0035](decisions/0035-avsnittsrubriker-och-artal-i-tabeller-utan-linjer.md)).
   En etikett som börjar med liten bokstav fogas till etiketten ovanför
   med ett mellanslag när den ena av de två raderna är en etikettrad, som
   `Avskrivningar på⏎byggnader` eller `Antal⏎medarbetare per chef`, och
   raden får talen från den andra; en etikett som slutar med kolon, som
   `Varav:`, fogas inte. Etikettrader med liten bokstav direkt under den
   sista raden hör till följden och fogas likadant. En etikettrad som
   inte fogas blir en rad med tomma celler, en avsnittsrubrik som
   `Skulder`. En kort rad löptext mellan två tabeller med samma kolumner,
   som `Not 3`, går inte att skilja från en avsnittsrubrik och blir en
   sådan.
4. **Följd:** rader i följd som är tabellrader eller talrader, där en
   talrad har minst två fält som är tal, eller minst två ord som är tal
   när ett mellanrum är tvetydigt. Avståndet mellan två rader i följden
   är högst fyra teckenhöjder, och en tabellrad vars etikett börjar till
   höger om följdens vänstraste tal, som en sidfot med sidnummer,
   fortsätter den inte. En följd går över högst två etikettrader när
   raderna närmast ovanför och under dem är tabellrader. En rad med bara
   årtal (1900–2099) börjar ingen följd. En rad där varje tal är ett
   årtal, med eller utan etikett, hör inte till någon följd när raden
   direkt under den har tal som inte alla är årtal, står högst fyra
   teckenhöjder bort och närmare än raden ovanför: då är den nästa
   tabells rubrikrad
   ([ADR-0037](decisions/0037-rubrikrader-och-sidfot-i-tabeller-utan-linjer.md)).
   En tabell blir det bara om varje rad i följden är en tabellrad och
   minst tre av dem har två tal eller fler. Blir en följd över etikettrader ingen tabell,
   prövas delarna mellan etikettraderna var för sig.
5. **Kolumner:** talen grupperas efter sin högerkant; de som ligger högst
   2 punkter från gruppens första hör till samma kolumn. Varje kolumn har
   minst två tal, varje streck står med högerkanten i linje med en
   kolumn, och kolumnerna överlappar inte varandra eller etiketterna:
   varje kolumns vänstra kant ligger till höger om föregående kolumns
   högra kant, och den första till höger om den etikett som slutar
   längst till höger. Består den första kolumnen bara av fyrsiffriga
   heltal, år eller koder, är den en kolumn med etiketter, och det som
   står till vänster är något annat, till exempel text i en spalt
   bredvid; då blir det ingen tabell.
6. **Rubrikrader:** raderna närmast ovanför, högst fyra teckenhöjder
   ifrån raden under, tas med från tabellen och uppåt så länge raden inte
   har ett tal som inte är ett årtal, har minst ett fält i en kolumn, och
   varje fält utom ett första står i en kolumns fack, i ordning från
   vänster. Facket börjar till höger om föregående kolumns högra kant,
   eller om den etikett som slutar längst till höger för den första
   kolumnen, och slutar högst 2 punkter till höger om kolumnens egen högra
   kant, så att också en centrerad rubrik ryms. Ett fält som står över
   flera fack spänner över kolumnerna mellan de lodräta linjerna närmast
   på var sida om det bredvid raden, när det står mitt emellan dem (högst
   2 punkter från mitten) och varje linje står i ett mellanrum mellan
   kolumnerna: efter etiketterna eller en kolumns högra kant och före nästa
   kolumns tal, eller högst en teckenhöjd efter den sista kolumnen.
   Kanterna på rutor räknas också som linjer. Fältet står i den första av
   sina kolumner. Annars går det inte att avgöra, och raden är ingen
   rubrikrad
   ([ADR-0040](decisions/0040-rubriker-over-flera-kolumner-och-textrader.md)).
   Ett första fält som börjar till vänster om där den etiketten slutar,
   och slutar före den första kolumnen, är rubrikens etikett. En rad där
   varje tal är ett årtal räknas som rubrikrad, inte som talrad.
   Textrader som står tätare än en halv teckenhöjd, eller bredvid
   varandra, är samma rubrikrad: en
   cell fogas till cellen ovanför med ett mellanslag, som `Budget⏎2025`,
   eller utan avstavningsstrecket när den ovanför slutar med ett och
   cellen börjar med liten bokstav, som `Netto-⏎anslag`, utom när cellen
   börjar med `och`, `eller` eller `samt`, som `Kultur-⏎och fritid`. En
   cell som står över andra kolumner än cellen ovanför den gör rubriken
   oläslig.
   Står en eller två etikettrader till vänster om kolumnerna mellan
   rubriken och tabellen tas de med som avsnittsrubriker, men bara när
   rubriken ovanför dem tas med. Rubriken tas med bara om den översta
   rubrikraden har en rubrik över varje kolumn, och om raden ovanför den
   har ett tal som inte är ett årtal, som en tabell ovanför, är ett ensamt
   fält som slutar före kolumnerna eller börjar där etiketterna står, som
   en rad löptext, ligger längre bort, eller inte finns; annars tas ingen
   rubrikrad med, så att en rubrik aldrig blir halv.
7. **Ensam:** inget annat ord på sidan, inte heller i en tabell med
   linjer, får ha sin mittpunkt inom den rektangel som omsluter tabellens
   ord.
8. **Hela etiketter:** en etikett får inte fortsätta på nästa rad
   ([ADR-0030](decisions/0030-en-ombruten-etikett-gor-tabellen-osaker.md)).
   En etikett fortsätter när dess sista textrad slutar med ett ord som
   binder, som `för`, `av` eller `och`, med ett avstavningsstreck efter
   en bokstav eller med en parentes som inte stängts, och nästa rads
   etikett börjar med liten bokstav, som `Kostnader för⏎verksamheten`.
   Samma regel gäller en tabell med linjer som delats i rader (steg 3
   och 4 i [Tabeller med linjer och flera tal i en
   cell](#tabeller-med-linjer-och-flera-tal-i-en-cell)), prövad i den
   delade tabellens första kolumn med text.

Varje rad i CSV:n är etiketten följd av en cell per kolumn, tom där
raden saknar värde. En rubrikrad har sin etikett i första cellen.
Cellerna är fältens ord med ett mellanslag emellan, som de står i
textlagret; inget tal görs om.

### Tabeller över flera sidor

Varför står i
[ADR-0024](decisions/0024-tabeller-over-flera-sidor-slas-ihop.md). En
säker tabell, med eller utan lodräta linjer, som är den sista på en sida
fortsätter i den första säkra tabellen på nästa sida när allt detta
gäller:

1. **Textlagret:** båda sidorna är lästa ur textlagret, och båda står i
   `tal_obekraftade` eller ingen av dem.
2. **Sidslutet:** tabellen på den första sidan slutar i sidans nedersta
   fjärdedel. En tabell som slutar högre upp tog slut där.
3. **Kolumnerna:** båda har lika många kolumner, och varje kolumngräns
   skiljer sig högst 3 punkter. För en tabell med linjer är gränserna
   kolumnernas vänsterkanter och tabellens högerkant; för en tabell utan
   lodräta linjer etiketternas vänsterkant och kolumnernas högerkanter.
4. **Ingenting emellan:** varje textrad under tabellen på den första
   sidan och ovanför tabellen på den andra är sidhuvud eller sidfot. En
   sådan rad står i sidans översta eller nedersta tiondel och, med samma
   text när siffrorna inte räknas, på samma höjd (avrundad till hela
   punkter) på minst tre av dokumentets sidor: `Exempelby kommun 3(4)`,
   `Sida 4 av 7` och ett ensamt sidnummer. En rubrik, en fotnot, en
   summa eller ett datum i sidans text mellan tabellerna gör att de
   förblir två. Varje rad i marginalen som uppfyller villkoret räknas
   dock som sidhuvud eller sidfot, också en rubrik, en summa eller en
   fotnot som bara skiljer i sina siffror, och i ett dokument på två
   sidor känns inget sidhuvud igen. Text på högkant räknas inte till
   textraderna, eftersom den skrivs sist på sidan
   ([ADR-0103](decisions/0103-hogkant-utan-siffror-ger-bekraftade-tal.md)).

Tabellerna slås ihop sida för sida, så att en tabell kan gå över många
sidor. Fortsättningens första rad tas bort när den är exakt lika med
tabellens första rad, en upprepad rubrik. Inga celler slås ihop: en rad
som brutits vid sidslutet står kvar som två rader. Maskningen av
personuppgifter görs på varje sida innan tabellerna slås ihop, och
sammanslagningen ändrar ingen cell. Bara rubrikens första rad jämförs,
så när en rubrik i två rader upprepas tas den första raden bort och den
andra står kvar i fortsättningen. Numren på fortsättningens sida räknas
utan den, så att en tabell som hette `2-2.csv` heter `2-1.csv` efter
omkonverteringen.

### Spalter

Hur och varför står i
[ADR-0063](decisions/0063-spalter-lases-spalt-for-spalt.md). En sida ur
textlagret med löptext i spalter läses spalt för spalt
(`konvertering/spalter.py`), på texten utanför tabellerna:

1. **Radstycken.** Orden ordnas i rader. En rad bryts där luckan till
   nästa ord är minst en radhöjd, som mellan två spalter; mellanrummen
   mellan ord är mycket mindre.
2. **Snitt.** Radstyckena delas rekursivt (XY-snitt). Ett lodrätt snitt
   läggs där inget radstycke korsar, men bara när båda sidor är
   löptext: minst sex rader, en mediantext på minst 25 tecken och minst
   70 % bokstäver. Annars delas de vågrätt vid den största luckan, som
   under en rubrik över hela bredden. Spalterna läses från vänster,
   banden uppifrån.
3. **Text.** Ger snitten bara en ruta läses sidan som förut. Annars
   läses varje ruta med uppställningen kvar, och rutorna skiljs med en
   tom rad.

Ett brevhuvud i två fält, en ärendelista utan linjer och talrader är inte
löptext och delas därför inte. Två spalter vars stycken råkar sluta på
samma höjd kan delas vågrätt där, så att övre halvan av båda spalterna
kommer före den undre; varje del står ändå hel.

### Text på högkant

Hur och varför står i
[ADR-0064](decisions/0064-text-pa-hogkant-skrivs-sist.md). Text på
högkant utanför tabellerna, som en stämpel, ett diarienummer eller ett
sidhuvud i marginalen, tas ur sidans text och skrivs sist på sidan, en
rad på högkant per stycke (`konvertering/hogkant.py`).

- **Textlagret:** tecknen som inte står upprätt läses inte med resten av
  sidan. De delas i rader efter läget i sidled, och varje rad läses i sin
  riktning: uppåt när tecknen är vridna moturs, med raderna från vänster,
  nedåt när de är vridna medurs, med raderna från höger. Ett mellanrum
  längs raden, mellan två tecknens rutor, på mer än en femtedel av
  teckenstorleken blir ett mellanslag, och mer än två teckenstorlekar
  skiljer två stämplar åt.
  Tecken på högkant inne i en tabell står kvar i tabellen, sidans tal
  är då obekräftade (ADR-0038), och ändrar texten tabellerna är sidan
  `tabell-osaker` (ADR-0136). Text på högkant bara utanför tabellerna
  gör inte talen obekräftade när den saknar siffror och resten av sidan
  läses likadant utan den
  ([Konvertering och kvalitet](#konvertering-och-kvalitet), ADR-0103).
- **Snett och upp och ned i textlagret:** ett tecken som pdfminer räknar
  som upprätt men vars baslinje lutar en halv grad eller mer, som ett
  gatunamn längs en väg eller `73` upp och ned, står inte rakt
  (`konvertering/snett.py`, ADR-0112). Det tas ur sidans flöde som text
  på högkant och räknas på samma sätt för sidans tal. Tecknen skrivs sist,
  efter texten på högkant, i textlagrets ordning: mer än en fjärdedels
  teckenbredd från där förra tecknet slutar blir ett mellanslag, mer än
  två teckenbredder en ny rad. Kursiv stil lutar tecknet men inte
  baslinjen och står rakt.
- **OCR:** ett ord i Tesseracts TSV med minst fyra tecken som är minst
  dubbelt så högt som brett står på högkant. Hela Tesseract-raden med
  ett sådant ord räknas till stämpeln, så att också korta ord som `Dnr`
  kommer med. Når den första läsningen tröskeln och har sidan sådana
  rader, målas deras rutor vita och sidan läses om, så att styckena inte
  bryts av stämpeln. Raderna skrivs sist, i Tesseracts ordning. Når
  omläsningen inte tröskeln gäller den första läsningen, som förut.

### Markdown-texten

Hur och varför står i
[ADR-0014](decisions/0014-markdown-texten-och-steg-2.md) och
[ADR-0021](decisions/0021-texten-ar-riktig-markdown.md). Texten är
riktig Markdown: CommonMark med GFM:s tabeller och genomstrykning, och
GitHubs formler med `$`. Efter front matter följer sidorna i ordning.
Varje sida börjar med kommentaren `<!-- sida N -->`, så att en sida i
`kvalitet_per_sida` eller `tal_obekraftade` går att hitta i texten.
Markören räknas bara som en egen rad, och den skrivs och läses bara i
`sidmarkor.py`.

- **Texten** är textlagret med bevarad uppställning (pdfplumber,
  `layout=True`). Raderna skrivs utan indrag, men mellanrummen inne i
  raden står kvar, så att två tal i följd inte flyter ihop. U+FEFF tas
  bort, så att en rad med bara det blir tom, och flera tomma rader blir
  en. Raderna är mjuka radbrytningar, så de flyter ihop till
  ett stycke när texten visas, liksom mellanrummen; uppställningen finns
  i råfilen.
- **Spalter** läses en i taget (K41, se [Spalter](#spalter)).
- **Text på högkant** står sist på sidan (K41, se
  [Text på högkant](#text-på-högkant)).
- **Escapningen** gör att texten visas som den stod. Bara det som annars
  ändrar betydelse får ett `\` framför sig:
  - i radens början: talet i `1.` och `1)` (`1\.`), `-` och `+` följda av
    mellanslag, tabb eller radslut, `#`, `>`, och `[` i något som liknar en
    länkdefinition (`[1]: …`);
  - en rad av bara `-`, `=`, `_`, `*`, `|`, `:` och mellanslag får ett
    `\` först, och i övrigt escapas bara `*` och `_`;
  - var som helst: `\` före ett skiljetecken eller i radslutet, `` ` ``,
    `*`, `~`, `$`, `<` före en bokstav, `/`, `!` eller `?`, `&` i
    något som liknar en entitet (`&amp;`, `&#776;`), `]` före `(` eller
    `[`, och `_` som inte står mellan två bokstäver eller siffror.
- **En OCR-sida** escapas på samma sätt, och raderna skrivs utan indrag.
- **En osäker tabell** står där den står på sidan, som ett kodblock märkt
  `osaker-tabell` med uppställningen kvar. Staketet är längre än varje
  följd av backticks i blocket.
- **En säker tabell**, med eller utan lodräta linjer, står inte i sidans
  text. Den står efter texten, i
  sidans ordning, som en länk till sin CSV (`[Tabell 3-1](<namn>.tabeller/3-1.csv)`)
  följd av tabellen i Markdown. En tabell över flera sidor står efter
  första sidans text (`[Tabell 9-12-1](<namn>.tabeller/9-12-1.csv)`).
  Där är första raden tabellhuvud, eftersom Markdown kräver ett. Cellerna escapas som texten utom i radens början;
  `|` skrivs `\|` och en radbrytning `<br>`.
- **En sida utan text** (`tom`, `bild`, `ointressant`, `ej-konverterad`) har bara sin kommentar.
  En `.md` för ett dokument som inte gick att hämta eller öppna har ingen
  text alls.
- **Lint.** CI kör markdownlint-cli2 på varje `.md` som en pull request
  lägger till eller ändrar, med reglerna i `.markdownlint-cli2.jsonc`.
- **Dokument från före version 0.4.0** rättades en gång med samma regel
  utan att hämtas igen, och har kvar sin äldre version i `pipeline` tills
  de konverteras om.

### Personuppgifter

Varför står i
[ADR-0022](decisions/0022-personuppgifter-maskas-vid-konverteringen.md).
Konverteringen maskar fyra slags uppgifter i sidans text och i varje
tabellcell, innan något skrivs. Uppgiften byts mot en markör inom
parentes; resten av raden står kvar.

| Uppgift      | Känns igen som                                                       | Markör                       |
| ------------ | -------------------------------------------------------------------- | ---------------------------- |
| Personnummer | `ÅÅMMDD-NNNN`, `ÅÅMMDD+NNNN`, `ÅÅÅÅMMDD-NNNN` eller `ÅÅÅÅMMDDNNNN` med århundradet 19 eller 20, där månaden och dagen finns (dag 61–91 för samordningsnummer) och kontrollsiffran stämmer | `(personnummer borttaget)` |
| Mobilnummer  | `07` följt av 0, 2, 3, 6 eller 9 och sju siffror, eller samma nummer med `+46` i stället för nollan, i svenska grupperingar (`070-123 45 67`, `0701234567`, `+46 70 123 45 67`) som inte står mitt i en följd av korta talgrupper, också direkt efter `.` eller `,` och bredvid ett annat nummer | `(mobilnummer borttaget)` |
| E-postadress | något`@`domän`.`toppdomän                                              | `(e-post borttagen)`         |
| Gatuadress   | ett gatunamn som slutar på väg, gata, gränd, stig, backe, torg, allé, led, lid eller plats (i grundform eller bestämd form, också som eget ord: `Exempels väg`), med nummer och ibland lägenhetsnummer, följt av postnummer och ort på samma eller nästa rad | `(adress borttagen)`         |

- **Talen runt omkring** rörs inte. Ett personnummer utan bindestreck
  med tio siffror känns inte igen, eftersom samma form finns bland
  beloppen; ett mobilnummer omgivet av fler talgrupper är en del av en
  tabell, inte ett nummer.
- **Postnummer och ort** står kvar efter en maskad gatuadress. Ett ord
  med samma efterled följt av tal som liknar gatunummer och postnummer
  (`Parkeringsplats 2 345 67 Totalt`) maskas också.
- **Namn och fasta telefonnummer** maskas inte.
- **Escapad text.** Mönstren tål `\` före `_` i en e-postadress och `<br>`
  mellan gatuadress och postnummer i en tabellcell, så att samma regel
  gäller text som redan escapats (ADR-0021).
- **Poolen** maskas med `python -m kommunhandlingar.maska_poolen data`, som
  skriver om varje `.md` och CSV där något maskas, utan att hämta PDF:en.
  `pipeline` rörs inte. En andra körning ändrar ingenting.
- **Datakontrollen** faller på en fil där maskningen skulle ändra något.
- **Det som inte känns igen** står kvar: ett nummer som OCR läst fel, som
  delats av en radbrytning eller skrivits med tankstreck, `(+46)` eller
  `0046`, en adress utan postnummer, och ett gatunamn med ett annat
  efterled (`Hamnvägen` maskas, `Hamnen 3` inte).
- **Koden** står i `src/kommunhandlingar/personuppgifter.py`, som
  konverteringen, poolkommandot och datakontrollen delar.

## Steg 2: hämta och konvertera

`python -m kommunhandlingar.hamta kommuner/<kommun>.toml <arbetskatalog>`
läser `<arbetskatalog>/<kommun>.kandidater.json` och skriver i `data/` i
samma repo som kommunfilen. Kandidaterna tas i listans ordning, utom de
som bara ska konverteras om, som tas sist (K13), och för var och en avgör
K8 och K9 vad som händer. Sammanfattningen räknar
utfallen och nämner varje dokument som inte gick att hämta, med orsak.

- **Platsen** för en ny källnyckel är organ, datum och typ. En bilaga får
  alltid ett namn, ur filnamnet utan `.pdf`, och en kandidat med ett
  `namn` från adaptern (ADR-0068) alltid det namnet. Är platsen upptagen av ett
  dokument vars källnyckel inte längre finns bland kandidaterna blir den
  nya filen en ny version av det, och den gamla källnyckeln flyttas till
  `tidigare_kallnycklar`. Finns den kvar får det nya dokumentet ett namn
  ur adaptern eller filnamnet, eller ett löpnummer om namnet är upptaget
  eller tomt.
- **PDF:en** strömmas till en temporär katalog utanför repot, och
  katalogen tas bort när dokumentet är klart, också om något gick fel.
- **Tiderna** `hamtad` och `konverterad` skrivs i UTC, på sekunden.
- **En fil som pdfplumber eller pdfminer inte kan läsa**, hur felet än
  ser ut, blir `ej-konverterad` med `trasig-pdf`, och felet skrivs ut, så
  att en enda fil inte stoppar körningen.
- **Ett dokument med samma källnyckel och sha256** under en ny adress får
  bara ny `kalla_url`; texten och tabellerna rörs inte. Kan en senare
  version av poolen ändra det (K86) konverteras det om i stället.
- **En kandidat med ett hinder**, som `utan-datum` (ADR-0137), hämtas
  inte. Den skrivs som ett misslyckat försök, `ej-hamtad` med hindret i
  `fel`, på sin plats som andra kandidater.

## Tabeller

Hur och varför står i
[ADR-0009](decisions/0009-tabellernas-harkomst-och-csv-format.md). Varje
säker tabell blir en CSV i dokumentets tabellkatalog, som heter som
`.md` men med `.tabeller` i stället för `.md`. Ett dokument utan säkra
tabeller har ingen tabellkatalog.

- **Filnamnet** är `<sida>-<nr>.csv`, utan inledande nollor: sidnumret
  från 1, och tabellens nummer på sidan från 1, uppifrån och ned och vid
  samma höjd från vänster till höger. `3-2.csv` är den andra tabellen på
  sidan 3. En tabell som fortsätter på följande sidor
  ([Tabeller över flera sidor](#tabeller-över-flera-sidor)) heter
  `<sida>-<sista sida>-<nr>.csv`, där sidan och numret är där tabellen
  börjar: `9-12-1.csv` börjar som första tabell på sidan 9 och slutar på
  sidan 12. Numren på en sida räknar bara de tabeller som börjar där.
  En tabell som tolkats ur ett diagram heter `<sida>-<nr>.tolkad.csv`
  och numreras för sig ([Tolkade figurer](#tolkade-figurer)).
- **Härkomsten** är front matter i tabellkatalogens `.md`. Tabellerna
  har ingen egen. Står sidan i `tal_obekraftade` är talen i dess CSV:er
  inte bekräftade; det syns bara i `.md`.
- **Formatet** är CSV som i [RFC 4180](https://www.rfc-editor.org/rfc/rfc4180),
  men med radslut LF i stället för CRLF: UTF-8 utan BOM och komma som
  skiljetecken. Varje rad har lika många fält. Cellerna står som de
  lästes: inget tal görs om, decimalkommat står kvar, och en radbrytning
  i en cell står kvar inom citattecken. En tom cell är tom, och en
  sammanslagen cells text står i dess första cell, uppe till vänster,
  medan cellerna den täcker är tomma. Den första raden är tabellens
  första rad och tolkas inte som rubrik.
- **Datakontrollen** prövar att varje CSV heter så, att numren på en
  sida följer på varandra utan lucka, och att sidan finns och är `ok`
  eller `tabell-osaker`. För en tabell över flera sidor gäller det varje
  sida i spannet, och ingen annan tabell får börja inne i spannet eller
  ha samma sida och nummer. För en tolkad CSV prövar den i stället att sidan står i `tolkade` och att
  talen står i sidans text ([Tolkade figurer](#tolkade-figurer)).

## Facit för konverteringen

Varför står i
[ADR-0025](decisions/0025-facit-for-konverteringen.md). Ett urval av
sidor ur riktiga handlingar konverteras och jämförs med ett facit, så att
det syns om en ändring gör konverteringen bättre eller sämre, och när
poolen är värd att konvertera om (ADR-0019).

- **Urvalet** är en katalog per dokument under `tests/fixtures/facit/`:
  `utdrag.pdf` med de valda sidorna, under 1 MB, `facit.toml` och en CSV
  per tabell. `facit.toml` säger vilket dokument i poolen sidorna kommer
  från, källans adress och sha256, sidorna i originalet och vad som är
  svårt med dem, och har en post per sida: antingen `tal`, sidans tal i
  läsordning, eller `skannad = true` för en sida som bara är en bild.
  En skannad sida har inga tal och inga tabeller i facit; dess tal ska
  bara vara märkta.
- **Ett nytt dokument** i urvalet tas ut ur källans PDF med pypdfium2,
  med sidor utan personnamn och utan något som maskas. Talen tas ur
  textlagret med `pdftotext -layout`, och pdfplumber ska ge samma
  siffergrupper; där de skiljer sig avgör sidbilden. Tabellerna skrivs
  oberoende av konverteringen och kontrolleras mot sidbilden, rad för rad.
  Sedan sparas måtten om, och ögonblicksbilden skrivs om
  ([Ögonblicksbilden av konverteringen](#ögonblicksbilden-av-konverteringen)).
- **Facittabellerna** heter som poolens (`<sida>[-<sista sida>]-<nr>.csv`,
  sidorna i utdraget) och skrivs i samma CSV-format, men så som tabellen
  står på sidan: varje rad med sin hela etikett, också när etiketten
  bryts på två rader, och tabellens rubrik överst. `[rubrikrader]` i
  `facit.toml` anger hur många rader rubriken har när de inte är en. En
  **datarad** är en rad under rubriken med minst ett tal. En tabell över
  flera sidor är en CSV, och en rubrik som upprepas på nästa sida står
  inte med, varken i CSV:en eller i den sidans `tal` (K19).
- **Ett tal** är en cell som är ett tal eller ett streck, enligt samma
  mönster som konverteringen använder för celler. Cellerna jämförs med
  blanktecknen hopslagna och utan mellanrum mellan ett minustecken och
  talet. Övriga celler är etiketter; av dem jämförs bara bokstäverna.

Jämförelsen görs för varje tabell som konverteringen skrivit som CSV,
efter sammanslagningen över sidor:

1. **En rad stämmer** med en rad i facit när den har lika många fält,
   varje tal står i samma kolumn och är lika, och etikettens bokstäver är
   början eller slutet av facitradens. En rad med tal men utan etikett
   stämmer bara med en facitrad utan etikett.
2. **Rubriken** är raderna före den första rad som stämmer med en datarad
   i facit. Den stämmer när talen i den, kolumn för kolumn uppifrån och
   ned, är desamma som i facits rubrik, hur raderna än delats. En rad med
   tal i rubriken som har andra tal än facits rubrik är en fel rad.
3. **En fel rad** är en rad med tal efter rubriken som inte stämmer med
   någon rad i facittabellerna på samma sidor. En facitrad räknas bara
   en gång: står samma rad två gånger är den andra fel. Har ingen rad
   stämt är varje rad med tal fel.
4. **En påhittad tabell** är en CSV med tal på sidor där facit inte har
   någon tabell.

Varje facittabell får sedan ett utfall:

| Utfall          | Betyder                                                         |
| --------------- | --------------------------------------------------------------- |
| `ratt`          | Varje datarad stämmer med en rad i samma CSV, CSV:en har inga rader ur en annan facittabell, och rubriken stämmer. |
| `ofullstandiga` | Några datarader stämmer, men inte så. Noten säger varför: rader saknas, tabellen är delad på flera CSV:er, ihop med en annan tabell, eller rubriken stämmer inte. |
| `osakra`        | Ingen datarad stämmer, och någon av tabellens sidor är märkt: inte `ok`, eller i `tal_obekraftade`. |
| `saknade`       | Ingen datarad stämmer, och sidorna är `ok` med bekräftade tal.    |

Till sist jämförs talen. På sidorna som inte står i `tal_obekraftade` och
inte är skannade i facit räknas siffergrupperna (`\d+`) i sidans text och
i CSV:erna, och jämförs med siffergrupperna i facits `tal`, för hela
dokumentet på en gång. `tal_avviker` är antalet som saknas plus antalet
som tillkommit; ett tal som delats av
ett mellanrum (`4 76,7` för `476,7`) eller slagits ihop med ett annat
syns där. Ett tecken framför ett tal i texten jämförs inte. `omarkta` är
antalet skannade sidor som inte står i `tal_obekraftade`.

`python -m kommunhandlingar.facit` skriver måtten per dokument, med en
not för varje avvikelse, och totalt. Med `--spara` skrivs totalen på raden
för poolens version i `tests/fixtures/facit/matt.csv`. Urvalet läses ur
`--urval`, som förval `tests/fixtures/facit` räknat från arbetskatalogen;
paketet räknar inte fram platsen ur sin egen sökväg, eftersom `tests/`
inte följer med när paketet installeras som en fast version. Finns
katalogen inte stoppar kommandot med ett fel som säger det. Testet prövar att
raden för den installerade versionen stämmer med en ny körning. Testet
prövar också att varje tal i en facittabell står bland sidans `tal`, att
facittabellernas rader har lika många fält, och att textlagret i utdragen inte
har något som maskas enligt [Personuppgifter](#personuppgifter).

## Ögonblicksbilden av konverteringen

Facit räknar mått; ögonblicksbilden låser hela utdatan (K77). Testet
`tests/test_ogonblicksbild.py` konverterar PDF-fixturerna i
`tests/fixtures/pdf/` och facit-utdragen och jämför kvalitetsfälten
(`kvalitetsfalt`), texten (`skrivning.kropp`) och varje CSV
(`skrivning.tabellfiler`) med `tests/fixtures/ogonblicksbild/`, tecken
för tecken.

- **Formen** är poolens: `<namn>.md` och bredvid den `<namn>.tabeller/`,
  skrivna med `skrivning.skriv`. Namnet är PDF:ens, och för ett
  facit-utdrag katalogens. Front matter har bara kvalitetsfälten, utan
  `pipeline`, vars versioner byts när ett verktyg uppdateras; fälten om
  källan och hämtningen kommer inte från konverteringen.
- **OCR-sidor** ligger utanför. Vad Tesseract läser beror på dess
  version, så testet ersätter läsningen av en sida som går till OCR med
  en fast text och kvaliteten `ocr`. Att sidan gick till OCR, och allt
  på de andra sidorna, jämförs ändå.
- **Ett dokument i bilden** som inte längre konverteras, till exempel när
  ett facit-utdrag byter namn, får testet att falla.
- **En avsiktlig ändring** av utdatan skriver om bilden med kommandot i
  [01-BIDRA.md](01-BIDRA.md#ögonblicksbilden-av-konverteringen), och
  diffen följer med ändringen.

## Ögonblicksbilden av webbplatsen

Testerna av webbplatsen prövar enskilda texter och länkar;
ögonblicksbilden låser allt bygget skriver (K78). Testet
`tests/test_webbplatsbild.py` bygger webbplatsen som
`python -m kommunhandlingar.webbplats` gör, med `bygg.bygg` och sidan med
avvikelserna, ur poolen i `tests/fixtures/webbplats/pool/` och med en fast
byggtid, och jämför varje fil i utkatalogen med
`tests/fixtures/webbplats/ogonblicksbild/`, tecken för tecken.

- **Poolen** är påhittad och liten: Exempelby med en föregångare,
  sammanträdessidor från 2024, kallelse, handlingar och protokoll med
  paragrafer, en tabell, ett dokument som inte gick att hämta, ett med
  tolkade figurer och granskning, ett namngivet dokument i ett projekt,
  några rader i `kalender/`, `mal/`, `uppfoljningar/` och `projekt/` och
  i varje slags spår, och en avvikelse. Den täcker inte varje gren.
- **En kommun**, som webbplatserna i drift: översikten är `index.html`.
  Startsidan för flera kommuner ligger utanför bilden och prövas i
  `tests/test_webbplats.py`.
- **Hela filerna** sparas, inte kontrollsummor, så att diffen visar vad
  som ändrats. En sida med lång rad, som
  kalendern, visar raden i sin helhet.
- **Bygget beror inte på** var poolen ligger, klockan eller
  `PYTHONHASHSEED`; byggtiden är testets. En fil som tillkommer eller
  försvinner får testet att falla.
- **En avsiktlig ändring** av sidorna skriver om bilden med kommandot i
  [01-BIDRA.md](01-BIDRA.md#ögonblicksbilden-av-webbplatsen), och diffen
  följer med ändringen.

## Webbplatsens skript

Sidorna har tre små skript, `kalender.js`, `mal.js` och `perspektiv.js`
i `webbplats/`, som bäddas in i sidan när den byggs. Stilarna i
`webbplats/*.css` bäddas in på samma sätt, genom `webbplats/inbaddning.py`,
som läser varje fil en gång. Hur och varför skripten kontrolleras står i
[ADR-0104](decisions/0104-webbplatsens-skript-med-eslint-och-jsdom.md)
(K83).

- **ESLint** håller gränserna i "Ren kod – strikt", målen för skripten
  och de högre gränserna för deras tester (K87), med `eslint.config.mjs`,
  och JavaScripts vanliga felkontroller. Ett skript räknas som Python:
  varje rad i en funktion, också tomma och kommentarer. Funktionen som
  omsluter ett helt skript räknas inte, som modulnivån i Python. ESLints
  komplexitet räknar också `&&`, `||` och `?:`, vilket ruffs inte gör, så skripten mäts något strängare.
  Skriptens rubriker pekar ännu bara på Python-testerna, och
  `perspektiv.js` säger att beteendet prövas för hand; rubriken bäddas in
  i sidan och står i den låsta bilden, så den rättas när skripten ändras
  nästa gång.
- **Testerna** i `tests/js/` körs med Nodes testkörare. De läser en sida
  ur ögonblicksbilden av webbplatsen (K78) i jsdom, kör skriptet så som
  det står i `src/`, inte sidans inbäddade kopia, och klickar som en
  läsare. Klockan är fast. Ett fall som bilden saknar, som ett bytt mål
  eller ett fokusområde, ställs upp genom att sidan ändras före skriptet.
- **Versionerna** står exakt i `package.json`, som CI installerar med
  `npm ci --ignore-scripts` (ADR-0115) ur den incheckade
  `package-lock.json` (ADR-0117). Paketet som datarepona installerar påverkas inte.

## Låsta beroenden

Hur och varför står i
[ADR-0117](decisions/0117-transitiva-beroenden-installeras-ur-lasfiler.md)
(K94).

- **Python.** `uv.lock` låser hela trädet med hashar, också setuptools i
  gruppen `bygg`. Varje jobb installerar med
  `.github/actions/installera`: `uv export --locked` skriver trädet till
  `$RUNNER_TEMP/krav.txt`, pip installerar det med `--require-hashes
  --no-deps --only-binary :all:` och sedan paketet utan beroenden och utan
  byggisolering. Kontrollen tar med `utveckling` och låter `pip-audit`
  granska samma fil, som actionen ger som output `krav`.
- **npm.** `package-lock.json` låser ESLint, jsdom och markdownlint-cli2
  med deras beroenden, och CI installerar med `npm ci --ignore-scripts`.
- **Uppdateringar.** Dependabot följer `uv` och `npm` och uppdaterar
  manifestet och låsfilen i samma PR. Paketen längre ner i trädet flyttas
  när ett direkt beroende kräver det eller vid en känd sårbarhet.
  Kalibreringen av väg H körs också när bara `uv.lock` ändras.

## Tolkade figurer

Hur och varför står i
[ADR-0017](decisions/0017-figurer-marks-och-tolkas-i-efterhand.md). En
figur tolkas i efterhand, för hand, av en Claude-session, enligt
`.claude/skills/tolka-figurer/SKILL.md`. Konverteringen tolkar ingenting.

- **Arbetslistan** är varje dokument med sidor i `figurer` som inte står
  i `tolkade`:
  `python -m kommunhandlingar.tolkning lista data`.
- **Sidorna** renderas med
  `python -m kommunhandlingar.tolkning rendera <md> <katalog>`, som hämtar
  originalet från `kalla_url` med samma artighet som steg 2, prövar att
  sha256 stämmer med front matter och sparar varje otolkad sida i
  `figurer` som `<sida>.png` i 144 dpi. PDF:en raderas. Har originalet
  ändrats renderas ingenting, och dokumentet står kvar i arbetslistan
  tills det konverteras om.
- **Tolkningen** står sist på sidan i `.md`, efter sidans text och
  tabeller, och börjar med kommentaren
  `<!-- tolkning: <modell>, <ÅÅÅÅ-MM-DD> -->`. Därefter, för varje figur
  på sidan, i sidans ordning:
  - **ett diagram med utskrivna tal** blir en tolkad CSV,
    `<sida>-<nr>.tolkad.csv` i tabellkatalogen, och en länk till den
    (`[Tolkad tabell 5-1](<namn>.tabeller/5-1.tolkad.csv)`) följd av en
    mening om vad diagrammet visar. Bara tal som står utskrivna i
    diagrammet tas med, aldrig en stapels höjd avläst mot axeln;
  - **ett schema eller ett flöde** blir ett kodblock märkt `mermaid`;
  - **en karta, ett foto eller ett diagram utan utskrivna tal** blir en
    kort beskrivning.

  En sida som inte hade någon figur får bara kommentaren och meningen
  `Ingen figur.`
- **`tolkade`** får sidans nummer när tolkningen är skriven, så att
  `tolkade` alltid är sidor ur `figurer`, i samma ordning.
- **Datakontrollen** prövar att `figurer` och `tolkade` är `null`
  samtidigt, att `figurer` bara har sidor som finns i dokumentet, att
  `tolkade` är sidor ur `figurer` i ordning, och att varje sida i
  `tolkade`, och ingen annan, har precis en tolkning, med modell och
  datum. Har dokumentet en tolkning ska sidkommentarerna stå en gång
  var, från 1 till sista sidan. I en tolkad CSV ska varje tal i varje
  cell stå i sidans text före tolkningen, och en cell med siffror som
  inte är ett helt tal, som `65–79 år` eller `2022-23`, ska stå
  ordagrant där. Sidans text är då utan länkarna till tabellerna och
  utan Markdowns escapning, som den stod i PDF:en, och ett tal är ett
  helt tal med tusentalsmellanrum: `120` står inte i `1 120` eller
  `1 250–1 120`, och inget tal står i `13.30`, `2025-10-08`, `2022/23`,
  `K15` eller `3a`. En cell som står ordagrant
  är heller ingen del av ett tal: `5–3` står inte i `2,5–3,5`, och
  `250–300` inte i `1 250–300`. Eftersom tusentalen skiljs med
  mellanslag läses tal med ett enda mellanslag emellan ihop, som axeln
  `0 100 200` eller värdena `90 130`, och ett sådant tal går inte att
  ta med för sig. Två siffergrupper som kan vara ett tal delat över en
  radbrytning eller ett smalt mellanslag, en till tre siffror följda av
  exakt tre, räknas inte som tal, så att `5⏎053 kronor` inte ger talen
  `5` och `053`. Står båda delarna ensamma på var sin rad, eller med
  minst två mellanslag till resten av raden, som talen i ett diagram,
  räknas de. På en sida som lästs med OCR stäms talen
  av mot OCR-texten och är lika obekräftade som den, utom när väg H
  bekräftat sidans tal (K85). Att texten före
  tolkningen är orörd prövas inte mekaniskt; det syns i PR:ens diff.
- **En ny konvertering** av dokumentet skriver om `.md` och
  tabellkatalogen som vanligt, också när bara källnyckeln har bytts
  (K9); tolkningarna försvinner då, och sidorna hamnar i arbetslistan
  igen.

## Granskade dokument

Hur och varför står i
[ADR-0055](decisions/0055-granskade-dokument-konverteras-inte-om.md). Ett
dokument granskas för hand, av en Claude-session eller en människa,
enligt `.claude/skills/granska-dokument/SKILL.md`.

- **Sidorna** renderas med
  `python -m kommunhandlingar.tolkning rendera <md> <katalog> --sidor 1,2,3`,
  som hämtar och prövar originalet som för figurerna.
- **Rättningen** görs i dokumentets `.md` och tabellkatalog: texten
  rättas efter originalet, en osäker tabell skrivs som CSV enligt
  [Tabeller](#tabeller) när den går att läsa säkert, och figurerna tolkas
  enligt [Tolkade figurer](#tolkade-figurer). På en sida som lästs med
  OCR rättas texten där den står; en sådan sida får inga CSV:er.
- **Det som är osäkert** efter granskningen står på sidan, efter sidans
  text och före en tolkning, som en rad som börjar med
  `> **Granskning:**` följd av vad som är osäkert. Markdowns escapning
  gör att ingen rad ur källan börjar med `>`.
- **Märkningen:** `granskad` får dagens datum. En sida som är `ocr` eller
  `ej-konverterad`, eller som står där av något annat skäl, och vars tal
  jämförts med originalet tas bort ur `tal_obekraftade`. En sida som är `tabell-osaker` där varje tabell
  skrivits som CSV blir `ok`, och `kvalitet` räknas om från sidorna enligt
  [Konvertering och kvalitet](#konvertering-och-kvalitet). En sida som
  inte har någon text som ska lagras, som en karta, handskrift eller ett
  omslag, kan märkas `ointressant` (K73); en text som redan står på den
  tas bort. Övriga sidor behåller sin kvalitet; den säger hur texten
  lästes.
- **Omkonverteringen** hoppar över ett granskat dokument: det räknas som
  aktuellt oavsett version. Kommer det under en ny adress eller en ny
  källnyckel med samma sha256 skrivs bara adressen och nyckeln in, och en
  gammal nyckel flyttas till `tidigare_kallnycklar` (K9). Ett original med en annan sha256 blir
  en ny version (K9) med `granskad: null`, och granskningen får göras om.
- **Datakontrollen** prövar att `granskad` är `null` eller ett datum, att
  den är `null` för `ej-hamtad`, och prövar inte att ett granskat
  dokuments `ocr`- och `ej-konverterad`-sidor står i `tal_obekraftade`.

## Steg 3: indexet

Hur och varför står i
[ADR-0070](decisions/0070-indexet-och-ingangen-byggs-med-webbplatsen.md)
(K47). Indexet byggs med webbplatsen (`webbplats/dokumentindex.py`) och checkas
inte in. Det visar poolen som den är; versionerna står i git (ADR-0003).

- **`<kommun>/index.jsonl`** har en rad per dokument under
  `data/<kommun>/`, i sökvägarnas ordning. Raden är ett JSON-objekt med
  [front matter](#front-matter) i schemats ordning: `null` blir `null`,
  en lista en lista, och `lopnr`, `bytes`, `sidor` och sidnumren i
  `tal_obekraftade`, `figurer` och `tolkade` blir tal. Efter front matter
  står `fil`, sökvägen i repot (`data/<kommun>/…/<typ>.md`), `sida`,
  sidan på webbplatsen relativt dess rot, och `tabeller`, filnamnen i
  dokumentets tabellkatalog i bokstavsordning, `[]` när den saknas.
  Tabellerna ligger på webbplatsen i `<sida utan .html>.tabeller/`.
- **`llms.txt`** i webbplatsens rot (`webbplats/llms.py`) följer
  <https://llmstxt.org/>: rubrik, sammanfattning, hur `kvalitet` och
  `tal_obekraftade` ska läsas och en länk till fälten här, och för varje
  kommun ett avsnitt med indexet, översikten, varje organs sida i
  kommunfilens ordning och de filer skrivna för hand som kommunen har
  (kalendern, målen, uppföljningarna, spårfilerna och projekten), länkade
  med `<repo>/raw/main/`. Webbplatsens sidor länkas relativt. Där står
  också paragraferna och hur `beslut` ska läsas, och en länk till Giffås
  `llms.txt`, ingången till projektets alla sajter. Varje sidas sidfot
  länkar `llms.txt`, så att en AI-chatt som läser sidan utan skript hittar dit.

### Paragraferna och ärendena

Hur och varför står i
[ADR-0071](decisions/0071-protokollen-delas-per-paragraf-vid-bygget.md)
(K48). Delningen är en ren funktion av ett protokolls text
(`paragrafer.py`, paragrafens delar i `paragrafinnehall.py` och
diarienumren i `diarienummer.py`), som konverteringen, kommandot,
datakontrollen och bygget delar.

- **En rubrikrad** har `§` och numret först, med eller utan mellanslag och
  ibland efter organets förkortning med två till fyra versaler (`BN § 1`,
  `AU § 326`). Efter numret får bara ett diarienummer eller `forts`
  stå; `§§ 6-9`, `§ 85/2016` och `7 kap 18 c §` är inga rubrikrader. Ett
  ensamt `§ 4` räknas bara efter en tom rad, en sidbrytning eller en rad
  med bara ett datum. Ett avsnitt går från rubrikraden till nästa.
- **Vilka avsnitt som blir paragrafer.** Ett avsnitt vars rubrik, på
  någon av sina tre första rader, har en punktrad (`....`, `…`, eller
  `...` följt av sidnumret) är innehållsförteckningens och hoppas över. Ett avsnitt direkt efter ett
  med samma nummer är en fortsättningssida, med eller utan `forts`, och
  läggs till. Har ett nummer ändå flera avsnitt gäller det sista,
  eftersom närvarolistan räknar upp numren först. Paragraferna står i
  protokollets ordning.
- **Rubriken** är första raden efter rubrikraden som inte är en
  sidbrytning eller börjar med `Dnr`, och `null` när paragrafen börjar
  med ett avsnitt (Beslut, Sammanfattning, …) eller sidfoten (en rad som
  börjar med Justerare, eller den digitala signaturens rad "Det här
  dokumentet är digitalt signerat"). Står sidhuvudet före rubriken i textlagret blir
  det rubriken.
- **Diarienumren** är numren efter `Dnr`, `Diarienr` eller `Diarienummer`,
  med stora eller små bokstäver och med eller utan mellanslag före numret,
  på rubrikraden, numret som står ensamt där (`§ 142   GV/2014:4`), och
  numren på rader som börjar med `Dnr` före första avsnittet eller
  sidfoten, i ordning och utan dubbletter. Ett `Dnr` inne i rubriken är en
  annan myndighets och tas inte med. Ett tankstreck, och mellanslag kring
  bindestrecket eller mellan förled och år, blir ett bindestreck
  (`BN 2016–000170` blir `BN-2016-000170`). Ett förled som står två
  gånger efter etiketten läses en gång (`VO VO-2026-00191` blir
  `VO-2026-00191`, ADR-0110); annars skrivs numret som det står.
- **Beslutet** är raderna efter raden Beslut (med eller utan kolon) till
  nästa avsnitt. Avsnitten är en fast lista med protokollens rubriker
  (`AVSNITT` i `paragrafinnehall.py`). Beslutet är `null` när raden
  Beslut saknas på paragrafens första sida, eftersom den då kan höra till
  en paragraf som tappat sitt `§`, och när beslutet når en sidbrytning
  eller sidfoten först, eftersom det kan fortsätta på nästa sida.
- **`arenden`** (`arenden.py`) är paragrafernas diarienummer, sorterade
  och utan dubbletter, och skrivs när ett protokoll konverteras. `[]` när
  paragraferna saknar diarienummer, `null` när inga paragrafer hittas och
  för alla andra typer än `protokoll`.
- **Poolen** fylls med `python -m kommunhandlingar.arenden data`, som
  skriver om bara raden `arenden` där den inte stämmer, också i granskade
  dokument, utan att hämta PDF:en. En andra körning ändrar ingenting.
- **Datakontrollen** faller på ett dokument vars `arenden` inte stämmer
  med texten och säger vad fältet borde vara.
- **`<kommun>/paragrafer.jsonl`** (`webbplats/paragrafindex.py`) har en
  rad per paragraf i protokollen, i sökvägarnas och protokollets ordning:
  `organ`, `datum`, `lopnr` (tal eller `null`), `paragraf` (numret),
  `rubrik`, `diarienummer` (en lista), `beslut`, `sidnummer` (sidan
  paragrafen börjar på), `kvalitet` (den sidans kvalitet),
  `tal_obekraftade` (om sidan står i dokumentets `tal_obekraftade`), och
  `fil` och `sida` som i indexet, med `#sida-<sidnummer>` efter sidan.
  Paragraftexten följer inte med.
- **`sok.json`** (`webbplats/sokindex.py`, K62) i webbplatsens rot är
  sökindexet för knappen *Sök* i projektets gemensamma sajtrad, i det
  format som
  [Giffås beslut 0018](https://github.com/moggleif/giffa/blob/main/beslut/0018-sok-i-sajtraden.md)
  bestämmer: en grupp per kommun, *Protokollen i* och kommunens namn, med en post
  per rad i `paragrafer.jsonl`, nyast först. Posten har `rubrik`
  (paragrafens, eller `§ <nummer>` när den saknas), `adress` (`sida`),
  `om` (organets namn, datumet i klartext, paragrafen och varje
  diarienummer), `traff` (rubriken och diarienumren i små bokstäver) och
  `text` (organet i små bokstäver), så att ett ord som också är ett organs
  namn ger paragraferna med ordet i rubriken först.
- **Dokumenten i `sok.json`** (`webbplats/sokdokument.py`, K96,
  [ADR-0119](decisions/0119-dokumenten-i-sokindexet-och-texten-pa-github.md))
  står i en andra grupp per kommun, *Dokumenten i* och kommunens namn,
  efter protokollens: en post per dokument, nyast först. `rubrik` är typen
  och namnet som på organets sida, med stor första bokstav, `adress` dokumentets sida, `om`
  organets namn, datumet i klartext och kvaliteten som organets sida
  skriver den (`organsida.kvaliteten`): kvaliteten och, när de finns,
  antalet sidor med obekräftade tal och med osäkra tabeller
  (`tabell-osaker`). `traff` är rubriken med namnets bindestreck som
  mellanslag, och `text` organet och datumet i klartext.
- **Hela texten** söks på GitHub: kommunens översikt länkar till
  kodsökningen med `repo:` och `path:data/<kommun>/` ifyllda, ur
  webbplatsens repoadress. GitHub söker inte i filer över 350 kB, och
  länken säger det.

## Webbplatsen

Hur och varför står i
[ADR-0012](decisions/0012-webbplatsen-byggs-i-actions-och-publiceras-pa-pages.md),
för dokumenten
[ADR-0023](decisions/0023-dokumenten-pa-webbplatsen-med-markdown-it-py.md)
för avvikelserna
[ADR-0054](decisions/0054-avvikelserna-pa-webbplatsen-ur-issuen.md)
och för navigeringen
[ADR-0060](decisions/0060-navigeringen-med-oversikt-och-flikar.md).
Webbplatsen är statisk HTML som byggs av
`python -m kommunhandlingar.webbplats <utkatalog> <repoadress> <avvikelsefil>`
och publiceras på GitHub Pages av `.github/workflows/webbplats.yml` vid
varje push till `main`, för hand och när ett issue med etiketten
`avvikelse` öppnas, ändras, stängs eller byter etikett. Inget av det som byggs checkas in.

- **Sidorna:** en startsida, en översikt per kommunfil i `kommuner/`
  (`<kommun>.html`; med en enda kommun är översikten också
  startsidan), en statussida per kommun (`<kommun>/status.html`),
  en sida per organ i kommunfilen
  (`<kommun>/<organ>.html`), en sida per sammanträde med kallelse punkt
  för punkt (`<kommun>/<organ>/<år>/<sammanträde>.html`,
  [Sammanträdets sida](#sammanträdets-sida)), en sida per dokument i poolen, på samma
  sökväg som under `data/` med `.html` i stället för `.md`, och en
  kalender per kommun med en kalenderfil (`<kommun>/kalender.html`,
  [Kalendern](#kalendern)), och en sida om målen och direktiven för
  varje organ med rader i kommunens målfil
  (`<kommun>/<organ>/mal-och-direktiv.html`,
  [Mål och direktiv](#mål-och-direktiv)), en sida om lokalbehoven för
  varje organ med rader i kommunens lokalbehovsfil
  (`<kommun>/<organ>/lokalbehov.html`, [Lokalbehov](#lokalbehov)) och
  för alla organ tillsammans (`<kommun>/kommunen/lokalbehov.html`,
  [Lokalbehoven för hela kommunen](#lokalbehoven-för-hela-kommunen)), en
  sida om initiativärendena för varje organ med rader i kommunens
  initiativfil (`<kommun>/<organ>/initiativ.html`,
  [Initiativärenden](#initiativärenden)), en sida om handlingsplanerna
  för varje organ med rader i kommunens fil med handlingsplaner
  (`<kommun>/<organ>/handlingsplaner.html`,
  [Handlingsplaner](#handlingsplaner)),
  och en sida med avvikelserna
  i källan (`avvikelser.html`, se nedan), och dessutom indexet och
  `llms.txt` ([Steg 3: indexet](#steg-3-indexet)). Sidmallen står i
  `webbplats/mall.py`, dess stil i `webbplats/mall.css` och menyn i
  `webbplats/meny.py`. Var varje sida ligger står bara i
  `webbplats/adresser.py`, så att en sida som flyttar tar sina länkar med
  sig; `tests/test_lankar.py` prövar att varje intern länk i
  ögonblicksbilden pekar på en fil som finns (K78). Det som sidorna över
  tid, kalendern och luckorna delar – länken till ett beslut, "Om sidan"
  och urvalsknapparna – står i `webbplats/ram.py`, och organets
  visningsnamn ger `Kommun.organnamn` (alla organens `Kommun.organnamnen`).
  Varje sida har samma meny (K39, K58,
  [ADR-0081](decisions/0081-menyn-i-projektets-gemensamma-form.md)) i
  projektets gemensamma form – för varje kommun i bokstavsordning efter id
  en undermeny med översikten, kalendern när den finns, statussidan och
  organen grupp för grupp, och sist avvikelserna – med
  sajtens namn, som är kommunens när webbplatsen har en enda kommun,
  annars "Kommunhandlingar". Med en enda kommun är kommunfilens grupper
  själva posterna: först "Handlingar och protokoll", översikten som då
  också är startsidan
  ([ADR-0084](decisions/0084-handlingar-och-protokoll-i-menyn.md)),
  "Kalender" när den finns, en undermeny per grupp och sist "Om poolen"
  med statussidan och avvikelserna, och ingen rubrik upprepar kommunens
  namn ([ADR-0082](decisions/0082-en-kommuns-grupper-ar-menyns-poster.md)). Sidan har också en
  sidfot som länkar till repot och till `llms.txt` och säger när sidan
  byggdes. En pool i
  ett eget datarepo, som Region Hallands (ADR-0080), länkar sitt data och
  sina issues där, och dokumentationen och källkoden i kommunhandlingar
  (`KALLKOD` i `webbplats/mall.py`). Raden till
  projektets övriga sajter läggs dit av Giffås `sajter.js`, som varje sida
  laddar från samma värd före sidans egen stil, så att den egna stilen
  vinner. Utan Giffås filer, som vid förhandsvisning av `_site`, står
  menyn som en lista.
- **Temat** (K51,
  [ADR-0074](decisions/0074-webbplatsen-har-ljust-och-morkt-tema.md)):
  färgerna står som CSS-variabler i sidmallens stil, var och en med ett
  ljust och ett mörkt värde i `light-dark()`, och övriga stilar och
  SVG-figurerna använder variablerna. En webbläsare utan `light-dark()`
  får de ljusa värdena ur en `@supports`-reserv. Sidan följer läsarens
  inställning (`color-scheme: light dark`). Knappen och det valda temat
  kommer från Giffås gemensamma meny
  ([ADR-0083](decisions/0083-temaknappen-i-giffas-sajtrad.md)): Giffås
  `/giffa/tema.js` står i varje sidas `<head>` och sätter temat som
  sparats (nyckeln `sajter-tema`, gemensam för projektets sajter) innan
  sidan ritas, och `/giffa/sajter.js` lägger en ikonknapp i sajtraden som
  byter och sparar temat. Utan `light-dark()`, eller utan Giffås filer,
  visas ingen knapp. Kalenderns organrutor har mörk text på sina
  ljusa toner i båda temana.
- **Kommunens översikt** (K39, `webbplats/oversikt.py`) börjar med
  antalet dokument och det äldsta och senaste datumet. Tabellen har en
  rad per organ i kommunfilens ordning, med varje utskott direkt under
  organet i `hor_till`, och kolumnerna Sammanträden och en per slags sida
  över tid som något av kommunens organ har (K59). Med `grupper` i kommunfilen står varje grupp i en egen
  `<tbody>` med gruppens namn som rubrik. En cell länkar till sidan med
  antalet och vad som räknas: sammanträden, mål (spår i målfilen) eller
  saker (olika namn i spårfilen, med slagets ord, som "12 behov"). Ett
  organ utan sidan får ett streck.
- **Flikarna** (K39, `webbplats/flikar.py`) står överst på organets sida
  och dess sidor över tid: Sammanträden, Mål och direktiv och sedan
  spårslagen i ordningen i `slagen.SLAGEN`, bara de som organet har.
  Översikten och flikarna läser samma lista (`flikar.overtid`), så att en
  ny slags sida syns på båda.
- **Statussidan** (`<kommun>/status.html`) räknar ur front matter i varje `.md` under
  `data/<kommun>/`, utan att läsa indexet. Den har en rad per organ i
  kommunfilens ordning: antal sammanträden (olika `datum` och `lopnr`),
  antal dokument per `typ`, antal dokument per `kvalitet` och antal sidor
  i `tal_obekraftade`, och en tabell med antal sidor per sidkvalitet ur
  `kvalitet_per_sida` och organets andel känd inläsning. Överst står hela
  kommunens känd inläsning: sidor som inte är `ej-konverterad` av alla
  sidor, med samma räkning som `kand_inlasning` (K73,
  [ADR-0101](decisions/0101-statussidan-visar-kand-inlasning.md)). Ett organ utan
  dokument står med som "inget hämtat än". Andelen känd inläsning är den
  enda andel sidan visar.
- **Luckorna** (K7,
  [ADR-0020](decisions/0020-luckor-raknas-fram-lagras-inte.md)) räknas
  ur samma front matter, med sidans byggdatum som dag, enligt reglerna i
  K7 (`webbplats/luckor.py`). Dokumenttabellen har en kolumn med antalet
  luckor, och under tabellerna står varje organ med luckor: dess källor
  ur kommunfilen, åren utan något dokument mellan organets första och
  sista (ADR-0062), och mötenas datum med det som saknas
  (`webbplats/luckavsnitt.py`). Statussidan länkar varje organ till dess
  sida.
- **Organets sida** (K18, `webbplats/organsida.py`) listar sammanträdena
  per år, nyast först, och vid två samma dag det med högst löpnummer
  först. Vid varje sammanträde står dess dokument i ordningen ur
  `kandidat.TYPORDNING`, det utan namn före de namngivna, med kvalitet
  och antal sidor med obekräftade tal, och för ett dokument med `fel`
  felet och en länk till källan. Sist står luckorna (K7) vid
  sammanträdet.
- **Dokumentets sida** (K18, `webbplats/dokumentsida.py`) visar hela
  front matter med fältens namn, i schemats ordning, med källan och
  `.md` i repot som länkar och sidorna i `tal_obekraftade` som länkar
  till sidorna. Ett dokument vars typ inte står i kommunfilens
  `sidor_med_text` visar bara härkomsten, med sidnumren som text, och en
  länk till `.md`; tabellerna kopieras ändå. Texten delas
  vid `<!-- sida N -->` och renderas sida för sida
  (`webbplats/text.py`), under en rubrik med ankaret `sida-N`, sidans
  kvalitet ur `kvalitet_per_sida` och, för en sida i `tal_obekraftade`,
  meningen "Talen på sidan är obekräftade." Ett kodblock
  `osaker-tabell` får en rad före som säger att tabellen är osäker.
  Styckena visas med `white-space: pre-wrap`, så att raderna ur PDF:en
  står kvar. Ett dokument utan sidor, som `ej-hamtad`, får meningen
  "Dokumentet har ingen text."
- **Tabellkatalogerna** kopieras som de är bredvid dokumentets sida, så
  att länkarna i texten till CSV:erna fungerar.
- **Statisk:** ingen JavaScript utom kalenderns (ADR-0032) och målsidans
  (ADR-0050) skript och inga
  externa resurser. Texten i
  dokumenten och avvikelserna renderas av markdown-it-py med CommonMark, GFM:s tabeller
  och genomstrykning, och HTML i källan avslaget, så att inget ur poolen
  blir markup. All annan text ur poolen och issuen går genom `html.escape`, och bara källor
  som börjar med `http://` eller `https://` blir länkar. Ingen
  information bärs av färg.
- **Avvikelserna** (K33, `webbplats/avvikelser.py` och
  `avvikelsesida.py`): arbetsflödet hämtar de öppna issuen med etiketten
  `avvikelse` från projektets egna konton (`author_association` OWNER,
  MEMBER eller COLLABORATOR) med `gh api` till avvikelsefilen, ett issue
  per rad som JSON med `number`, `title`, `html_url` och `body`. Fälten och
  statusraden läses som mallen och [Bidra](01-BIDRA.md#avvikelser-i-källan)
  skriver dem. Sidan grupperar efter statusradens senaste steg: "Ska
  meddelas kommunen", "Väntar på kommunen", "Att undersöka", och "Utan
  läsbar status" när steget inte går att läsa. Avsnitten "Vad som skiljer
  sig" och "Belägg" renderas som dokumenten men utan bilder, som blir
  länkar, och utan mallens kommentarer.
- **Efter nattkörningen** byggs webbplatsen om när körningens PR mergas
  (se [Körning och incheckning](#körning-och-incheckning)).
- **Dokumenten** måste ha ett `organ` ur kommunfilen, en `typ` och en
  `kvalitet` ur tabellerna ovan. Annars stoppas bygget med filens namn,
  så att inget dokument utelämnas tyst ur tabellerna.

## Kalendern

Hur och varför står i
[ADR-0032](decisions/0032-kalendern-las-ur-besluten-och-skrivs-for-hand.md).
En kommun med en fil `kalender/<kommun>.csv` får sidan
`<kommun>/kalender.html` (K22), länkad från menyn (K39).

- **Filen** är CSV med radslut LF, UTF-8 utan BOM och komma som
  skiljetecken, och den första raden är rubrikerna. En rad per
  sammanträde, sorterad på datum och organ:

  | Kolumn    | Betyder                                                        |
  | --------- | -------------------------------------------------------------- |
  | `organ`   | Organets id i kommunfilen.                                     |
  | `datum`   | ÅÅÅÅ-MM-DD.                                                    |
  | `tid`     | Tiden, till exempel `17:00`, `14:00–18:00` eller `heldag`, eller tomt. |
  | `plats`   | Platsen som källan skriver den, eller tomt.                    |
  | `kalla`   | Ett dokument i poolen, som sökväg under `data/<kommun>/`, eller en adress som börjar med `https://`. |
  | `osakert` | Tomt, eller varför datumet är osäkert inläst.                  |

- **Källorna** läses av AI-agenten: för innevarande år organets mötessida,
  för kommande år organets senaste beslut om sammanträdesdagar, eller
  förslaget som beslutet antog när beslutet bara finns inskannat (OCR).
  Tidigare år, från 2024, är ett sammanträde per mapp i poolen, med
  protokollet som källa, eller kallelsen och märkt osäkert när
  protokollet saknas (K32,
  [ADR-0053](decisions/0053-tidigare-sammantraden-las-ur-poolens-mappar.md)).
  Ett inställt möte står inte med, och inte heller planeringsdagar. Ett
  datum märks osäkert när källan är svår att läsa, eller när den anger en
  veckodag, uttryckligen eller genom att märka undantagen, och datumet
  inte stämmer med den.
- **Inga personnamn** (AGENTS.md): en plats som bär en persons namn, som
  en skola, skrivs inte in.
- **Kontrollen** (`webbplats/kalender.py`) stoppar bygget med raden om
  rubrikerna inte är kolumnerna ovan, ett organ inte står i kommunfilen,
  ett datum inte är ÅÅÅÅ-MM-DD eller inte finns, ett organ har två
  sammanträden samma dag, källan inte är ett dokument i poolen
  (`<organ>/<år>/<datum>/<namn>.md`) eller ett datum på en lördag eller
  söndag inte är märkt osäkert. Rubrikraden, radnumret, antalet fält och
  dubbletterna prövas av stommen i `webbplats/radfil.py`, som kalendern
  delar med målen, uppföljningarna, spåren och projekten; resten av
  raden prövas i filens egen modul. En kalenderfil utan kommunfil stoppar
  också bygget.
- **Sidan** (`webbplats/kalendersida.py` och `kalendervyer.py`) börjar
  med en kort inledning och en hopfälld del, `<details>`, om kvaliteten
  (`webbplats/kalenderkvalitet.py`):
  antalet osäkra datum av alla i rubriken, hur datumen tas fram, en
  tabell med varje osäkert sammanträde, skälet och källan, och under
  rubriken Källor en tabell med en rad per organ och en kolumn per år,
  där varje cell länkar organets källor det året; sammanträden vars källa
  är ett dokument i deras egen mapp räknas, och antalet länkar till
  organets sida. Sedan kommer ett
  urval med en kryssruta per organ i kalendern, i kommunfilens ordning, och
  två vyer: en tabell per månad från den första till den sista, också
  månader utan sammanträden, med en ruta per sammanträde på sin dag, och en lista med en
  rad per sammanträde: datum, organ och tid. Rutan har organets id med
  versaler och tiden, och platsen som `title`. Rutan är aldrig bredare än
  sin cell, i månadsvyn som i listan, och ett id som inte ryms bryts inne
  i rutan (K122, `kalender.css`). Ett osäkert sammanträde har ett
  frågetecken i rutan och i listan ordet "osäkert", som länkar till
  tabellen över de osäkra och har skälet som `title`. Ett sammanträde med en
  egen sida ([Sammanträdets sida](#sammanträdets-sida), K56) har rutan
  och organets namn i listan som länk dit. Sidorna skrivs innan
  kalendern byggs, och kalendern länkar till
  `<organ>/<år>/<datum>.html` när den filen finns.
- **Färgerna** räknas fram: organen grupperas efter `hor_till`, varje
  grupp får en egen färgton jämnt fördelad runt färgcirkeln i kommunfilens
  ordning, och ett utskott en ljusare nyans av sin grupps ton.
- **Gruppmötena** (K49,
  [ADR-0072](decisions/0072-gruppmotena-raknas-fram-ur-kommunstyrelsens-datum.md))
  räknas fram när sidan byggs, ur kommunfilens `gruppmote` (`gruppmote.py`):
  ett den närmaste veckodagen före varje sammanträde i organet, från dagen
  sidan byggs. De står inte i kalenderfilen och har ingen källa. Rutan har
  prickad grå kant och texten "Gruppmöte" med tiden, urvalet och listan
  kallar dem partiernas gruppmöte inför organet, och en mening över
  urvalet säger att det är en vana hos partierna, inget beslutat
  sammanträde. De räknas inte under Kvalitet.
- **Skriptet** står i sidan. Det visar en månad i taget med knappar
  bakåt och framåt, med början på innevarande månad, döljer sammanträden
  före dagens datum i listan tills knappen "Visa tidigare sammanträden"
  trycks, och döljer organ som valts bort i båda
  vyerna. Följs länken till de osäkra fäller skriptet ut delen om
  kvaliteten. Utan skriptet visas alla månader och alla sammanträden.

## Mål och direktiv

Hur och varför står i
[ADR-0044](decisions/0044-namndens-mal-och-direktiv-las-ur-dokumenten-och-skrivs-for-hand.md)
och, för grupperna, protokollet, ikonerna och antalet (K27),
[ADR-0045](decisions/0045-omdopta-mal-grupperas-protokollet-gar-fore-och-status-blir-ikoner.md),
och för kommunfullmäktiges mål med fokusområden (K35)
[ADR-0056](decisions/0056-kommunfullmaktiges-mal-med-fokusomraden-och-farg.md).
En kommun med en fil `mal/<kommun>.csv` får en sida
`<kommun>/<organ>/mal-och-direktiv.html` för varje organ med rader i
filen (K26), länkad från organets sida.

- **Filen** har samma format som kalenderns: CSV med radslut LF, UTF-8
  utan BOM, komma som skiljetecken och rubrikerna på första raden. En rad
  per mål eller direktiv, år och källa, sorterad på organ, år, slag och
  källa:

  | Kolumn        | Betyder                                                    |
  | ------------- | ---------------------------------------------------------- |
  | `organ`       | Organets id i kommunfilen.                                 |
  | `ar`          | Året målet gäller: budgetåret, eller året som följs upp.   |
  | `slag`        | `nämndmål`, `kommunmål`, `regionmål` (en regions fullmäktigemål, ADR-0098), `fokusområde` eller `direktiv`. |
  | `rubrik`      | Målets rubrik ordagrant, utan numrering.                   |
  | `formulering` | Nämndens formulering ordagrant, eller tomt.                |
  | `status`      | Statusen ordagrant ur en uppföljning, eller tomt.          |
  | `uppfoljning` | Tomt för budgeten, annars `prognos` (delårsrapport), `utfall` (årsredovisning) eller `rapport` (annan rapport till nämnden). |
  | `bedomning`   | Tomt utan uppföljning, annars `uppnatt`, `delvis`, `ej` eller `ingen`: agentens läsning av statusen. |
  | `kalla`       | Sidan i poolen, `<organ>/<år>/<datum>/<namn>.md#sida-N`, eller sidorna, `#sida-N-M`. |
  | `grupp`       | Tomt, eller en rubrik i filen som målet följs under när det bytt rubrik. |
  | `tolkad`      | Tomt, eller `ja` när platsen i gruppen är en bedömning.    |
  | `huvudmal`    | Kommunmålets rubrik för ett fokusområde, annars tomt.      |

- **Källorna** läses av AI-agenten: nämndbudgetarna för målen och
  formuleringarna, delårsrapporterna och årsredovisningarna för statusen.
  Bara det nämnden själv beslutat står med, inte kommunfullmäktiges mål
  eller direktiv. Ett direktiv som beställer en redovisning, en
  utredning eller information står bland redovisningarna
  ([Redovisningar](#redovisningar), K42). Säger protokollet något annat än handlingarna till samma
  möte gäller protokollet, och bara protokollets rad står med. Rubrik,
  formulering och status ur samma rad står på
  källans sidor; fortsätter målet på nästa sida är källan båda sidorna,
  och står de längre isär blir det två rader. Kommunfullmäktiges
  uppföljningar bedömer fokusområdena med färg (grön, gul, röd), som inte
  följer med in i texten; AI-agenten läser färgen ur PDF:en på källans
  sida och skriver bedömningen utan status. Ett kommunmål har en status
  bara där källans samlade bedömning står sammanhängande i texten.
- **Kontrollen** (`webbplats/mal.py`) stoppar bygget med raden om
  rubrikerna inte är kolumnerna ovan, organet inte står i kommunfilen,
  året inte är fyra siffror, slaget är något annat, källan inte är en
  sida eller sidor som finns i ett av organets dokument i poolen,
  rubriken, formuleringen eller statusen inte står på sidorna, eller
  samma organ, slag och rubrik står två gånger med samma källa (den
  kontrollen och de följande står i `webbplats/malkontroll.py`; prövningen
  mot källans sidor, som spåren och uppföljningarna delar, står i
  `webbplats/kallprov.py`). Bygget stoppas också om uppföljningen eller
  bedömningen är okänd, en rad utan uppföljning har en bedömning eller
  status, en uppföljning saknar
  bedömning, `tolkad` är något annat än tomt eller `ja` i en grupp, samma
  rubrik har två olika grupper, två rubriker står i samma
  spår samma år i samma dokument (budgeten och uppföljningen får skriva
  samma mål olika), ett fokusområde saknar huvudmål eller en annan rad
  har ett, huvudmålet inte står på sidorna, en grupp inte är en rubrik i
  filen utan egen grupp, eller samma spår
  samma år står ur både protokollet och ett annat dokument från samma
  möte. Texten jämförs efter
  att radbrytningar och upprepade mellanslag gjorts till ett mellanslag,
  punkter (`-`, `•`, `*`) först i en rad strukits och Markdown-escapningen
  tagits bort. Sedan räknas inte blanksteg, `<br>`, avstavning över en
  radbrytning (`-<br>`), mjukt bindestreck, tankstreck, pilar och privata
  tecken ur symbolfonter, som står mitt i texten i årsredovisningens
  tabeller. Versalerna räknas, utom när källan sätter hela texten i
  versaler. En målfil utan kommunfil stoppar också
  bygget.
  När hela filen är läst stoppas bygget, med fokusområdet och organet i
  felet men utan rad, om ett huvudmål inte är ett kommunmål i ett
  kommunmåls spår, eller om ett fokusområdes spår har huvudmål i två
  kommunmåls spår (K91). Läsningen sätter sedan fokusområdets huvudmål
  till kommunmålets spår, så att `huvudmal` i minnet är spårets rubrik och
  inte alltid källans.
- **Samma rubrik** är samma organ, slag och rubrik utan hänsyn till
  versaler; rubriken visas som den först står. **Ett spår** är samma organ
  och grupp, eller rubrik när gruppen är tom, utan hänsyn till versaler.
- **Statusikonerna** (`webbplats/statusikon.py`) visar bedömningen:
  uppnått, delvis uppnått eller på väg, ej uppnått, eller ingen bedömning
  i källan. Ikonerna är SVG-figurer med olika form, källans formulering
  står i pekrutan, en prognos har en streckad ram, och stilen står i
  `webbplats/mall.css` så att andra sidor kan använda dem.
- **Sidan** (`webbplats/malsida.py`, K29,
  [ADR-0050](decisions/0050-malsidan-visas-som-tidslinje-och-malkort.md))
  börjar med en kort inledning och en hopfälld del om hur målen tagits
  fram. Åren är kommunens ([Åren på sidorna över
  tid](#åren-på-sidorna-över-tid)). Ett år fram till byggåret som varken
  har dokument från organet i poolen eller mål i filen är en lucka; ett
  år med mål ur ett senare dokument, som en årsredovisning, är ingen
  lucka, och ett år med dokument men utan mål står som "inga mål". Har
  poolen dokument från organet före det första året med mål säger sidan
  det. Sidan har sammandraget och urvalet överst och sedan tre
  perspektiv (K50,
  [ADR-0073](decisions/0073-malsidan-far-tre-perspektiv-att-valja-mellan.md)):
  - **Antalet per år** (`webbplats/malstatistik.py`): det senaste årets
    antal per slag som finns för organet, och uppföljningar och
    dragningar i nämnden, bredvid en linjegraf i SVG
    (`webbplats/malgraf.py`) med en linje per slag, skilda med streckning
    och punktform. Under dem står en hopfälld tabell med antal per slag,
    uppföljningsdokument i målfilen och spår med en bedömning, och, med en
    uppföljningsfil, uppföljningar och dragningar i protokollen
    ([Uppföljningar i nämnden](#uppföljningar-i-nämnden)). Varje spår
    räknas en gång per år. Ett år utan rader står som – och bryter
    linjen.
  - **Urvalet**: knappar för alla, de som gäller det senaste året,
    varje slag som finns och de som bytt rubrik. Det gäller i alla tre
    perspektiven.
  - **Väljaren**: knappar för Tidslinje, Ett år i taget och Målkort.
  - **Tidslinjen** (`webbplats/maltidslinje.py`): en teckenförklaring och
    en tabell med en rad per rubrik i varje spår, varje slag i sin
    grupp, spåren ordnade efter första år, slag och
    rubrik, och en kolumn per år. Ovanför åren står mandatperioderna
    (`webbplats/mandatperiod.py`): valet hålls vart fjärde år i alla
    kommuner, så en period är de fyra åren efter ett valår, räknat från
    2023. Varannan period är skuggad med en `<col>` per period.
    En lucka är streckad och har ordet "lucka" i kolumnens rubrik. Ett år
    med spåret är en del av ett band med årets status: ett utfall går före
    en rapport, en prognos och beslutet, och ett år utan uppföljning har
    en punkt. Ett spår som bytt rubrik har en rad per rubrik, i den ordning
    de först står, där varje rad efter den första är märkt som en ny rubrik
    (och tolkad där den är det), så att det syns vilken rubrik målet hade
    vilket år ([ADR-0051](decisions/0051-tidslinjen-visar-varje-rubrik-och-nya-formuleringar.md)).
    Ett år då ingen av rubrikens formuleringar står året innan med
    formulering har en markering med formuleringen i pekrutan; samma
    jämförelse som när bygget prövar källan, utan versaler. Ett slagbyte
    med samma rubrik ger ingen ny rad. Rubriken länkar till kortet. Med en
    uppföljningsfil står sist protokollens uppföljningar och dragningar om
    målen (`webbplats/malprotokoll.py`), en markering per paragraf, och
    ett streck för år utan protokoll med text. Ett spår som varit både nämndmål och direktiv står under sitt
    senaste slag, med det andra slaget vid de rubriker som hade det. Ett
    fokusområde står direkt under sitt kommunmål, indraget och märkt
    "Fokusområde:" för skärmläsare. Ett huvudmål kan vara en tidigare
  rubrik för kommunmålet, som en budget skrev den; fokusområdet står ändå
  under kommunmålets spår (K91, [ADR-0114](decisions/0114-fokusomraden-under-ett-omdopt-kommunmal.md)).
  - **Korten** (`webbplats/malkort.py`): ett kort per spår, de som gäller
    det senaste året först, sedan efter sista och första år. Kortet har
    slaget, åren, den senaste rubriken, de tidigare rubrikerna med ordet
    "tolkad" vid en tolkad rubrik, den senaste formuleringen, en remsa med
    ett fält per år (streckat för en lucka) och en hopfälld historik med
    varje rad, nyast först: år, rubrik, formulering, status som ikon och
    text för en uppföljning, och källan som länk till sidan i dokumentet.
    Ett spår med båda slagen har båda på kortet och slaget på varje rad.
    En bedömning utan status står som "enligt färgen i källan".
    Fokusområdenas kort står inuti sitt kommunmåls kort, som då tar hela
    bredden.
  - **Ett år i taget** (`webbplats/malar.py`, korten i
    `webbplats/malarskort.py`): en knapp per år och ett
    avsnitt per år, nyast först. Avsnittet har årets antal (samma ruta som
    sammandragets), ett kort per spår med årets rubrik, formulering,
    status och källa, märkt "nytt" när spåret inte står året innan, en
    lista med spåren som stod året innan men inte i år, och protokollens
    uppföljningar och dragningar det året med länk till paragrafens sida
    (`webbplats/malprotokoll.py`).
    Fokusområdena står i sitt kommunmåls kort, och för sig ett år då
    kommunmålet saknas. En lucka och ett år utan mål
    sägs med ord, efter en lucka jämförs inte med året innan, och ett år
    utan protokoll med text säger det. Ett år med dokument men utan mål
    har också protokollen.
  Det tidslinjen, korten och Ett år i taget delar står i
  `webbplats/malspar.py`: underlaget som sidan räknas ur (spåren, åren,
  luckorna och protokollen), årets status, spårets rubrik och slag och
  radens data-attribut för urvalet.
  Sidans löptexter står i `webbplats/maltexter.py` och stilen i
  `webbplats/mal.css`.
- **Skripten** står i sidan. `webbplats/mal.js` visar urvalet och
  döljer det som inte valts, i alla perspektiv, och öppnar historiken på
  kortet när ett mål väljs i tidslinjen. Ett kommunmåls kort visas när ett
  av dess fokusområden visas. `webbplats/perspektiv.js` visar ett
  perspektiv i taget, tidslinjen när adressen inte säger något, och i Ett
  år i taget ett år, det senaste när adressen inte säger något. Valet står
  i frågesträngen (`?vy=tidslinje`, `?vy=ar&ar=2025`, `?vy=kort`) och läggs
  i webbläsarens historik, och en adress med `#mal-N` visar målkorten.
  Utan skripten visas allt och väljarna är dolda.

### Uppföljningar i nämnden

Hur och varför står i
[ADR-0046](decisions/0046-uppfoljningar-i-namnden-las-ur-protokollen-och-skrivs-for-hand.md).
En kommun med en fil `uppfoljningar/<kommun>.csv` får två kolumner till i
tabellen över antal per år på målsidan (K28). Filen är en CSV som
målfilen, med en rad per paragraf i ett protokoll:

| Kolumn     | Betyder                                                             |
| ---------- | ------------------------------------------------------------------- |
| `organ`    | Organets id i kommunfilen.                                          |
| `datum`    | Mötets datum, `ÅÅÅÅ-MM-DD`.                                         |
| `paragraf` | Paragrafens nummer.                                                 |
| `slag`     | `uppföljning` (en uppföljning nämnden godkänner eller tar emot) eller `dragning` (information om målen som nämnden noterar). |
| `rubrik`   | Paragrafens rubrik ordagrant.                                       |
| `kalla`    | Sidan i mötets protokoll i poolen, som i målfilen.                  |

- **Bara det som rör målen** står med: årsredovisningen, delårsrapporten
  och uppföljningen per april, och dragningar om måluppföljning, måldag,
  budgetarbete, genomförandeplan eller ett visst mål. Uppföljningar av
  verksamheten som inte gäller målen står inte med.
- **Kontrollen** (`webbplats/uppfoljningar.py`) stoppar bygget med raden
  om rubrikerna inte är kolumnerna ovan, organet inte står i kommunfilen,
  datumet inte är ett datum, paragrafen inte är ett nummer, slaget är
  något annat, källan inte är en sida i mötets protokoll i poolen,
  rubriken inte står på sidan, eller samma paragraf står två gånger. En
  fil utan kommunfil stoppar också bygget.
- **Räkningen** (`webbplats/malstatistik.py`) går på mötets år, för
  tabellens år, alltså kommunens. Ett år utan protokoll
  med text från organet i poolen (inte `ej-hamtad` eller
  `ej-konverterad`) står som –; åren med protokoll läses i
  `webbplats/malsida.py`.

## Lokalbehov

Hur och varför står i
[ADR-0057](decisions/0057-lokalbehoven-foljs-steg-for-steg-ur-alla-organs-dokument.md).
En kommun med en fil `lokalbehov/<kommun>.csv` får en sida
`<kommun>/<organ>/lokalbehov.html` för varje organ med rader i filen
(K36), länkad från organets sida bredvid målsidan.

- **Filen** har samma format som målfilen: CSV med radslut LF, UTF-8 utan
  BOM och rubrikerna på första raden. En rad per steg och källa, i
  behovens och årens ordning:

  | Kolumn   | Betyder                                                         |
  | -------- | --------------------------------------------------------------- |
  | `organ`  | Organet som äger behovet, med id ur kommunfilen.                |
  | `behov`  | Behovets namn på sidan, detsamma i alla steg.                   |
  | `ar`     | Året beslutet eller rapporten kom: för en budget beslutsåret, inte budgetåret. |
  | `fas`    | `lokalbehov`, `prioritet`, `lokalplan`, `klar`, `startbeslut`, `pagar` eller `utfort`. |
  | `varde`  | Prioriteten (en siffra eller källans ord, krävs), lokalplanens löpnummer (krävs), åren lokalen ska vara klar enligt lokalplanen (krävs, `2027` eller `2026, 2029`), eller tomt eller ett kort värde. Står på källans sidor; ett värde med flera delar åtskilda av komma prövas del för del. |
  | `text`   | Källans ord, ordagrant, som visar steget.                       |
  | `kalla`  | Sidan i poolen, `<organ>/<år>/<datum>/<namn>.md#sida-N` eller `#sida-N-M`, ur vilket organs dokument som helst. |
  | `tolkad` | Tomt, eller `ja` när kopplingen till behovet är agentens bedömning. |

- **Källorna** läses av AI-agenten. Nämndens lokalbehov och prioriteringar
  står i nämndens protokoll och handlingar, lokalplanen i
  kommunfullmäktiges budget, året lokalen ska vara klar i samma tabell
  (K120, ADR-0143: kolumnen läses ur PDF:en, eftersom markeringen saknar
  kolumn i poolens text), startbeslutet i kommunstyrelsens protokoll och
  att något är på gång eller utfört i nämndens egna rapporter eller
  servicenämndens redovisning. Var de finns i en kommun står i
  `docs/kallor/<kommun>.md`.
- **Kontrollen** (`webbplats/spar.py`) stoppar bygget med raden
  enligt K36. Texten och värdet prövas mot källans sidor som målfilens
  (`kallprov.provbar`), med källans organ i stället för behovets.
- **Ett förslag är inget beslut.** Nämndens lokalbehov och prioriteringar
  tas ur protokollet, eller ur handlingarna när protokollet visar att
  förslaget bifölls, som för målen (ADR-0045). När projektägaren vet att
  nämnden beslutat enligt förslaget innan protokollet finns i poolen, står
  steget med handlingarna som källa, och källan byts mot protokollet när
  det kommer.
- **Sidan** (`webbplats/sparsida.py`, `sparsak.py`, `sparsammandrag.py`,
  `sparkort.py`, `sparikon.py`)
  följer målsidan: en hopfälld del om metoden, antalet behov
  som nått varje fas, ett urval, en tidslinje med en rad per behov och en
  kolumn per år, med mandatperioderna ovanför, och ett kort per behov med
  remsa och historik. Varje fas har en egen form; en prioritet bär sin
  siffra eller första bokstaven i källans ord. Stilen är `mal.css` och
  `spar.css`, och skriptet är målsidans `mal.js`, som läser `data-slag`:
  faserna behovet nått och `senaste` när det står i nämndens senaste
  lokalbehov.
- **Delat med initiativärendena** (ADR-0058): läsningen, kontrollen och
  sidan är gemensamma för spår över tid. Det som skiljer lokalbehoven
  från [initiativärendena](#initiativärenden) – kolumnens namn, faserna
  med ikoner, värdenas form och sidans text – står i slagets egen fil,
  `webbplats/lokalbehovsslag.py` och `webbplats/initiativslag.py`, och
  listan över alla slag i `slagen.py`.

## Lokalbehoven för hela kommunen

Hur och varför står i
[ADR-0140](decisions/0140-lokalbehoven-for-hela-kommunen.md).
En kommun med rader i `lokalbehov/<kommun>.csv` får också en sida
`<kommun>/kommunen/lokalbehov.html` med alla organs behov (K117). Den
ligger en katalog ner, som organens sidor, så att länkarna till källorna
är desamma. Kommunens sida har en rad *Hela kommunen* sist i tabellen,
och varje nämnds lokalbehovssida länkar hit. Menyn ändras inte.

- **Behoven** (`webbplats/lokalbehov_kommunen.py`) är nämndsidans
  (`sparsida.py`, `sparkort.py`): organ för organ i kommunfilens ordning,
  med organets namn på raden och kortet (`Sak.organnamn` i `sparsak.py`).
  Urvalet har faserna, ett val per organ (`organ-<id>`) och
  `senaste`, som varje organ räknar från sitt eget senaste lokalbehov.
  Sammandraget räknar behoven per fas och per organ.
- **Budgeten** står i `lokalbudget/<kommun>.csv`, med samma format som
  målfilen. En rad per post och planår:

  | Kolumn   | Betyder                                                         |
  | -------- | --------------------------------------------------------------- |
  | `post`   | Postens namn, som det står på källans sida, till exempel `Investeringsbudget`. |
  | `planar` | Året beloppet gäller, fyra siffror, som det står på källans sida. |
  | `mnkr`   | Beloppet i miljoner kronor som källan skriver det, till exempel `1 098` eller `51,3`. |
  | `kalla`  | Sidan i poolen, `<organ>/<år>/<datum>/<namn>.md#sida-N`. Budgetens år är källans datum. |
  | `tolkad` | Tomt, eller `ja` när beloppets planår är agentens läsning av en tabell som inte gick ihop i konverteringen. |

- **Kontrollen** (`webbplats/lokalbudget.py`) stoppar bygget med raden
  enligt K117. Posten och planåret prövas mot källans sidor som spårens
  texter (`kallprov.provbar`), och beloppet som ett eget tal i sidornas
  text med mellanrummen kvar. Att beloppet står i postens rad och
  planårets kolumn prövas inte. Samma post och planår får stå en gång per
  sammanträde.
- **Tabellen** (`webbplats/lokalbudgetsida.py`) står överst: en per post,
  med en rad per budget, den senaste först, och en kolumn per planår i
  alla poster. Ett belopp länkar till källans sida.
- **Året lokalen ska vara klar** (`webbplats/klartabell.py`, K120) står
  under budgeten: en rad per behov med steget `klar` och en kolumn per
  budget, varje år länkat till källans sida och märkt
  när det är tolkat.

## Initiativärenden

Hur och varför står i
[ADR-0058](decisions/0058-initiativarenden-foljs-som-lokalbehoven.md).
En kommun med en fil `initiativ/<kommun>.csv` får en sida
`<kommun>/<organ>/initiativ.html` för varje organ med rader i filen
(K37), länkad från organets sida bredvid lokalbehoven under fliken
"Initiativ och motioner", eftersom fullmäktiges motioner följs på samma
sida som nämndernas initiativärenden. Filen, kontrollen
och sidan är lokalbehovens ([Lokalbehov](#lokalbehov)), med de här
skillnaderna:

- **Kolumnen** `arende` i stället för `behov`: initiativärendets namn på
  sidan, detsamma i alla steg.
- **Faserna** är `vackt`, `beredning` (remitterat, bordlagt eller
  återremitterat), `bifall`, `avslag`, `besvarat`, `uppfoljning`
  (återrapport, information eller ett annat organs beslut efter
  nämndens) och `genomfort`. En nämnd som både avslår och ger ett eget
  uppdrag i samma beslut står som `avslag`; uppdraget syns i texten.
- **Året** är året steget togs enligt källan, också när källan är
  senare, som ett initiativ som väcktes i december och behandlades i
  januari.
- **Avsändaren** är värdet i steget `vackt` och krävs: partiets
  förkortning eller `Alliansen`, också när källan skriver ut namnet
  ("Sverigedemokraterna", "allianspartierna"), annars källans ord
  (till exempel fyra partier uppräknade med partinamn). En förkortning står på
  källans sida när den står inom parentes, som `(S)`, eller när partiets
  namn står där, och `Alliansen` också när minst tre av `(M)`, `(L)`,
  `(C)` och `(KD)` står där (`webbplats/partier.py`). `Partilös` står där
  som `(-)`, och flera förkortningar skilda med komma, som `KB, Partilös`
  för en motion från två ledamöter, när var och en står där; en sådan
  kombination är en egen avsändare på sidan. Andra avsändare prövas som
  andra värden. Så räknas varje parti en gång på sidan. Ledamöternas namn står inte i filen;
  de står i källan ett klick bort.
- **Ordningen** inom ett år är den första fasen först och sedan
  källornas datum, så att en återrapport står före ett senare beslut
  samma år. Det gäller också lokalbehoven.
- **Ett beslut** tas ur protokollet; ur handlingarna bara när protokollet
  inte finns i poolen än, och källan byts när det kommer, som för
  lokalbehoven.
- **Sidan** visar avsändaren bredvid ärendets namn och på kortet,
  räknar ärendena per fas och per avsändare och har ett urval per
  avsändare. I `data-slag` står avsändaren som `av-<avsändaren>`, med
  små bokstäver och bindestreck.

## Handlingsplaner

Hur och varför står i
[ADR-0059](decisions/0059-handlingsplanerna-foljs-som-initiativen.md).
En kommun med en fil `handlingsplaner/<kommun>.csv` får en sida
`<kommun>/<organ>/handlingsplaner.html` för varje organ med rader i
filen (K38), länkad från organets sida bredvid initiativärendena.
Filen, kontrollen och sidan är initiativärendenas
([Initiativärenden](#initiativärenden)), med de här skillnaderna:

- **Kolumnen** `plan`: planens namn på sidan, detsamma i alla steg.
- **Vilka planer:** en plan står med när den har ett eget steg i
  organets protokoll eller handlingar – ett uppdrag, ett beslut, ett
  yttrande, en återrapport eller en uppföljning. Organets egna planer
  står med, och kommunens planer där organet har ett eget steg. Planer
  som bara nämns, den interna kontrollplanen och planer för enskilda
  elever står inte med.
- **Slaget** står i `webbplats/handlingsplansslag.py`.
- **Faserna** är `uppdrag` (ett förslag, en motion, ett uppdrag eller ett
  arbete som pågår), `yttrande` (organet yttrar sig över planen eller en
  motion om den), `plan` (sidan där själva planen står), `antagen`
  (beslutad, godkänd eller framtagen), `uppfoljning` och `revidering`.
  Ett steg som återkommer i ett senare dokument, som en årsredovisning
  efter delårsrapporten, är `uppfoljning`. På fullmäktiges sida är
  `uppdrag` nämnden som tog fram förslaget och `yttrande` en annan nämnd
  som yttrade sig till fullmäktige.
- **Värdet** är frivilligt. I `antagen` säger det vem som antog planen
  när källan säger det. I `uppdrag` är det avsändaren när planen kommer ur
  en motion eller ett initiativ, med partiets förkortning; en plan utan
  avsändare får ingen. Sidan räknar och väljer per avsändare som för
  initiativärendena.
- **Kortet** länkar till själva planen, källan i steget `plan`, när den
  finns i poolen. Historiken med källorna står hopfälld under "Läs mer",
  på alla sidor om spår över tid.

## Redovisningar

Hur och varför står i
[ADR-0065](decisions/0065-redovisningarna-foljs-som-handlingsplanerna.md).
En kommun med en fil `redovisningar/<kommun>.csv` får en sida
`<kommun>/<organ>/redovisningar.html` för varje organ med rader i filen
(K42). Filen, kontrollen och sidan är handlingsplanernas
([Handlingsplaner](#handlingsplaner)), med de här skillnaderna:

- **Kolumnen** `redovisning`: redovisningens namn på sidan, detsamma i
  alla steg. För en beställd redovisning är det direktivets rubrik.
- **Vilka redovisningar:** ett direktiv i nämndbudgeten vars rubrik i
  källan börjar med "Redovisning", "Utredning" eller "Information", och
  redovisningar som återkommer år efter år enligt lag eller nämndens
  årshjul, som patientsäkerhetsberättelsen, tillsynen och
  dataskyddsrapporten. Ett sådant direktiv står här och inte i
  `mal/<kommun>.csv`. Uppföljningarna av målen står i
  `uppfoljningar/<kommun>.csv`, och förvaltningens stående information
  och revisionens rapporter står inte med. Fullmäktiges redovisningar är
  de återkommande rapporterna nämnderna lämnar till fullmäktige och
  återrapporterna av fullmäktiges uppdrag.
- **Slaget** står i `webbplats/redovisningsslag.py`.
- **Faserna** är `direktiv` (direktivet står i nämndbudgeten, eller i
  delårsrapporten eller årsredovisningen som listar budgetens direktiv,
  eller fullmäktiges uppdrag),
  `redovisad` (paragrafen i protokollet där redovisningen kommer
  tillbaka till nämnden eller fullmäktige) och `aterkommande` (paragrafen med en
  återkommande redovisning).
- **Året** är budgetåret i `direktiv` och mötets år i de andra faserna,
  också när redovisningen gäller året före. Fullmäktiges uppdrag har
  mötets år.
- **Värdet** används inte.
- **Tolkad:** ett steg `redovisad` har `tolkad` satt till `ja` när
  paragrafen inte själv säger att den svarar på direktivet och
  rubrikerna skiljer sig.

## Detaljplaner

Hur och varför står i
[ADR-0067](decisions/0067-detaljplanerna-foljs-som-redovisningarna.md).
En kommun med en fil `detaljplaner/<kommun>.csv` får en sida
`<kommun>/<organ>/detaljplaner.html` för varje organ med rader i filen
(K44). Organet är nämnden som tar fram planerna. Filen, kontrollen och
sidan är redovisningarnas ([Redovisningar](#redovisningar)), med de här
skillnaderna:

- **Kolumnen** `detaljplan`: planens namn på sidan, med vad den gäller
  och fastighetsbeteckningen, detsamma i alla steg.
- **Vilka steg:** ett beslut i nämndens, arbetsutskottets,
  kommunstyrelsens eller fullmäktiges protokoll, och ordförandens
  brådskande beslut när de anmäls till nämnden. Från kommunstyrelsen
  räknas planbeskeden och projektbeställningarna som lämnar över planen
  till nämnden, inte avtalen. Arbetsutskottets förslag till nämnden,
  informationen, avstämningarna och beslut som inte är ett av stegen
  (som att utöka planområdet) står inte med, och ett planbesked bara
  när det blev en plan i filen.
- **Slaget** står i `webbplats/detaljplansslag.py`.
- **Faserna** är `planbesked`, `uppdrag` (planuppdraget från nämnden
  eller arbetsutskottet, eller kommunstyrelsens projektbeställning som
  lämnar över planen), `samrad`, `granskning`, `godkannande` (nämnden
  godkänner planen för antagande i fullmäktige), `antagande`,
  `overklagande` (ett yttrande eller beslut om ett överklagande) och
  `avslutad` (planuppdraget avslutas).
- **Värdet** används inte.
- **Tolkad:** ett steg har `tolkad` satt till `ja` när källan kallar
  planen något annat och inte själv säger att det är samma plan.

## Projekten

Hur och varför står i
[ADR-0069](decisions/0069-projekten-kopplas-till-detaljplanerna-i-en-fil-skriven-for-hand.md).
En kommun med en fil `projekt/<kommun>.csv` kopplar sina detaljplaner
([Detaljplaner](#detaljplaner)) till projekten på kommunens lista med
projekt ([Projektsidorna](#projektsidorna)), en rad per plan (K46):

```csv
organ,detaljplan,projekt,tolkad
bygg-projekt,Bostäder inom Må 3:15,bostader-i-fjaras,
```

- `organ` är organet projektens dokument står under. Kommunfilens
  `[kalla.projekt]` ger listans adress, och projektsidan är listans adress,
  ett snedstreck och `projekt`.
- `detaljplan` är planens namn som det står i
  `detaljplaner/<kommun>.csv`.
- `projekt` är projektsidans adress efter listans: en del, eller två för
  en sida under ett annat projekt
  (`kungsbacka-arena/detaljplan-for-kungsbacka-arena`).
- `tolkad` är `ja` när planen och projektet inte gäller samma fastighet,
  eller projektet är ett planprogram. Samma fastighet, också ett
  kvartersnamn, på projektsidan och i planens namn är en direkt koppling.

Projektets dokument är organets dokument vars namn börjar med
`namn_av` av projektets sista del och ett bindestreck, utom de som börjar
med ett längre projekt i filen. Planens kort får länken och, hopfällda,
dokumenten med källans filnamn som titel och datumet. Bygget stoppas när
en rad inte går ihop med kommunfilen eller detaljplanerna; ett projekt
utan dokument i poolen stoppar det inte.

## Granskningar

Hur och varför står i
[ADR-0066](decisions/0066-revisionens-granskningar-foljs-per-namnd.md).
En kommun med en fil `granskningar/<kommun>.csv` får en sida
`<kommun>/<organ>/granskningar.html` för varje organ med rader i filen
(K43). Organet är det granskade: nämnden, eller kommunstyrelsen för en
granskning av hela kommunen, som dessutom står under varje nämnd som
svarar själv. Filen,
kontrollen och sidan är redovisningarnas ([Redovisningar](#redovisningar)),
med de här skillnaderna:

- **Kolumnen** `granskning`: granskningens namn på sidan, detsamma i
  alla steg och för alla organ som har den.
- **Faserna** är `projektplan` (revisionen beslutar projektplanen),
  `rapport` (revisionen antar eller godkänner granskningen; inte när
  den bara noterar informationen),
  `bedomning` (revisorernas sammanfattande bedömning, i rapporten eller
  återgiven i ärendet om svaret),
  `svar` (nämndens svar, yttrande eller beslut om åtgärder; inte
  information som nämnden bara noterar),
  `fullmaktige` (revisionen informerar fullmäktige om granskningen) och
  `uppfoljning` (den uppföljande granskningen eller nämndens svar på
  den).
- **Värdet** används bara i `bedomning`, och är ett av revisorernas ord:
  `inte`, `inte fullt ut`, `delvis`, `i stort`, `i huvudsak` eller
  `i allt väsentligt`. Ordet står på källans sida, och testet för
  Kungsbackas fil prövar att det också står i stegets text.
- **Återkommande granskningar** – årsbokslutet, delårsrapporten, den
  löpande och den grundläggande granskningen – är en rad med ett steg
  per år.
- **Tolkad:** ett steg har `tolkad` satt till `ja` när källan inte själv
  säger att det gäller granskningen.
- **Formerna** som faserna ritas med delas av alla slag och står i
  `sparformer.py`. Slaget står i `granskningsslag.py` och listas i
  `slagen.py` med de andra.

## Lokaler, remisser och överenskommelser

Hur och varför står i
[ADR-0085](decisions/0085-lokaler-remisser-och-overenskommelser-som-spar.md)
(K59). Tre slag av spår över tid som Kungsbackas sidor inte använder men
en region behöver. En kommun med en fil `<slag>/<kommun>.csv` får en sida
`<kommun>/<organ>/<slag>.html` för varje organ med rader i filen. Filen,
kontrollen och sidan är redovisningarnas ([Redovisningar](#redovisningar)),
utan värden, med de här kolumnerna och faserna:

- **`investeringar`**, kolumnen `investering`, rubriken "Lokaler och
  investeringar": `behov` (behov, förslag eller avsiktsförklaring),
  `beslut` (beslut om lokal, hyresavtal eller investering), `pagar`,
  `utfort` och `avbruten`. Lokalbehoven ([Lokalbehov](#lokalbehov)) följer en kommuns
  lokalplan med löpnummer och prioritet; det här slaget följer organets
  egna beslut. Slaget står i `investeringsslag.py`.
- **`remisser`**, kolumnen `remiss`, rubriken "Remisser och yttranden":
  `remiss` (remissen eller begäran om yttrande), `yttrande` (organets
  svar) och `beslut` (svaret eller beslutet i sista instans). Motioner står
  bland initiativärendena och revisionsrapporter bland granskningarna.
  Slaget står i `remissslag.py`.
- **`overenskommelser`**, kolumnen `overenskommelse`, rubriken
  "Överenskommelser och vårdval": `forslag`, `beslut`, `revidering`,
  `uppfoljning` och `uppsagd`. Fullmäktiges och styrelsens beslut står med
  när de finns bland organets handlingar. Hyresavtal står bland
  investeringarna.
  Slaget står i `overenskommelseslag.py`.
- **Listan** över alla slag, i flikarnas och kolumnernas ordning, står i
  `slagen.py`. Kommunens översikt har bara kolumner för de sidor över tid
  som något organ har, mål och direktiv inräknade, så att en kommun inte får tomma kolumner för en annans slag.

## Interpellationer

Hur och varför står i
[ADR-0142](decisions/0142-motioner-och-interpellationer-att-folja.md)
(K119). En kommun med en fil `interpellationer/<kommun>.csv` får en sida
`<kommun>/<organ>/interpellationer.html` för varje organ med rader i
filen. Filen, kontrollen och sidan är initiativärendenas
([Initiativärenden](#initiativärenden)), med de här skillnaderna:

- **Kolumnen** `interpellation`: interpellationens ämne, det som står
  efter "om" i rubriken, detsamma i alla steg. Två interpellationer med
  samma ämne skiljs med diarienumret, som `(KS-2026-00355)`, eftersom
  samma ämne kan ställas flera gånger samma år.
- **Faserna** är `anmald` (anmälan står i paragrafens rubrik),
  `bordlagd` (debatten skjuts till nästa sammanträde), `besvarad`
  (debatten förklaras avslutad) och `avskriven`.
- **Avsändaren** är värdet i varje steg: partiet som står inom
  parentes efter ledamotens namn i paragrafen, eller `Partilös` för
  `(-)`. Värdet krävs i alla faser (K121), så att en interpellation som
  anmäldes under en samlad punkt för nya motioner och interpellationer,
  och därför saknar eget steg `anmald`, ändå har en avsändare.
- **Texten** är ämnet som det står i paragrafens rubrik, utan
  ledamotens namn.
- Slaget står i `interpellationsslag.py`.

## Frågor

Hur och varför står i
[ADR-0144](decisions/0144-fragor-och-kortens-lank-till-punkten.md)
(K121). Frågorna till fullmäktige följs som interpellationerna
([Interpellationer](#interpellationer)), i filen `fragor/<kommun>.csv`
och på sidan `<kommun>/<organ>/fragor.html`, med de här skillnaderna:

- **Kolumnen** `fraga`: frågans ämne, det som står efter "om" i
  paragrafens rubrik.
- **Faserna** är `anmald`, `bordlagd` och `besvarad`; en fråga avskrivs
  inte. En paragraf "Anmälan och svar på fråga" ger två steg med samma
  källa, `anmald` och `besvarad`.
- **Avslutande** är bara `besvarad`.
- Slaget står i `fragorslag.py` och lånar interpellationernas faser och
  krav på avsändare.

## Att följa

Hur och varför står i
[ADR-0142](decisions/0142-motioner-och-interpellationer-att-folja.md)
(K119). Organets sida har överst, efter flikarna, en ruta per slag vars
`avslutande` faser är satta (`spar.Slag`): initiativen (`bifall`,
`avslag`, `besvarat`, `uppfoljning`, `genomfort`; ett beslut som följs upp
är avgjort), interpellationerna (`besvarad`, `avskriven`) och frågorna
(`besvarad`).
Sakerna är organets, i slagets sidas ordning, så att raden länkar till
kortet med samma nummer (`#sak-N`).

- **Ny** är en sak vars enda fas är slagets första.
- **Avslutad** är en sak med en avslutande fas, också om den följts upp
  efteråt.
- **Pågående** är resten.
- **Datumet och fasen** är det senaste stegets, i sidans ordning. Datumet
  är källans sammanträde, ur katalogen (`<organ>/<år>/<datum>/…`,
  ADR-0003), eller stegets år när källan är ett senare dokument.
- De avslutade visas fem i taget; antalet i rubriken är alla.
- **De nya och pågående** visas bara när deras senaste steg är högst ett
  år äldre än det senaste steget bland organets saker av slaget; de äldre
  räknas i en rad under listan. Gränsen räknas ur poolen, inte ur dagens
  datum, så att sidan blir densamma vid varje bygge av samma pool.

Rutan sätts ihop i `att_folja.py` med stilen `folja.css`.

## Åren på sidorna över tid

Hur och varför står i
[ADR-0086](decisions/0086-alla-sidor-over-tid-visar-samma-ar.md) (K60).
Sidorna om mål och direktiv och om spåren över tid har en kolumn per år
i tidslinjen, en per år i korten och, på målsidan, en per år i grafen,
tabellen och Ett år i taget. Åren är desamma för alla organ och sidor i
en kommun, så att de går att jämföra.

- **Spannet** (`arspann.py`) börjar med det tidigaste av poolens första
  år, alltså den äldsta årskatalogen under `data/<kommun>/<organ>/`, och
  de år som någon rad i kommunens mål-, uppföljnings- och spårfiler har.
  Det slutar med det senaste av året då webbplatsen byggs och radernas
  år, så att en budget för nästa år syns.
- **Ett år utan rader** är en tom kolumn. På målsidan är ett år fram
  till byggåret utan både dokument från organet och mål en lucka i
  poolen; ett år efter byggåret är det inte.
- **Målens senaste år**, inte spannets, gäller för rutan bredvid grafen,
  för urvalet "Gäller" (kortens `data-sista` jämförs med urvalets i
  skriptet) och för förvalet i Ett år i taget (`data-forval`). Ett år i
  taget jämför inte målens första år med året innan.
- **Bygget** räknar spannet en gång per kommun och lägger det i
  kommunens underlag (`Kommununderlag.aren`); målsidan och spårsidornas
  `Vy` tar det därifrån.

## Inspelningarna

Hur och varför står i
[ADR-0147](decisions/0147-inspelningarna-lankas-fran-sammantradets-sida.md)
(K123). En kommun med en fil `inspelningar/<kommun>.csv` får en länk till
inspelningen på sammanträdets sida ([Sammanträdets sida](#sammanträdets-sida)).

- **Filen** är CSV som kalenderns, en rad per inspelning, sorterad på
  datum och organ:

  | Kolumn      | Betyder                                                      |
  | ----------- | ------------------------------------------------------------ |
  | `organ`     | Organets id i kommunfilen.                                   |
  | `datum`     | Sammanträdets datum, ÅÅÅÅ-MM-DD, samma som mappen i poolen. Ett sammanträde med löpnummer, mappen `<datum>-<lopnr>`, kan inte få en rad. |
  | `plattform` | `youtube` eller `mediaflow`.                                 |
  | `adress`    | Inspelningen, som källan länkar den.                         |
  | `langd`     | Sändningens längd i hela sekunder, som plattformen anger den, eller tomt. |
  | `textning`  | Textningen hos plattformen, eller tomt.                      |
  | `kalla`     | Sidan där kommunen listar inspelningen.                      |

- **Källorna** läses av AI-agenten för hand. Mediaflows spelare har
  längden (`duration`, strömmen och inte mötet) och textningen
  (`subtitles`) i `https://m.mediaflow.com/json/<id>`. YouTube läses inte:
  `robots.txt` stänger textningen och spelarens data, och villkoren
  tillåter inte automatisk hämtning. En sändning som inte ägt rum skrivs
  inte in.
- **Kontrollen** (`webbplats/inspelningar.py`) stoppar bygget med raden
  om rubrikerna inte är kolumnerna ovan, ett organ inte står i
  kommunfilen, ett datum inte är ÅÅÅÅ-MM-DD eller inte finns, poolen
  saknar mappen `<organ>/<år>/<datum>/`, plattformen är okänd, adressen,
  textningen eller källan inte börjar med `https://`, längden inte är ett
  heltal eller ett sammanträde har två rader. Stommen är `radfil.py`, som
  för kalendern, och datumet prövas av `radfil.datum`, som kalenderns. En fil utan kommunfil stoppar också bygget.
- **Sidan** (`webbplats/inspelningsavsnitt.py`): sammanträdets sida har
  efter dokumenten rubriken Inspelningen med länken "Inspelningen på" och
  plattformens namn, längden i timmar och minuter (bara minuter under en
  timme), länken till textningen och källan. Ett sammanträde utan rad har
  inget avsnitt, eftersom de flesta organ inte sänds. En rad för ett
  sammanträde utan egen sida syns inte.
- **llms.txt** länkar filen bland filerna som skrivs för hand.

## Textningarna

Hur och varför står i
[ADR-0148](decisions/0148-textningen-lagras-som-markdown.md) (K124).
En rad i `inspelningar/<kommun>.csv` med en textning
([Inspelningarna](#inspelningarna)) kan bli en textfil i datarepot.

- **Kommandot** `python -m kommunhandlingar.textning <kommunfil>` körs för
  hand när en rad fått en textning eller en ny adress. Det
  läser inspelningsfilen med samma kontroll som bygget, hämtar varje
  textning med klienten och `hamtning.toml` (robots.txt, User-Agent,
  intervall) och skriver
  `textningar/<kommun>/<organ>/<år>/<datum>.md`. Filen skrivs inte om när
  adressen och sha256 är desamma, så `hamtad` står kvar. En rad som inte
  går att hämta stoppar körningen, och raderna efter den väntar till nästa.
- **Versionen.** Mediaflows adress slutar med textningens löpnummer
  (`m.mediaflow.com/vtt/<id>/<löpnummer>`), och en ny version får en ny
  adress i spelarens `subtitles`. Den upptäcks när raden läses om för
  hand, som inspelningsfilen redan gör efter varje sammanträde.
- **Front matter**, ett fält per rad som dokumentens:

  | Fält         | Betyder                                                   |
  | ------------ | --------------------------------------------------------- |
  | `kommun`     | Kommunens id.                                             |
  | `organ`      | Organets id i kommunfilen.                                |
  | `datum`      | Sammanträdets datum, ÅÅÅÅ-MM-DD.                          |
  | `inspelning` | Inspelningen, radens `adress`.                            |
  | `kalla_url`  | Textningen, radens `textning`.                            |
  | `sha256`     | Den avkodade textningens sha256 som UTF-8.                |
  | `bytes`      | Den avkodade textningens storlek i byte som UTF-8.        |
  | `hamtad`     | Tiden för hämtningen.                                     |
  | `pipeline`   | Poolens version.                                          |
  | `repliker`   | Antalet repliker i textningen.                            |

- **Texten** har rubriken `# <organets namn> <datum>, textningen` och
  sedan en replik per stycke: `**TT:MM:SS** text` (en tom replik bara
  tiden), med tiden i
  inspelningen då repliken börjar, avrundad nedåt till hela sekunder.
  En replik på flera rader blir en rad. Texten escapas som PDF:ernas
  (ADR-0021) och maskas som poolen ([Personuppgifter](#personuppgifter));
  namn står kvar.
- **Summan och storleken** räknas på texten som klienten avkodat, åter
  som UTF-8. För Mediaflows textning, UTF-8 utan BOM, är de källans.
- **Namn** står kvar, som i poolen: textningen återger källan, och
  `textningar/` är undantagen från regeln om personnamn i AGENTS.md.
- **WebVTT** (`vtt.py`): en BOM först tas bort, och bara block med en tidsrad (`start --> slut`) är
  repliker; huvudet och anteckningar hoppas över. En fil som inte börjar
  med `WEBVTT` stoppar kommandot med adressen.
- **Ärendenas starttider** läses inte ur textningen. Textningen har inga
  kapitel, och att läsa "punkt 5" ur det som sägs vore att gissa.

## Sammanträdets sida

Hur och varför står i
[ADR-0078](decisions/0078-sammantradet-punkt-for-punkt-ur-kallelsen.md)
och [ADR-0113](decisions/0113-varje-sammantrade-med-kallelse-far-sin-sida.md)
(K54). Sidan räknas fram när webbplatsen byggs, ur sammanträdets
kallelse, handlingar och protokoll och ur kommunens paragrafer
([Paragraferna och ärendena](#paragraferna-och-ärendena)). Inget lagras.

- **Vilka sammanträden:** varje sammanträde med en kallelse i poolen, i
  alla organ, från året i kommunfilens `sammantradessidor` eller alla år
  utan det; ett kommande sammanträde får alltså sin sida
  när kallelsen hämtats, och ett utan kallelse har ingen. Sidan ligger bredvid
  sammanträdets katalog, `<kommun>/<organ>/<år>/<sammanträde>.html`, och
  sammanträdets rubrik på organets sida länkar dit ("punkt för punkt").
- **Överst** står en rad per dokument från sammanträdet, i
  organsidans ordning (kallelse, handlingar, protokoll), med antalet sidor.
- **Inspelningen** står efter dokumenten, när kommunens fil har en rad för
  sammanträdet ([Inspelningarna](#inspelningarna), K123).
- **Förslaget** är kallelsens. En punkt utan förslag i tabellen säger att
  kallelsen inte har något; en punkt ur löptext säger att det inte gick
  att läsa.
- **Dagordningen** (`dagordning.py`) är kallelsens tabellrader som börjar
  med punktens nummer: rubriken (till första raden som börjar med
  `Föredragande`, `Föredragare` eller en tidpunkt, `13.00–13.45`,
  `Kl. 17:05-17:45`, `Klockan 13.00-13.30`, `(kl. 14.10-14.20)`,
  `Tid: 19:30 – 19:45`, `ca 13.00-15.00` eller `Kl.14.00-14.05`, och
  utan `Föredragare:` med det som följer inne i en
  rad),
  diarienumret och förslaget. Diarienumret är det första numret i
  beteckningens cell när raderna fogats ihop, så att ett nummer som är
  delat över raderna (`GA-2026-` och `00059`) blir helt och det som står
  efter det inte kommer med. En punkt utan nummer, som "Val av
  justerare", säger det, och varken beslut eller historik söks. En punkt som
  konverteringen skrev som löptext, med numret och diarienumret på samma
  rad, kommer med utan förslag, och rubriken tas då ur protokollets
  paragraf.
- **Diarienumret.** Kallelsen skriver numret utan organets förled
  (`2026-00543`). Punktens diarienummer är numret i handlingen eller
  protokollet som är detsamma eller slutar med `-` och kallelsens nummer
  (`KS-2026-00543`), och annars kallelsens.
- **Handlingen** (`punktsidor.py`): handlingarna följer dagordningen. En
  punkt börjar på första sidan efter förra punktens början där ett
  diarienummer efter `Dnr` eller `Diarienummer`
  ([`diarienummer.py`](#paragraferna-och-ärendena)) är punktens. Kallelsens
  tabell står först i handlingarna men har numren utan de orden, så den
  blir ingen punkts början. Punkten
  slutar sidan före nästa punkts början. En punkt utan en sådan sida har
  ingen handling. Har den inte heller något förslag i kallelsens tabell,
  säger kortet att punkter utan förslag, som val, anmälningar och
  information, ofta inte har någon (K121); annars att ingen hittades. Har sammanträdet flera handlingar delas den första,
  den utan namn. Har det inga handlingar i poolen, som flera äldre
  sammanträden, eller gick de inte att hämta eller läsa, säger sidan
  det i stället för hur många som hittades. En kallelse som inte gick
  att hämta ger en sida som säger det i stället för dagordningen.
- **Sammanfattningen** är texten efter raden `Sammanfattning av ärendet`
  eller `Sammanfattning` på punktens sidor, till nästa rubrik i
  tjänsteskrivelsen (`Beskrivning av ärendet`, `Beslutsunderlag`,
  `Bakgrund`), sidnumret (`1 (2)`), e-signaturens sidfot (`Det här
  dokumentet är digitalt signerat`) eller sidans slut. En punkt med
  handling men utan avsnittet säger det.
- **Beslutet** är paragrafen i sammanträdets protokoll med punktens
  diarienummer.
- **Historiken** är paragraferna med punktens diarienummer eller med ett
  diarienummer som står i punktens handling, utom sammanträdets egen,
  sorterade efter datum. Korten över tid kopplas genom sina steg: ett
  steg vars källa är en sida i ett protokoll hör till paragrafen som
  täcker sidan, alltså de som börjar där eller annars den sista som
  börjat före. Har sidan paragrafer med andra diarienummer är kopplingen
  `tolkad`.
- **Tillbaka från korten** (K121): ett steg vars källa bara en paragraf
  täcker, när paragrafen är beslutet för en enda punkt, länkar efter
  källan till punkten (`kortkoppling.punkterna`). Adresserna räknas när
  sammanträdenas sidor byggts, och `sammantradesbygge.med_punkter` lägger
  dem i kommunens sammanhang (`Sammanhang.punkter`), från kommunens
  katalog, till sidorna över tid, som byggs efter.

- **Avsnitten** (K118, [ADR-0141](decisions/0141-sammantradenas-sidor-lankas-till-varandra.md)):
  en rad i kallelsens tabell utan nummer, med text bara i ärendets cell
  och utan klockslag (`dagordning.py`), är rubriken för punkterna efter
  den, som "Beslutsärenden" eller "Valärenden". En rad med klockslag är en
  paus. En punkt, också en ur löptext, hör till avsnittet som börjat
  närmast före den. Rubrikerna är kallelsens egna ord, så ingen kommun har
  dem i koden.
- **Översikten** (`punktoversikt.py`) står före punkterna, en rad per punkt
  under avsnittens rubriker, med länk till punkten och beslutets
  paragraf.
- **Länkarna mellan sammanträdena** (`punktlankar.py`): en paragraf som
  är beslutet för en punkt på en sammanträdessida har en adress,
  `<kommun>/<organ>/<år>/<sammanträde>.html#punkt-N`, med paragrafens protokoll och
  nummer som nyckel; en paragraf som är beslutet för flera punkter får
  ingen. En rad i historiken länkar till den punkten, och en
  hänvisning i förslaget med datum och paragraf (`KS 2026-08-25, § 188`)
  länkar dit, eller till protokollet, när paragrafen finns i punktens
  historik. Hänvisningens organ läses inte; datumet och numret i
  historiken räcker.

Bygget (`sammantradesbygge.py`) läser kommunens paragrafer och korten en
gång, sedan alla sammanträdens punkter, så att punkternas adresser är
kända, och skriver till sist en sida per sammanträde, med handlingarna
lästa igen; sidan sätts ihop i
`sammantradessida.py`, översikten och avsnitten i `punktoversikt.py` och
varje punkt i `punktkort.py`.
