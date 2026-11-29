---
name: pankostka-pptx
description: Procesní schémata v PowerPointu (.pptx) - plavecké dráhy podle systémů a společností, barva obdélníku podle vlastníka zboží, legenda vpravo od nadpisu, typy čar (tok procesu, jen informace, přenos dokladů mezi systémy), ikony audia namluvené z poznámek ke slidu (skript namluvit_poznamky.py, hlas Microsoft Jakub, pasti PowerShellu 5.1 a sdílené nahrávky), export slidu do PNG vedle článku přes PowerPoint COM z lokální kopie mimo SharePoint. Navazuje na obecný skill pptx od Anthropicu. Použij, když kreslíš, upravuješ nebo kontroluješ procesní schéma v .pptx, měníš texty v poznámkách, namlouváš audio nebo exportuješ slide do obrázku. S argumentem (cesta k .pptx) zkontroluje schéma a vypíše, co by namluvil; s --make namluví audio z poznámek.
argument-hint: "[<prezentace.pptx> [--make]]"
allowed-tools: Bash(python ${CLAUDE_SKILL_DIR}/scripts/namluvit_poznamky.py *) Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/namluvit_poznamky.py *) Bash(python ${CLAUDE_SKILL_DIR}/scripts/export_slide.py *) Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/export_slide.py *)
---

# PPTX - procesní schémata

Jak kreslit procesní schéma v PowerPointu, aby se dalo číst bez výkladu, namluvit a vložit do článku. Obecnou práci se souborem `.pptx` (čtení, úpravy přes python-pptx nebo XML, tvorba slidů, kontrola vykreslením) popisuje skill `pptx` od Anthropicu (`anthropic-skills:pptx`), načti ho vedle tohoto. Tady jsou jen konvence nad ním.

Argument: `$ARGUMENTS`

## Proč PowerPoint

Schéma procesu se kreslí v PowerPointu, protože ho upraví každý konzultant i zákazník, dá se v něm prezentovat a namluvit. Do článku jde jako obrázek PNG a článek zůstává zdrojem pravdy pro text, viz skill `pankostka-md`. Slide nese obrázek a krátký komentář ke krokům, ne celý popis procesu.

## Rozvržení slidu

`pptx/swimlanes` **Plavecké dráhy podle systémů a společností.** Každá dráha je jeden systém nebo jedna společnost, ve které se krok dělá: zákazník, systémy mimo ERP (e-shop, platební brána, dopravce), ERP prodávající, ERP kupující. Dráha je široký obdélník přes celý slide ve světlém odstínu, vlevo má tmavý štítek s názvem ve stejné barvě. Dráhy jdou shora dolů v pořadí, v jakém je proces potkává, zákazník nahoře.

`pptx/owner-color` **Barva obdélníku kroku podle vlastníka zboží, ne podle dráhy.** Dráha říká, kde se krok dělá, barva obdélníku, komu v tu chvíli zboží patří. Při prodeji mezi společnostmi se tak oddělí dvě otázky, které se jinak pletou: v čím systému doklad vzniká a čí je zboží. Krok, ve kterém vlastnictví přechází, má obdélník napůl v barvě starého a napůl nového vlastníka (přechod gradientu se dvěma zarážkami na 50 %). Krok mimo vlastnictví zboží, třeba platba, dostane barvu toho, komu patří peníze nebo doklad.

Výchozí paleta, kterou drží všechna schémata jednoho projektu stejně:

| Role | Tmavá (štítek, krok) | Světlá (dráha) |
| --- | --- | --- |
| zákazník | `2E7D4F` zelená | `DDF0E3` |
| systémy mimo ERP | `6B6B6B` šedá | `EEEEEE` |
| první společnost, typicky prodávající | `2F4A6D` modrá | `DCE6F5` |
| druhá společnost, typicky kupující | `A82E63` malinová | `F5DCE8` |
| čáry a text | `222222` | |

`pptx/step-numbers` **Krok má číslo, tučný název a jeden řádek popisu.** Obdélník se zaoblenými rohy, bílé písmo, první řádek `<číslo> <název>` tučně, pod ním krátký popis (doklad, kdo účtuje). Čísla kroků odpovídají tabulce kroků v článku, takže se na ně dá odkazovat. Rozhodnutí je bílý kosočtverec s černým obrysem, popisky větví kurzívou u čáry. Krok, který do číslované posloupnosti nepatří (dobírka, bankovní výpis), číslo nemá.

