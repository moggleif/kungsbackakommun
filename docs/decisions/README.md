# Beslut (ADR)

Beslut skrivs enligt **[MADR 4](https://adr.github.io/madr/)** (Markdown
Any Decision Records). Rubrikerna följer MADR på engelska så att formatet
känns igen; innehållet skrivs på svenska. Mall:
[adr-template.md](adr-template.md). Filnamn `NNNN-rubrik-med-bindestreck.md`.

Regler för det här repot, utöver MADR:

- Ett beslut som är svårt att ändra kommer **med en ny ADR i samma pull
  request**.
- **Minst tre alternativ**, vart och ett med för- och nackdelar.
- **Diskussionen hör hemma i ADR:en**, under *More Information*: hur
  resonemanget gick, invändningar och svar, och vad som avgjorde.
- `decision-makers` är människor och skrivs med roll, aldrig namn
  ([AGENTS.md](../../AGENTS.md), "Inga personnamn"), till exempel
  `projektägaren`. En AI-agent som gett en rekommendation står som
  `AI-agenten` under `consulted`. I texten räcker "ägaren" och "agenten"
  när det inte går att förväxla.
- Beslutet fattas av en människa. Till dess är status `proposed`.
- En accepterad ADR skrivs inte om. Undantaget är redaktionella
  ändringar som inte ändrar beslutet, som att ta bort ett personnamn.
- Ändras beslutet skrivs en ny ADR, och den gamla får
  `status: "superseded by ADR-NNNN"`.

## Nummer som används av Region Hallands repo

