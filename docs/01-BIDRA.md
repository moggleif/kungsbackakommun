# Bidra

## Förutsättningar

- Python 3.12 eller senare
- git
- Node 22, 22.22.2 eller senare, som i CI, för webbplatsens skript och
  Markdown-lint
- Tesseract med svensk modell och modellen för sidans riktning (`osd`,
  som följer med `tesseract-ocr`), för OCR och testerna
  (`apt-get install tesseract-ocr tesseract-ocr-swe`)

## Uppsättning från en tom maskin

```sh
git clone https://github.com/moggleif/kungsbackakommun.git
cd kungsbackakommun
python3 -m venv .venv
. .venv/bin/activate
uv export --locked --no-emit-project --group bygg --extra utveckling -o .venv/krav.txt
pip install --require-hashes --no-deps --only-binary :all: -r .venv/krav.txt
pip install --no-deps --no-build-isolation -e .
npm ci --ignore-scripts
```

[uv](https://docs.astral.sh/uv/) behövs för att läsa låsfilen.
Beroendena installeras ur låsfilerna, `uv.lock` och `package-lock.json`,
med hashar för hela trädet, så som CI gör (K94, ADR-0117). Trädet tar
med markdown-it-py, som webbplatsen och testerna renderar Markdown med,
och RapidOCR och onnxruntime för väg H (K84, K85). `--extra utveckling`
tar med ruff, pip-audit och coverage, och gruppen `bygg` tar med
setuptools, som paketet byggs med, i de versioner som står i `uv.lock`,
samma som CI installerar; ruffs förhandsregler kan ändras mellan
versioner. `pip install -e .` gör sedan paketet i `src/kommunhandlingar/`
importerbart, så att testerna når det, utan att dra in något mer. Med
uv går också samma ruff att köra utan installation: `uvx ruff@<versionen i pyproject.toml> check .`.
Testerna av väg H (`tests/test_radlasning.py` och `tests/test_bekraftade.py`) och
av skannade sidor kör RapidOCR, som hämtar
den latinska modellen från nätet första gången och kontrollerar dess
sha256; CI hämtar den i varje körning.
`npm ci` installerar ESLint, jsdom och markdownlint-cli2 i
`node_modules/`, i de versioner som står i `package-lock.json`, för
webbplatsens skript (K83) och Markdown-lint, utan paketens
installationsskript, som CI (ADR-0115).
Ändras ett beroende i `pyproject.toml` körs `uv lock`, och i
`package.json` `npm install --package-lock-only --ignore-scripts`, och
låsfilen följer med i samma ändring; CI faller annars. Dependabot gör
det själv.

## Allt grönt före incheckning

Samma kontroller körs i CI (`.github/workflows/kontroll.yml`):

```sh
ruff check .
ruff format --check .
python3 scripts/kontrollera_storlek.py
coverage erase
coverage run -m unittest discover -s tests -t .
coverage combine -q
coverage report --sort=cover
npx eslint
npm test
npx markdownlint-cli2 <ändrade .md-filer>
pip-audit --disable-pip --require-hashes --ignore-vuln GHSA-rr9w-vmjp-9cg9 -r .venv/krav.txt
```

Testerna körs under `coverage` (K75, ADR-0102): `coverage report` visar
täckningen per modul, med den lägsta först, och faller under golvet
`fail_under` i `pyproject.toml`. `coverage erase` tar bort mätningen från
en tidigare körning. Testerna går också att köra utan mätning med
`python3 -m unittest discover -s tests -t .`.

Gränserna för storlek och komplexitet står i "Ren kod – strikt" i
`AGENTS.md`: målen för koden i `src/` och `scripts/` och de högre
gränserna för testerna i `tests/` (K87, ADR-0108). Ruff kontrollerar
parametrar, nästling och komplexitet, för koden med `pyproject.toml` och
för testerna med `tests/ruff.toml`; `scripts/kontrollera_storlek.py`
kontrollerar rader per funktion och fil, som ruff saknar regler för.

Markdown-lint (ADR-0021) körs med [markdownlint-cli2](https://www.npmjs.com/package/markdownlint-cli2)
och Node på de `.md` som ändrats, med reglerna i
`.markdownlint-cli2.jsonc`; hela poolen tar en halvtimme. `pip-audit`
letar efter kända sårbarheter i projektets beroenden. En sårbarhet som
saknar rättad version och gäller en del av beroendet som poolen inte
använder undantas med `--ignore-vuln`, med skälet i `kontroll.yml`, tills
en rättad version finns. Dependabot
(`.github/dependabot.yml`) föreslår nya versioner av beroendena, av ruff,
pip-audit och coverage, av npm-paketen och av Actions. CI
kontrollerar också att inga binärer är incheckade.

Webbplatsens skript i `src/kommunhandlingar/webbplats/*.js` och deras
tester i `tests/js/` kontrolleras av ESLint, med samma gränser
(`eslint.config.mjs`), också 150 rader per fil för skripten. `npm test`
kör testerna, som läser sidor ur ögonblicksbilden av webbplatsen; hur står under
[Webbplatsens skript](03-ARKITEKTUR.md#webbplatsens-skript).

## Webbplatsen

Webbplatsen byggs lokalt, från repots rot, till en katalog som öppnas i
webbläsaren (K14, K18, K33, ADR-0012, ADR-0023, ADR-0054). Repoadressen
är repot med poolens data och issues; ett eget datarepo, som Region
Hallands, anger sitt. Dokumentationen länkas alltid här. Det sista
argumentet är filen med avvikelserna i källan, ett issue per rad; en tom
fil ger en sida utan avvikelser. Med hela poolen tar det ett par minuter:

```sh
touch avvikelser.jsonl
python3 -m kommunhandlingar.webbplats _site https://github.com/moggleif/kungsbackakommun avvikelser.jsonl
```

Hur filen hämtas står i `.github/workflows/webbplats.yml`. `_site/`
checkas inte in; arbetsflödet bygger och publicerar på GitHub Pages vid
varje push till `main` och när ett issue med etiketten `avvikelse`
ändras.

## Upptäckten

Kandidatlistan för en kommun skrivs till en katalog utanför repot (steg 1,
ADR-0013). Kommunens källsidor hämtas artigt, så det tar några minuter:

```sh
python3 -m kommunhandlingar.upptack kommuner/kungsbacka.toml /tmp/kommunhandlingar
```

Arkivets lista (K16, ADR-0018) tas fram med `--arkiv` och hämtas med
samma flagga till steg 2. `web.archive.org` svarar inte alltid och nås inte
från alla miljöer; från GitHub Actions gör den det:

```sh
python3 -m kommunhandlingar.upptack kommuner/kungsbacka.toml /tmp/kommunhandlingar --arkiv
```

## Hämtning och konvertering

Steg 2 läser kandidatlistan från samma arbetskatalog och skriver i `data/`
(ADR-0014). Varje fil hämtas med intervallet i `hamtning.toml` emellan, så
en hel kommun tar timmar:

```sh
python3 -m kommunhandlingar.hamta kommuner/kungsbacka.toml /tmp/kommunhandlingar
```

PDF-fixturerna i `tests/fixtures/pdf/` skapas av `skapa.py`, som behöver
reportlab, pypdf och Pillow, `skapa_skarvar.py` och `skapa_spalter.py`,
som behöver reportlab, `skapa_hogkant.py`, som behöver reportlab och
Pillow, `skapa_kort.py`, som behöver reportlab och pypdf, och
`skapa_delade.py` och `skapa_rutor.py`, som behöver reportlab. De är inte
projektets beroenden. `skapa_hogkant_ute.py` och `skapa_vag_h.py` klarar
sig med standardbiblioteket. Testerna av hämtningen läser `kort.pdf`, som saknar
inskannade sidor, så att de inte väntar på OCR; testerna av konverteringen
läser `sidor.pdf`.

## Facit för konverteringen

Ett urval sidor ur riktiga handlingar konverteras och jämförs med ett
facit (K20). Kör det före och efter en ändring av konverteringen:

```sh
python3 -m kommunhandlingar.facit            # måtten och en not per avvikelse
python3 -m kommunhandlingar.facit --spara    # och raden i matt.csv
```

Kör det från repots rot.

Ändrar en ändring måtten skrivs raden om med `--spara` i samma ändring.
Hur måtten räknas och hur ett nytt dokument läggs till i urvalet står under
"Facit för konverteringen" i [03-ARKITEKTUR.md](03-ARKITEKTUR.md).

## Kalibreringen av väg H

Väg H mäts på textlagersidor ur poolen, med textlagret som facit (K84).
Den hämtar PDF:erna, så den behöver nät:

```sh
python3 -m kommunhandlingar.kalibrering data /tmp/kalibrering --antal 300
```

Resultatet står i `rapport.md` och `rader.csv` i utkatalogen, och de
mätta dokumenten med en reserv i `urval.csv`. Med
`--urval src/kommunhandlingar/kalibrering/urval.csv` mäts det frysta
urvalet, som i varje PR som ändrar regeln, OCR-läsningen eller
beroendena (K115). Ett nytt urval ur poolen mäts i Actions under
"Kalibrering av väg H" den första i varje månad, och för hand med
"poolen" vald. Urvalet frysts på nytt genom att en grön mätning ur
poolens `urval.csv` checkas in i stället för det gamla. RapidOCR hämtar
den latinska modellen vid första körningen. `hamtning.toml` läses i
katalogen ovanför datakatalogen, alltså repots rot. Kommandot avslutas
med kod 1 när kravet inte är uppfyllt eller för få sidor gick att mäta.

## Ögonblicksbilden av konverteringen

Hela konverteringens utdata för fixturerna är låst i
`tests/fixtures/ogonblicksbild/` (K77). Ska en ändring ändra utdatan
skrivs bilden om, och diffen granskas som en del av ändringen:

```sh
python3 -m tests.test_ogonblicksbild --spara
```

Hur jämförelsen görs står under "Ögonblicksbilden av konverteringen" i
[03-ARKITEKTUR.md](03-ARKITEKTUR.md).

## Ögonblicksbilden av webbplatsen

Allt som webbplatsbygget skriver ur en liten pool är låst i
`tests/fixtures/webbplats/ogonblicksbild/` (K78). En ren flytt av kod
lämnar bilden orörd. Ska en ändring ändra sidorna skrivs bilden om, och
diffen granskas som en del av ändringen:

```sh
python3 -m tests.test_webbplatsbild --spara
```

Testerna av webbplatsens skript i `tests/js/` läser sidor ur bilden och
räknar med dess datum, år och mål (K83). Kör `npm test` efter en
omskrivning och anpassa testerna i samma ändring.

Hur jämförelsen görs står under "Ögonblicksbilden av webbplatsen" i
[03-ARKITEKTUR.md](03-ARKITEKTUR.md).

## Figurerna

Sidor med figurer tolkas för hand av en Claude-session, i omgångar, enligt
`.claude/skills/tolka-figurer/SKILL.md` (K15, ADR-0017). Kommandona och
formatet står under "Tolkade figurer" i [03-ARKITEKTUR.md](03-ARKITEKTUR.md).

## Granskningen

Dokument granskas för hand mot originalet enligt
`.claude/skills/granska-dokument/SKILL.md` (K34, ADR-0055). Reglerna står
under "Granskade dokument" i [03-ARKITEKTUR.md](03-ARKITEKTUR.md).

## Känd inläsning

`python -m kommunhandlingar.kand_inlasning data` skriver för varje kommun
hur många av sidorna som har känd inläsning och hur många som har varje
sidkvalitet (K73, ADR-0100). Vad som räknas står under "Känd inläsning" i
[03-ARKITEKTUR.md](03-ARKITEKTUR.md).

## Undantag

- Rader per funktion: `# undantag: <skäl>` på `def`-raden. En fil har
  inget undantag; blir den för lång delas den.
- Ruffs gränser: `# noqa: <regel>  # undantag: <skäl>` på raden ruff pekar ut.
- ESLints gränser: `// eslint-disable-next-line <regel> -- undantag: <skäl>`
  på raden före den ESLint pekar ut. Det tystar regeln för den raden.
  En fil har inget undantag, som i Python.

## Avvikelser i källan

Den som hittar en avvikelse i hur kommunen publicerat en handling, en
människa eller AI-agenten, skapar ett eget issue med mallen "Avvikelse i
källan" ([ADR-0041](decisions/0041-avvikelser-ett-issue-per-avvikelse.md)).
Mallen sätter etiketten `avvikelse`; statusen har inga egna etiketter
utan står på en rad i issuets text. Varje nytt steg läggs till på raden
med datum (ÅÅÅÅ-MM-DD), så att de tidigare står kvar:

1. `att undersöka`, när issuet skapas.
2. `undersökt – inget fel`, och issuet stängs, eller `undersökt – fel
   hos kommunen`.
3. `e-post skickad`, när en människa har mejlat kommunen med beläggen ur
   issuet.
4. `rättat i källan`, och issuet stängs, eller `rättas inte`, med skälet,
   när kommunen inte rättar eller handlingen bara finns i ett arkiv, och
   issuet stängs.

Belägg anges med sökväg i poolen och sidnummer, inte med citat: inga
personnamn och inga personuppgifter i issuet. Personuppgifter i en
handling blir aldrig ett issue
([ADR-0022](decisions/0022-personuppgifter-maskas-vid-konverteringen.md)).
Dokumentet i poolen rättas inte efter avvikelsen. De öppna avvikelserna
står, grupperade efter status, på webbplatsens sida
[Avvikelser](https://moggleif.github.io/kungsbackakommun/avvikelser.html)
(K33).

## Datakontrollerna

CI och den schemalagda körningen prövar allt under `data/` (K11):

```sh
python3 -m kommunhandlingar.datakontroll data
```

Vilka kontrollerna är, och vilken som bara körs i den schemalagda
körningen innan den checkar in, står under "Körning och incheckning" i
[03-ARKITEKTUR.md](03-ARKITEKTUR.md) (ADR-0006, ADR-0015).

## Den schemalagda körningen

`.github/workflows/nattkorning.yml` går varje natt, och en gång till på
eftermiddagen tills arkivet är ikapp (ADR-0061), och kan startas för
hand under Actions. Mötessidorna hämtas först i ett eget jobb och arkivet
sedan ovanpå (ADR-0077). Varje jobb lämnar sina commitar till ett eget
PR-jobb, som pushar en gren `nattkorning/<datum>-<id>-<försök>-moten`
eller `-arkiv` när något ändrats (ADR-0118), öppnar en PR från den och slår på automatisk merge, så att GitHub mergar när
"Ren kod och tester" gått igenom (ADR-0052). Det kräver
två saker i repot, som en ägare ordnar en gång:

1. En finkornig token (Settings → Developer settings → Fine-grained
   tokens) för bara det här repot, med *Contents* och *Pull requests*
   som läs och skriv. Den läggs som hemligheten `NATTKORNING_TOKEN`
   under Settings → Secrets and variables → Actions.
2. *Allow auto-merge* påslaget under Settings → General.

Faller jobbet "Gren och PR med automatisk merge" (under `pr-moten` eller
`pr-arkiv`) efter pushen har token gått ut, saknar behörighet, eller är
automatisk merge avslagen; rätta det i inställningarna. Grenen är pushad
ändå, och står PR:en redan öppen kan den mergas för hand. Faller det
före pushen säger sammanfattningen varför: grenen ändrade annat än data
(ADR-0115), grennamnet var inte körningens (ADR-0118), eller artefakten
eller hämtningen föll. Ett tillfälligt fel rättas med *Re-run failed
jobs*, som kör om PR-jobbet för sig. Annars, och efter en körning som
avbrutits för hand, ligger det incheckade i sju dagar som artefakt
med grenens namn i körningen: ladda ner den, pröva den som PR-jobbet gör
och pusha den med `git fetch gren.bundle HEAD:refs/heads/<gren>` och
`git push`.

Utan hemligheten öppnar en människa eller agent PR:en från grenen
(ADR-0015). En PR vars kontroll fallit står kvar omergad tills någon
rättar felet. Arkivets gren bygger på mötenas från samma körning, så en
merge av `-arkiv` tar med `-moten`. Ligger flera körningars grenar
omergade, merga den nyaste körningens `-arkiv`, eller dess `-moten` om
arkivet inte checkade in något, och ta bort de äldre, vilket också
stänger deras PR:er; det de hade utöver den hämtas igen nästa natt.
En gren som skrivits av en version före 0.5.0 maskas först med
`python3 -m kommunhandlingar.maska_poolen data`; annars faller
datakontrollen på dess personuppgifter (ADR-0022). På samma sätt fylls
`arenden` i en gren från en version före K48 med
`python3 -m kommunhandlingar.arenden data` (ADR-0071).
