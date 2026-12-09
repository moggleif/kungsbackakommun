# kommunhandlingar

En datapool med kommunernas politiska handlingar: kallelser, handlingar och
protokoll från kommunfullmäktige, kommunstyrelsen och nämnderna, så långt
bakåt som de går att hitta. Varje dokument konverteras till Markdown, och
tabeller dessutom till CSV, så att det går att bygga analyser ovanpå.

Kungsbacka först. Ingenting i koden ska veta vilken kommun det gäller – det
står i en konfigurationsfil per kommun.

Vad poolen innehåller just nu, vilka sammanträden som saknar kallelse
och handlingar eller protokoll, varje dokument med sina tabeller, en
kalender med kommunens sammanträden och partiernas gruppmöten,
nämndernas och fullmäktiges mål och direktiv, nämndernas lokalbehov,
också för hela kommunen med budgeten för nya lokaler och året de ska
vara klara,
initiativärenden, handlingsplaner och redovisningar, fullmäktiges
motioner, interpellationer och frågor, med det som är nytt, pågår och är
avslutat överst på organets sida, detaljplanerna med kommunens projekt och deras dokument och
revisionens granskningar år för år, för en region också lokaler och
investeringar, remisser och överenskommelser, sammanträdena från 2026
punkt för punkt i kallelsens avsnitt, med inspelningen där den finns, länkade från kalendern och
korten över tid och till varandra genom besluten, och de fel i källan som ska meddelas
kommunen går att läsa på webbplatsen:
<https://moggleif.github.io/kungsbackakommun/>.

För en AI börjar poolen i
<https://moggleif.github.io/kungsbackakommun/llms.txt>, som pekar på
indexet över alla dokument per kommun
([K47](docs/02-KRAV.md#k47--poolen-har-ett-index-och-en-ingång-för-ai)) och
på protokollens paragrafer med diarienummer och beslut
([K48](docs/02-KRAV.md#k48--protokollen-går-att-läsa-paragraf-för-paragraf)).

## Hur det fungerar

PDF:en hämtas tillfälligt, konverteras och raderas. Kvar blir texten, och
överst i varje Markdown-fil står varifrån den kom och hur väl
konverteringen lyckades ([fälten](docs/03-ARKITEKTUR.md#front-matter)).
Bakgrunden står i [ADR-0001](docs/decisions/0001-ett-repo-bara-text.md).
Personnummer, mobilnummer, e-postadresser och gatuadresser maskas i texten
([ADR-0022](docs/decisions/0022-personuppgifter-maskas-vid-konverteringen.md)).

## Dokumentation

- [AGENTS.md](AGENTS.md) – regler för alla som arbetar i repot, människa som AI
- [docs/01-BIDRA.md](docs/01-BIDRA.md) – hur man sätter upp och kör kontrollerna
- [docs/02-KRAV.md](docs/02-KRAV.md) – vad poolen ska göra
- [docs/03-ARKITEKTUR.md](docs/03-ARKITEKTUR.md) – hur den byggs
- [docs/decisions/](docs/decisions/) – arkitekturbeslut, med diskussionen bakom
- [docs/kallor/kungsbacka.md](docs/kallor/kungsbacka.md) – hur Kungsbacka
  publicerar sina handlingar, och vad som återstår att verifiera

## Vad som återanvänds från politik-repot

Repot byggs inte vidare; följande kopieras in och anpassas:

| Från `moggleif/politik` | Används till |
|---|---|
| `scripts/pdftabell.py` | Tabeller ur ordens koordinater, när textlagret saknar avgränsare |
| `hamta()` i `scripts/hamta_fullmaktige.py` | Mönstret för väntetid och omförsök vid 429 |
| `data/KALLOR.md` (Kungsbacka-avsnitten) | Utgångspunkt för `docs/kallor/kungsbacka.md` |
| Lärdomen om Wayback | Kopior kapas tyst; se [docs/kallor/kungsbacka.md](docs/kallor/kungsbacka.md#2-internet-archive-wayback) |
| Regeln "hellre stanna än spara fel" | Konverteringen märker eller avbryter, gissar aldrig |

Politik-repot kan i sin tur senare läsa ur poolen i stället för att hämta
nämndhandlingar själv.

## Licens

[MIT](LICENSE) gäller koden. Texten och tabellerna i `data/` återger
kommunernas allmänna handlingar och får ingen egen licens här. Bilagor kan
innehålla verk av andra än kommunen, och där finns upphovsrätten kvar.