Region Hallands repo
[moggleif/regionhalland](https://github.com/moggleif/regionhalland) tar
sina beslut ur den här serien. De här numren är upptagna där och används
inte här. Regionens beslut står i dess PR-texter.

| #    | Används i |
| ---- | --------- |
| 0121 | [regionhalland PR #74](https://github.com/moggleif/regionhalland/pull/74) |
| 0122 | [regionhalland PR #75](https://github.com/moggleif/regionhalland/pull/75) |
| 0123 | [regionhalland PR #76](https://github.com/moggleif/regionhalland/pull/76) |
| 0124 | [regionhalland PR #77](https://github.com/moggleif/regionhalland/pull/77) |
| 0125 | [regionhalland PR #78](https://github.com/moggleif/regionhalland/pull/78) |
| 0126 | [regionhalland PR #80](https://github.com/moggleif/regionhalland/pull/80) |
| 0127 | [regionhalland PR #83](https://github.com/moggleif/regionhalland/pull/83) |
| 0128 | [regionhalland PR #84](https://github.com/moggleif/regionhalland/pull/84) |
| 0129 | [regionhalland PR #85](https://github.com/moggleif/regionhalland/pull/85) |
| 0130 | [regionhalland PR #87](https://github.com/moggleif/regionhalland/pull/87) |
| 0131 | [regionhalland PR #88](https://github.com/moggleif/regionhalland/pull/88) |
| 0132 | [regionhalland PR #89](https://github.com/moggleif/regionhalland/pull/89) |
| 0134 | [regionhalland PR #92](https://github.com/moggleif/regionhalland/pull/92) |
| 0135 | [regionhalland PR #93](https://github.com/moggleif/regionhalland/pull/93) |
| 0145 | [regionhalland PR #101](https://github.com/moggleif/regionhalland/pull/101) |
| 0146 | [regionhalland PR #102](https://github.com/moggleif/regionhalland/pull/102) |

Ett nummer i tabellen är upptaget också om PR:en där stängs utan merge.
En ny ADR här tar numret efter det högsta i indexet och i tabellen.

## Index

| #    | Beslut                                                                        | Status   |
| ---- | ----------------------------------------------------------------------------- | -------- |
| 0001 | [Ett repo med bara text – PDF:en raderas efter konvertering](0001-ett-repo-bara-text.md) | accepted |
| 0002 | [Kort AGENTS.md, faserna som skills och en egen granskningsagent](0002-kort-agentfil-faser-som-skills-och-egen-granskare.md) | accepted |
| 0003 | [Dokumentet identifieras av sin plats i modellen och en källnyckel; sha256 är versionen](0003-dokumentets-identitet-och-datamodell.md) | accepted |
| 0004 | [Inkrementell körning: poolen är tillståndet och adressen är signalen](0004-inkrementell-korning-poolen-ar-tillstandet.md) | accepted (0019 lägger till omkonvertering vid en annan version) |
| 0005 | [Konvertering: pdfplumber och Tesseract, tal bara från textlagret, och kvalitet som den sämsta sidan avgör](0005-konvertering-verktyg-ocr-och-kvalitet.md) | accepted (0016 skärper av säker tabell, 0033 märker talrader i linje, 0034 fäller avskurna tabeller, 0036 tar bort mellanslag inne i en siffra, 0087 räknar kanten mellan två cellrutor som linje, 0099 märker inskannade bilder och vänder vridna sidor, 0100 läser säkra rader och märker resten `ointressant`, 0106 låter väg H bekräfta talen på en skannad sida) |
| 0006 | [Körningen sker varje natt i GitHub Actions och checkar in data direkt till `main` efter datakontrollerna](0006-schemalagd-korning-i-actions-och-data-direkt-till-main.md) | accepted (0075 ger varje dokument en egen tidsgräns) |
| 0007 | [Poolen är en ögonblicksbild: det som en gång checkats in tas inte bort, och historiken skrivs inte om](0007-poolen-ar-en-ogonblicksbild.md) | accepted |
| 0008 | [Kommunkonfigurationen skrivs i TOML, en fil per kommun, och artigheten per värd står i en gemensam fil](0008-kommunkonfigurationen-i-toml.md) | accepted |
| 0009 | [Tabellernas härkomst är dokumentets, sidnumret står i filnamnet, och CSV skrivs i ett fast format](0009-tabellernas-harkomst-och-csv-format.md) | accepted (0024 lägger till ett namn för tabeller över flera sidor) |
| 0010 | [Kandidaterna hämtas organ för organ i konfigurationens ordning, och inom organet protokoll före handlingar](0010-ordningen-organ-for-organ.md) | accepted (0018 ger en ny ordning för ny historik, 0019 lägger omkonverteringen sist) |
| 0011 | [Sitevision-adaptern tar organet från sidan, datumet ur filnamnet eller rubriken, och avvikande datum rättas i kommunfilen](0011-sitevision-organ-fran-sidan-datum-och-rattelser.md) | accepted (0062 låter filnamnet gälla i arkivet under ett annat möte samma år) |
| 0012 | [Webbplatsen byggs ur poolen i GitHub Actions och publiceras på GitHub Pages utan att checkas in](0012-webbplatsen-byggs-i-actions-och-publiceras-pa-pages.md) | accepted (0023 lägger till markdown-it-py för dokumenten, 0032 ett skript för kalendern, 0044 ett skript för målen, 0054 avvikelserna ur issuen, 0074 ett skript för temat, 0101 visar andelen känd inläsning) |
| 0013 | [Hämtningen görs med standardbiblioteket och en egen läsning av robots.txt, och kandidatlistan skrivs som JSON](0013-artig-hamtning-och-kandidatlistan.md) | accepted (0061 försöker `robots.txt` igen vid tillfälliga fel, 0115 hämtar bara https med tak, 0139 följer kakprovet en gång) |
| 0014 | [Markdown-texten har en kommentar per sida, uppställningen kvar och de säkra tabellerna efter sidans text](0014-markdown-texten-och-steg-2.md) | accepted (0021 lägger till escapning) |
| 0015 | [Nattkörningen checkar in på en egen gren, och datat når `main` genom en PR med samma kontroller som all annan ändring](0015-nattkorningen-pa-egen-gren-och-pr.md) | accepted (0052 låter körningen öppna och merga PR:en själv, 0088 sparar var 15:e minut, 0115 mergar bara en gren som ändrar data, 0118 pushar grenen i PR-jobbet) |
| 0016 | [Tabeller utan lodräta linjer läses ur textlagrets ord och blir CSV bara när talen står i linje](0016-tabeller-utan-lodrata-linjer.md) | accepted (0028 delar tabeller med linjer och flera tal i en cell; 0030 fäller en ombruten etikett; 0035 tar med avsnittsrubriker och årtal; 0040 läser rubriker i kolumnens fack) |
| 0017 | [Sidor med figurer märks vid konverteringen och tolkas i efterhand av en Claude-session](0017-figurer-marks-och-tolkas-i-efterhand.md) | accepted (0055 behåller tolkningarna i granskade dokument, 0099 märker bildytor på inskannade sidor) |
| 0018 | [Wayback hämtas sist i nattkörningen, nyast först, och fyller bara luckor](0018-wayback-sist-nyast-forst-och-bara-luckor.md) | accepted (0027 slår på arkivet per organ, 0076 konverterar om arkivets egna dokument) |
| 0019 | [Ett dokument från en annan version av poolen hämtas igen och konverteras om, efter alla andra kandidater](0019-omkonvertering-efter-poolens-version.md) | accepted (0055 undantar granskade dokument, 0099 undantar dokument som är full, 0107 konverterar bara om det som en senare version kan ändra) |
| 0020 | [Luckorna räknas fram ur poolen på statussidan och lagras inte](0020-luckor-raknas-fram-lagras-inte.md) | accepted (0062 visar år utan dokument) |
| 0021 | [Poolens text escapas vid konverteringen så att den är riktig Markdown, och CI kör Markdown-lint](0021-texten-ar-riktig-markdown.md) | accepted |
| 0022 | [Personnummer, mobilnummer, e-post och gatuadresser maskas vid konverteringen; namn står kvar](0022-personuppgifter-maskas-vid-konverteringen.md) | accepted |
| 0023 | [Webbplatsen renderar poolens dokument med markdown-it-py, en sida per dokument och en per organ](0023-dokumenten-pa-webbplatsen-med-markdown-it-py.md) | accepted |
| 0024 | [En tabell som fortsätter på nästa sida slås ihop vid konverteringen när ingenting står emellan, och filnamnet anger sidorna](0024-tabeller-over-flera-sidor-slas-ihop.md) | accepted |
| 0025 | [Konverteringen mäts mot ett facit för utdrag ur riktiga handlingar, och måtten för varje version låses i en fil som testet prövar](0025-facit-for-konverteringen.md) | accepted |
| 0027 | [Arkivet slås på per organ, med en lista över organen i källans `wayback`](0027-arkivet-slas-pa-per-organ.md) | accepted (0047 läser alla organ utan att vänta på konverteringen) |
| 0028 | [En tabell med linjer och flera tal i en cell delas efter linjerna i andra rader och efter textraderna](0028-tabeller-med-linjer-delas-efter-linjer-och-textrader.md) | accepted |
| 0029 | [Tal i linje utan lodrät linje emellan blir kolumner i en tabell med linjer](0029-tal-i-linje-utan-lodrat-linje-blir-kolumner.md) | accepted |
| 0030 | [En etikett som fortsätter på nästa rad gör en tabell som delats i rader osäker](0030-en-ombruten-etikett-gor-tabellen-osaker.md) | accepted |
| 0031 | [Ett rutnät utan text är ingen tabell](0031-ett-rutnat-utan-text-ar-ingen-tabell.md) | accepted |
| 0032 | [Kalendern läses ur organens beslut av AI-agenten, skrivs i en CSV per kommun och visas med ett litet skript](0032-kalendern-las-ur-besluten-och-skrivs-for-hand.md) | accepted (0053 lägger till tidigare sammanträden ur poolen) |
| 0033 | [Talrader i linje som inte blev någon tabell märker sidan osäker](0033-talrader-i-linje-marker-sidan-osaker.md) | accepted |
| 0034 | [En tabell med linjer som bara ramar in en del av sig själv fälls](0034-en-avskuren-tabell-med-linjer-falls.md) | accepted |
| 0035 | [Avsnittsrubriker och årtal håller ihop en tabell utan lodräta linjer](0035-avsnittsrubriker-och-artal-i-tabeller-utan-linjer.md) | accepted |
| 0036 | [Ett mellanslag som börjar inne i en siffra tas bort innan texten läses](0036-mellanslag-inne-i-en-siffra-tas-bort.md) | accepted |
| 0037 | [Rubrikrader, radavstånd och sidfot i tabeller utan lodräta linjer](0037-rubrikrader-och-sidfot-i-tabeller-utan-linjer.md) | accepted |
| 0038 | [Text som inte går att läsa i ordning ger obekräftade tal](0038-text-i-oordning-ger-obekraftade-tal.md) | accepted (0103 räknar inte text på högkant utan siffror utanför tabellerna, 0136 märker sidan osäker när texten ändrar tabellerna) |
| 0039 | [Episerver-generationerna läses ur arkivet med organens mappar och mönster för sökvägen, och ett sammanträde får inte samma typ från två plattformar](0039-episerver-ur-arkivet-med-mappar-och-monster.md) | accepted (0048 låter högst kvalitet avgöra mellan plattformarna, 0049 slår ihop ett mötes filer) |
| 0040 | [Rubriker över flera kolumner och på flera textrader i tabeller utan lodräta linjer](0040-rubriker-over-flera-kolumner-och-textrader.md) | accepted |
| 0041 | [Varje avvikelse i källan blir ett eget issue efter en mall](0041-avvikelser-ett-issue-per-avvikelse.md) | accepted |
| 0044 | [Nämndens mål och direktiv läses ur dokumenten av AI-agenten, skrivs i en CSV per kommun med sidan som källa, och bygget prövar att texten står där](0044-namndens-mal-och-direktiv-las-ur-dokumenten-och-skrivs-for-hand.md) | accepted (0045 grupperar omdöpta mål, låter protokollet gå före och visar status som ikoner; 0050 ersätter sidans upplägg och skript) |
| 0045 | [Omdöpta mål grupperas i målfilen med tolkade kopplingar märkta, protokollet går före handlingarna, status blir ikoner, och sidan räknar antal per år](0045-omdopta-mal-grupperas-protokollet-gar-fore-och-status-blir-ikoner.md) | accepted |
| 0046 | [Nämndens uppföljningar och dragningar om målen läses ur protokollen av AI-agenten, skrivs i en CSV per kommun och räknas per år på målsidan](0046-uppfoljningar-i-namnden-las-ur-protokollen-och-skrivs-for-hand.md) | accepted |
| 0047 | [Alla organ läses ur arkivets Sitevision-kopior, utan att vänta på att konverteringen blir färdig](0047-alla-organ-lases-ur-arkivet.md) | accepted |
| 0048 | [När samma möte finns ur arkivet från två plattformar vinner dokumentet med högst kvalitet](0048-hogst-kvalitet-vinner-mellan-plattformarna.md) | accepted |
| 0049 | [Ett mötes filer av samma typ hos Episerver slås ihop till ett dokument, med delarnas adresser och sha256 i front matter](0049-ett-motes-filer-slas-ihop-till-ett-dokument.md) | accepted |
| 0050 | [Målsidan visas som en tidslinje över alla mål och ett kort per mål, med sammandraget överst](0050-malsidan-visas-som-tidslinje-och-malkort.md) | accepted (0051 ger tidslinjen en rad per rubrik, 0073 lägger till ett år i taget och en väljare mellan perspektiven, 0086 ger alla sidor kommunens år) |
| 0051 | [Tidslinjen visar varje rubrik på en egen rad och markerar nya formuleringar](0051-tidslinjen-visar-varje-rubrik-och-nya-formuleringar.md) | accepted |
| 0052 | [Nattkörningen öppnar sin PR med en egen token och mergas automatiskt när kontrollerna gått igenom](0052-nattkorningen-mergar-sin-pr-sjalv.md) | accepted |
| 0053 | [Tidigare sammanträden läses ur poolens mappar och skrivs i kalenderfilen, och listan döljer dem bakom en knapp](0053-tidigare-sammantraden-las-ur-poolens-mappar.md) | accepted |
| 0054 | [Webbplatsen visar avvikelserna i källan ur de öppna issuen, hämtade när den byggs](0054-avvikelserna-pa-webbplatsen-ur-issuen.md) | accepted |
| 0055 | [Ett dokument som granskats för hand märks med datumet i `granskad` och konverteras inte om, och två OCR-fel rättas i konverteringen](0055-granskade-dokument-konverteras-inte-om.md) | accepted |
| 0056 | [Kommunfullmäktiges mål står på en egen målsida, med fokusområdena under sina mål och färgen i källan som bedömning](0056-kommunfullmaktiges-mal-med-fokusomraden-och-farg.md) | accepted |
| 0057 | [Lokalbehoven följs steg för steg ur alla organs dokument, i en CSV per kommun, och visas som målsidan](0057-lokalbehoven-foljs-steg-for-steg-ur-alla-organs-dokument.md) | accepted (0086 ger alla sidor kommunens år, 0140 samlar dem för hela kommunen, 0143 lägger till året lokalen ska vara klar) |
| 0058 | [Initiativärendena följs steg för steg som lokalbehoven, med samma kod och avsändaren som värde](0058-initiativarenden-foljs-som-lokalbehoven.md) | accepted |
| 0059 | [Handlingsplanerna följs steg för steg som initiativärendena, med en länk till själva planen](0059-handlingsplanerna-foljs-som-initiativen.md) | accepted |
| 0060 | [Kommunens sida blir en översikt över organen och deras sidor, organets sidor får flikar och statusen en egen sida](0060-navigeringen-med-oversikt-och-flikar.md) | accepted |
| 0061 | [Ett tillfälligt fel på `robots.txt` försöks igen och stoppar inte arkivet, och körningen går två gånger om dygnet tills arkivet är ikapp](0061-korningen-tal-tillfalliga-fel-pa-robots.md) | accepted |
| 0062 | [I arkivet gäller filnamnets datum under ett annat möte samma år, ett tvåsiffrigt år är 2000-talets, och statussidan visar år utan dokument](0062-arkivets-datum-och-ar-utan-dokument.md) | accepted |
| 0063 | [Löptext i spalter läses spalt för spalt med XY-snitt över textlagrets rader](0063-spalter-lases-spalt-for-spalt.md) | accepted |
| 0064 | [Text på högkant tas ur flödet och skrivs sist på sidan; på en OCR-sida målas den vit och sidan läses om](0064-text-pa-hogkant-skrivs-sist.md) | accepted (0103 låter den texten ge bekräftade tal när den saknar siffror) |
| 0065 | [Redovisningarna följs steg för steg som handlingsplanerna, och direktiv som beställer en redovisning flyttar från målsidan](0065-redovisningarna-foljs-som-handlingsplanerna.md) | accepted |
| 0066 | [Revisionens granskningar följs steg för steg per granskat organ, med stegen i alla organs dokument](0066-revisionens-granskningar-foljs-per-namnd.md) | accepted |
| 0067 | [Detaljplanerna följs steg för steg som redovisningarna, med besluten i alla organs protokoll](0067-detaljplanerna-foljs-som-redovisningarna.md) | accepted |
| 0068 | [Projektsidornas filer blir handlingar under ett eget organ, daterade med dagen de lades upp](0068-projektsidornas-filer-blir-handlingar-under-ett-eget-organ.md) | accepted |
| 0069 | [Projekten kopplas till detaljplanerna i en fil skriven för hand, och planens kort visar projektsidan och dokumenten](0069-projekten-kopplas-till-detaljplanerna-i-en-fil-skriven-for-hand.md) | accepted |
| 0070 | [Indexet byggs med webbplatsen som JSON Lines per kommun, med en `llms.txt` som ingång, och checkas inte in](0070-indexet-och-ingangen-byggs-med-webbplatsen.md) | accepted |
| 0071 | [Protokollen delas per paragraf när webbplatsen byggs, och `arenden` fylls med paragrafernas diarienummer vid konverteringen](0071-protokollen-delas-per-paragraf-vid-bygget.md) | accepted (0110 läser ett dubblerat förled) |
| 0072 | [Partiernas gruppmöten räknas fram ur kommunstyrelsens datum när kalendern byggs, och visas diskret som en vana](0072-gruppmotena-raknas-fram-ur-kommunstyrelsens-datum.md) | accepted |
| 0073 | [Målsidan får tre perspektiv att välja mellan – tidslinje, ett år i taget och målkort – och valet står i adressen](0073-malsidan-far-tre-perspektiv-att-valja-mellan.md) | accepted (0086 ger alla sidor kommunens år) |
| 0074 | [Webbplatsen följer läsarens ljusa eller mörka inställning, med en knapp i övre högra hörnet som minns valet](0074-webbplatsen-har-ljust-och-morkt-tema.md) | accepted |
| 0075 | [Ett dokument får konverteras i högst 30 minuter och blir annars `ej-konverterad` med `fel: tidsgrans`](0075-ett-dokument-far-en-egen-tidsgrans.md) | accepted |
| 0076 | [Arkivet konverterar om sina egna dokument från en annan version av poolen, efter luckorna](0076-arkivet-konverterar-om-sina-egna-dokument.md) | accepted |
| 0077 | [Mötessidorna hämtas först i ett eget jobb, och varje ny version av ett dokument skrivs i en versionslogg](0077-motessidorna-forst-och-en-versionslogg.md) | accepted (0088 låter arkivet börja från mötenas gren också när de fallit, och ersätter incheckningens action med skript) |
| 0078 | [Sammanträdet visas punkt för punkt ur kallelsens dagordning, med handlingens sidor, beslutet och historiken räknade fram vid bygget](0078-sammantradet-punkt-for-punkt-ur-kallelsen.md) | accepted (0110 läser tjänsteskrivelsernas dubblerade förled) |
| 0079 | [En sida med fler än 500 000 tecken läses inte, utan blir `ej-konverterad` och märks som figur](0079-en-sida-med-fler-an-en-halv-miljon-tecken-lases-inte.md) | accepted (0115 gör detsamma med en sida för stor att rendera) |
| 0080 | [Meetings Plus läses mötessida för mötessida, med bilagorna var för sig och det nyaste mötet först](0080-meetings-plus-las-motessidorna-nyast-forst.md) | accepted (0137 registrerar ett samlingsmötes filer utan datum som saknade) |
| 0081 | [Menyn följer projektets gemensamma form och laddar sajtraden från Giffå](0081-menyn-i-projektets-gemensamma-form.md) | accepted |
| 0082 | [En enda kommuns grupper är menyns poster, och dess översikt är startsidan](0082-en-kommuns-grupper-ar-menyns-poster.md) | accepted (0084 lägger Handlingar och protokoll först i menyn) |
| 0083 | [Temaknappen står i Giffås sajtrad, och valet gäller på projektets alla sajter](0083-temaknappen-i-giffas-sajtrad.md) | accepted |
| 0084 | [Handlingar och protokoll är menyns första post, och kalendern har ingen stig](0084-handlingar-och-protokoll-i-menyn.md) | accepted |
| 0085 | [Lokaler och investeringar, remisser och yttranden och överenskommelser och vårdval blir tre nya slag av spår över tid](0085-lokaler-remisser-och-overenskommelser-som-spar.md) | accepted |
| 0086 | [Alla sidor över tid visar samma år, från poolens första till innevarande](0086-alla-sidor-over-tid-visar-samma-ar.md) | accepted |
| 0087 | [Kanten där två fyllda cellrutor möts är en cellgräns](0087-kanten-mellan-tva-cellrutor-ar-en-cellgrans.md) | accepted |
| 0088 | [Nattkörningen sparar det klara var 15:e minut](0088-nattkorningen-sparar-var-femtonde-minut.md) | accepted (0118 checkar in delarna lokalt och pushar grenen i PR-jobbet) |
| 0089 | [Sökindex över protokollens paragrafer, i Giffås format](0089-sokindex-over-protokollens-paragrafer.md) | accepted (0119 lägger till dokumenten) |
| 0098 | [Regionens fullmäktigemål är ett eget slag, regionmål](0098-regionmal-ar-ett-eget-slag.md) | accepted |
| 0099 | [Inskannade bilder märks som bild, bildytor maskas, och vridna sidor vänds](0099-inskannade-bilder-markas-och-vridna-sidor-vands.md) | accepted (0100 läser säkra rader före bild, och en sida som inte är bild eller tom blir `ointressant`; 0107 ersätter undantaget för `full`) |
| 0100 | [Säkra rader läses, och en sida utan text att lagra märks `ointressant`](0100-sakra-rader-lases-och-resten-ar-ointressant.md) | accepted |
| 0101 | [Statussidan visar andelen känd inläsning](0101-statussidan-visar-kand-inlasning.md) | accepted |
| 0102 | [Täckningen mäts i CI med coverage, och kontrollen faller under ett golv](0102-tackningen-mats-i-ci-med-ett-golv.md) | accepted |
| 0103 | [Text på högkant utan siffror utanför tabellerna gör inte sidans tal obekräftade](0103-hogkant-utan-siffror-ger-bekraftade-tal.md) | accepted (0112 räknar text snett och upp och ned som text på högkant) |
| 0104 | [Webbplatsens skript kontrolleras med ESLint och prövas i jsdom mot ögonblicksbilden](0104-webbplatsens-skript-med-eslint-och-jsdom.md) | accepted (0108 låter CI hålla målen, 0117 checkar in `package-lock.json`) |
| 0105 | [Väg H kalibreras mot textlagersidor innan den får bekräfta tal i poolen](0105-vag-h-kalibreras-mot-textlagersidor.md) | accepted (0116 bekräftar inte ett o som kan vara en nolla, 0138 mäter ett fryst urval) |
| 0106 | [Skannade sidor får väg H:s tal när den lagrade texten har just dem](0106-skannade-sidor-far-vag-hs-tal.md) | accepted |
| 0107 | [Varje version säger vad den kan ändra, och bara de dokument den berör konverteras om](0107-omkonvertering-efter-vad-versionen-kan-andra.md) | accepted |
| 0108 | [CI håller målen i Ren kod för koden, och testerna behåller de högre gränserna](0108-ci-haller-malen-for-koden.md) | accepted |
| 0109 | [Varje källa upptäcker sitt levande och sitt arkiv bakom samma gränssnitt](0109-kallorna-bakom-ett-gransnitt.md) | accepted |
| 0110 | [Diarienumret efter etiketten läses också med förledet två gånger](0110-diarienumret-med-dubblerat-forled.md) | accepted |
| 0111 | [Ett rutnät som inte går ihop till en tabell märker sidan osäker](0111-rutnat-som-inte-gar-ihop-marker-sidan-osaker.md) | accepted |
| 0112 | [Text snett och upp och ned räknas som text på högkant](0112-snett-och-upp-och-ned-som-hogkant.md) | accepted (0136 märker sidan osäker när sådan text ändrar tabellerna) |
| 0113 | [Varje sammanträde med kallelse får sin sida, i alla organ och alla år](0113-varje-sammantrade-med-kallelse-far-sin-sida.md) | accepted |
| 0114 | [Fokusområden står under kommunmålets spår också när budgeten skrev målet på ett annat sätt](0114-fokusomraden-under-ett-omdopt-kommunmal.md) | proposed |
| 0115 | [Hämtningen tar bara https och har tak, stora sidor renderas inte, och nattkörningens gren mergas bara när den ändrar data](0115-sakerhetsgranser-for-hamtning-och-nattkorning.md) | accepted (0117 låser de transitiva beroendena, 0118 tar bort skrivrätten från jobben som läser det hämtade, 0149 släpper igenom `hamtningslage/`) |
| 0117 | [Hela beroendeträdet installeras ur incheckade låsfiler med hashar: `uv.lock` för Python och `package-lock.json` för npm](0117-transitiva-beroenden-installeras-ur-lasfiler.md) | accepted |
| 0118 | [Nattkörningens jobb som läser det hämtade har bara läsrätt, och ett eget jobb pushar grenen](0118-nattkorningens-tolkning-utan-skrivratt.md) | accepted |
| 0116 | [Väg H bekräftar inte en rad med ett o som kan vara en nolla, och facit räknar inte utfyllnad under ett tecken](0116-vag-h-och-ett-o-som-kan-vara-en-nolla.md) | accepted (0138 tar också bort tecken som inte syns ur facit) |
| 0119 | [Dokumenten i sökindexet, och hela texten söks på GitHub](0119-dokumenten-i-sokindexet-och-texten-pa-github.md) | accepted |
| 0133 | [Kommunfilen prövas med kommandot `python -m kommunhandlingar.konfiguration`](0133-kommunfilen-provas-med-ett-kommando.md) | accepted |
| 0136 | [Text som inte står rakt och ändrar tabellerna märker sidan osäker](0136-tecken-som-inte-star-rakt-i-en-tabell.md) | accepted |
| 0137 | [En fil i ett samlingsmöte utan datum i filnamnet står i poolen som saknad, under mötets datum](0137-odaterade-filer-i-samlingsmoten-registreras-som-saknade.md) | accepted |
| 0138 | [Kalibreringen mäter ett fryst urval och läser bara det som syns, och väg H bekräftar inte en siffra före ett snedstreck och en bokstav](0138-kalibreringen-mater-ett-fryst-urval.md) | accepted (307:an kom från kungsbacka.se, se 0139) |
| 0139 | [En omdirigering tillbaka till samma adress med en kaka följs en gång, direkt](0139-kakprovet-foljs-en-gang.md) | accepted |
| 0140 | [Lokalbehoven för hela kommunen står på en egen sida, med budgeten för nya lokaler ur en egen fil](0140-lokalbehoven-for-hela-kommunen.md) | accepted |
| 0141 | [Sammanträdenas sidor länkas till varandra genom beslutens paragrafer, och dagordningen följer kallelsens avsnitt](0141-sammantradenas-sidor-lankas-till-varandra.md) | accepted |
| 0142 | [Interpellationerna följs som ett eget spår, och organets sida visar det som är nytt, pågår och är avslutat](0142-motioner-och-interpellationer-att-folja.md) | accepted |
| 0143 | [Året lokalen ska vara klar läses ur lokalplanens PDF och blir ett eget steg i lokalbehoven](0143-aret-lokalen-ska-vara-klar.md) | accepted |
| 0144 | [Korten länkar till punkten vars beslut steget är, och frågorna följs som interpellationerna](0144-fragor-och-kortens-lank-till-punkten.md) | accepted |
| 0147 | [Inspelningarna står i en fil skriven för hand och länkas från sammanträdets sida](0147-inspelningarna-lankas-fran-sammantradets-sida.md) | accepted |
| 0148 | [Inspelningens textning hämtas av ett kommando och lagras som Markdown bredvid poolen](0148-textningen-lagras-som-markdown.md) | accepted |
| 0149 | [Hämtningsläget skrivs av steg 2 i en egen fil](0149-hamtningslaget-skrivs-av-steg-2.md) | accepted |