`pptx/legend-top-right` **Legenda nahoře vpravo od nadpisu.** Nadpis procesu je vlevo nahoře, na stejné výšce vpravo od něj legenda: text `Barva obdélníku = čí je zboží:`, za ním malé obdélníky v barvách vlastníků včetně přechodu vlastnictví a nakonec `Barva dráhy = kde se krok dělá.` Pod ní menším šedým písmem jedna věta o typech čar. Legenda nezabírá místo drah a schéma bez ní není čitelné, proto je na každém slidu se schématem.

`pptx/line-types` **Tři typy čar, nic víc:**

| Čára | Význam |
| --- | --- |
| plná černá se šipkou | tok procesu, krok následuje po kroku |
| čárkovaná černá | jen informace (stav platby, notifikace) nebo větev jen v některém případě, třeba jen u dobírky |
| čárkovaná malinová (`A82E63`, dlouhé čárky) | přenos dokladů mezi dvěma ERP, popisek kurzívou v téže barvě |

Barva čáry přenosu je barva cílové společnosti, ve výchozí paletě malinová. Čáry se lámou v pravém úhlu (konektor do pravého úhlu) a nekříží text.

## Audio z poznámek

Ke každému kroku patří ikona audia s krátkým namluveným komentářem. Tooltip ani text v tvaru se nehodí: tooltip se ukáže jen při prezentaci a text v tvaru zaplní schéma. **Zdrojem je text v poznámkách ke slidu, audio se z něj vždy generuje znovu.** Kdo chce komentář změnit, přepíše poznámky a spustí skript, nenamlouvá ručně.

`pptx/audio-shape-name` **Tvar ikony se jmenuje `Audio <název ikony>`**, třeba `Audio 5 Výdejka`. Název tvaru je vidět a mění se v podokně Výběr (Domů -> Uspořádat -> Podokno výběru). Název ikony je číslo a název kroku tak, jak stojí v obdélníku. Ikona leží na pravém horním rohu obdélníku kroku.

`pptx/audio-from-notes` **Text audia je řádek poznámek ve tvaru `<název ikony>: <text>`.** Řádek patří ikoně se stejným názvem. Ostatní řádky poznámek skript ignoruje, mohou tedy nést i obecný komentář ke slidu. Text je mluvená řeč: celé věty, zkratky jen ty, které má slovník výslovnosti, bez šipek a závorek.

`pptx/notes-intro` **Nad řádky audia stojí věta, čím audio vzniká, a odkazuje na skill, ne na cestu ke skriptu.** Prezentace se posílá a kopíruje bez projektu a kdo ji otevře, musí z poznámek poznat, že audio se nenamlouvá ručně a kde je slovník zkratek. Cesta ke skriptu se přesunem rozbije, název skillu zůstává. Znění:

```text
Texty audia. Řádek začíná názvem ikony a dvojtečkou, z textu za ní se audio namluví znovu skriptem namluvit_poznamky.py ze skillu pankostka-pptx, výslovnost zkratek je ve vyslovnost.txt vedle prezentace.
```

`pptx/audio-own-media` **Každá ikona má vlastní nahrávku.** PowerPoint při vložení stejného souboru (stejného obsahu) uloží nahrávku do `ppt/media/` jen jednou a ikony ji sdílejí. Přepsání jedné by pak změnilo všechny. Skript sdílenou nahrávku najde a skončí s chybou. Nová ikona se proto vkládá s jiným souborem než ostatní, třeba s krátkou nahrávkou jejího názvu, a skript ji pak přepíše.

### Vložení ikony

Ikona se vkládá v PowerPointu (Vložení -> Zvuk -> Zvuk v počítači), nebo přes COM:

```powershell
$s = $slide.Shapes.AddMediaObject2($mp3, 0, -1, $left, $top, 20, 20)
$s.Name = 'Audio 5 Výdejka'
$s.MediaFormat.SetDisplayPictureFromFile($ikona)
```

`MediaFormat.SetDisplayPictureFromFile` nastaví vlastní obrázek ikony místo výchozího reproduktoru. Všechny ikony jedné prezentace mají stejný obrázek, PowerPoint ho uloží jen jednou. python-pptx audio vložit neumí, umí jen video.

### Namluvení

Skript `namluvit_poznamky.py` čte `.pptx` jen standardní knihovnou Pythonu, najde ikony `Audio *` s textem v poznámkách, namluví text hlasem Microsoft Jakub přes System.Speech, zrychlí 1,2x a vymění nahrávky v `ppt/media/`. Tvary ani jejich umístění nemění.

```bash
python ${CLAUDE_SKILL_DIR}/scripts/namluvit_poznamky.py <prezentace.pptx> --dry-run
```

`--dry-run` jen vypíše slide, ikonu, nahrávku a text po úpravě výslovnosti. Bez něj nahrávky vymění. Další přepínače: `--slide N` (lze opakovat), `--vyslovnost <soubor>`, `--hlas`, `--tempo`.

Prostředí a pasti:

- **PowerShell 7.** Windows PowerShell 5.1 český hlas Microsoft Jakub nevidí, PowerShell 7 (`pwsh`) ano. Skript proto volá `pwsh`. Hlas musí být nainstalovaný (Nastavení -> Čas a jazyk -> Řeč).
- **ffmpeg** v `PATH`, převádí WAV na mp3 a zrychluje.
- **Soubor nesmí být otevřený v PowerPointu.** Skript přepisuje `.pptx` a otevřená prezentace by změnu při uložení přepsala.
- **Nahrávka musí být mp3.** Jiný formát by po výměně nesouhlasil s typem obsahu v balíku, skript ho odmítne.

`pptx/pronunciation-file` **Projektové zkratky patří do `vyslovnost.txt` vedle prezentace, ne do skriptu.** Syntéza čte zkratku jako slovo, takže `DPH` je třeba přepsat na `dé pé há`. Obecné zkratky (`DPH`, `PDF`, `VS`, `DUZP`) má skript, zkratky společností a systémů projektu jsou v souboru s řádky `ZKRATKA = výslovnost`. Řádek začínající `#` je komentář. Skript soubor `vyslovnost.txt` vedle prezentace najde sám, jiný se předá přepínačem `--vyslovnost`.

## Export do PNG

`pptx/png-next-to-article` **Slide se schématem jde do článku jako PNG vedle článku**, pojmenovaný a popsaný podle `pankostka-md`. Pod obrázkem článek odkazuje na `.pptx` jako zdroj obrázku a říká, že texty audia jsou v poznámkách. Po každé změně schématu se PNG exportuje znovu, jinak článek ukazuje starý stav.

`pptx/export-local-copy` **Exportuje se z lokální kopie mimo složku synchronizovanou se SharePointem.** Soubor ve složce OneDrive nebo SharePointu otevře PowerPoint přes COM jako URL ze SharePointu, tedy poslední nahranou verzi, a export tiše ukáže starý stav. Skript `export_slide.py` proto prezentaci nejdřív zkopíruje do dočasného adresáře:

```bash
python ${CLAUDE_SKILL_DIR}/scripts/export_slide.py <prezentace.pptx> <obrázek.png> [--slide 1] [--width 1600] [--height 900]
```

Výchozí rozměr 1600 x 900 odpovídá slidu 16:9. Skript potřebuje Windows s PowerPointem. PowerPoint, ve kterém má uživatel otevřené jiné prezentace, nechá běžet.

## Argumenty

- Bez argumentu skill jen načte zásady.
- S cestou k `.pptx` zkontroluj schéma. Spusť `namluvit_poznamky.py` s `--dry-run`, přečti tvary a poznámky (postupem ze skillu `pptx`, nebo pohledem na export do PNG v dočasném adresáři) a vypiš neshody s pravidly výše s identifikátorem a návrhem opravy: ikona bez textu v poznámkách, řádek poznámek bez ikony, chybějící úvodní věta k audiu, sdílená nahrávka, chybějící legenda, čára jiného typu, barva obdélníku podle dráhy místo vlastníka. **Nic neměň.**
- S `--make` za cestou, nebo na pokyn slovy jako *namluv poznámky*, spusť `namluvit_poznamky.py` bez `--dry-run`. Pokud článek vedle prezentace odkazuje na PNG z prvního slidu, nabídni jeho nový export.
