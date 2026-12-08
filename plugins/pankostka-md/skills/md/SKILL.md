---
name: pankostka-md
description: Zásady psaní dokumentace ve standardním Markdownu nezávisle na editoru (Obsidian, Markra) - čeština bez typografických znaků a bez oslovení čtenáře, odstavec na jednom řádku, kde článek leží, adresář na článek a přílohy v něm, názvy souborů, standardní odkazy místo wikilinků, mrtvé odkazy a obrázky, frontmatter a tagy, callouty, soubor -AI vedle článku a postup, když člověk z článku maže, publikace na web. Použij vždy, když píšeš, upravuješ nebo kontroluješ soubor .md, tedy článek, README.md, CLAUDE.md, úkol nebo jinou dokumentaci. S argumentem (soubor, adresář nebo --changed) zkontroluje soubory proti zásadám a vypíše neshody.
argument-hint: "[soubor | adresář | --changed]"
allowed-tools: Bash(python ${CLAUDE_SKILL_DIR}/scripts/check_md.py *) Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/check_md.py *) Bash(python ${CLAUDE_SKILL_DIR}/scripts/convert_wikilinks.py *) Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/convert_wikilinks.py *)
---

# Markdown - zásady

Jak psát dokumentaci v Markdownu. Dokumentací se rozumí popis repa, jeho částí a know-how kolem něj. Platí i pro instrukce pro AI (`CLAUDE.md`, popisy skillů), s jedinou výjimkou: ty mluví na agenta, takže tykají.

Argument: `$ARGUMENTS`

## Článek

`md/term-article` Soubor `*.md` se nazývá **článek**. Nepoužívej nota, note, poznámka ani artikl. Jeden pojem, ať se dá hledat.

Dokumentace je věcná, krátká a srozumitelná, psaná formálním a profesionálním stylem a s jednotnou terminologií v celém článku.

`md/no-hard-wrap` **Markdown nezalamuj na pevnou šířku.** Jeden odstavec je jeden řádek, jedna odrážka je jeden řádek, ať je jakkoli dlouhý. Zalamování dělá editor. Pevné zalomení jen rozhazuje text a v diffu se kvůli jednomu opravenému slovu přeskládá celý odstavec. Netýká se to bloků kódu, tabulek a nadpisů. Při úpravě stávajícího článku nepřidávej zalomení tam, kde žádné není.

## Jazyk

`md/czech-style` Jak se píše:

- Česky, včetně diakritiky.
- Kratší věty, ne dlouhá souvětí.
- Postponovaný přívlastek, kde se hodí: spíše *konfigurace zakázková* než *zakázková konfigurace*.

### Znaky

`md/keyboard-chars` **Piš jen znaky, které jsou na běžné klávesnici, české i anglické.** Česká diakritika je v pořádku. Nepoužívej dlouhou pomlčku (`—`), polodlouhou pomlčku (`–`), typografické uvozovky (`„ “`), výpustku (`…`) ani znak násobení (`×`). Místo dlouhé pomlčky použij spojovník (`-`), dvojtečku, závorku, nebo větu rozděl na dvě.

Důvod: text musí jít opravit a dopsat přímo v editoru bez vkládání speciálních znaků a musí vypadat stejně jako to, co do něj dopíše člověk.

**Šipka je povolená**, ale přednost má zápis `->`, protože jde napsat z klávesnice. Výjimkou jsou emoji ve funkci markeru, znaky, které jsou obsahem sdělení (ukázka kódu, vzorec, citace), a diagram kreslený znaky, tedy strom nebo schéma.

### Oslovení čtenáře

`md/no-addressing-reader` **Nemluv na čtenáře.** Nepoužívej sloveso ve druhé osobě (*otevřeš*, *uvidíš*, *můžeš*), rozkazovací způsob (*klikni*, *zvol*) ani zájmena *ty*, *tvůj*, *tvoje*. Popis veď zvratným trpným rodem, nebo tak, že podmětem je popisovaná věc. Tedy ne *Článek otevřeš přetažením záložky*, ale *Článek se otevře přetažením záložky*; ne *pro konfiguraci klikni na ikonu A*, ale *Ikona A zobrazí konfiguraci*.

Výjimkou jsou instrukce pro AI (`CLAUDE.md`, popisy skillů), které mluví na agenta.

## Editor

`md/standard-markdown` **Článek se píše ve standardním Markdownu** (CommonMark a GitHub Flavored Markdown), ne v syntaxi jednoho editoru. Tentýž článek se upravuje v Obsidianu i v Markře a čte se i na GitHubu, takže musí vypadat stejně všude. Jak založit a nastavit vault v Obsidianu, řeší skill `pankostka-obsidian`.

`md/rename-in-obsidian` **Článek a přílohu přejmenovávej a přesouvej v Obsidianu.** Obsidian při tom opraví všechny odkazy, které na ně vedou, i odkazy z přesunutého článku. Markra je jen editor: přejmenování ani přesun souboru odkazy neopraví, ověřeno 2026-10-30. V Markře se proto jen píše. Když se soubor přejmenuje nebo přesune jinde (v Markře, v průzkumníku, gitem, skriptem nebo v AI), odkazy se opraví ručně a kontrola `md/no-broken-link` ukáže, co zbylo.

Callout (`> [!typ] Titulek`) je povolený. Obsidian, GitHub i Markra vykreslí jako rámeček typy `note`, `tip`, `important`, `warning` a `caution`. Vlastní typ, třeba `navrh-ai`, má barvu a ikonu jen v Obsidianu z CSS snippetu v `.obsidian/snippets/`, jinde se zobrazí jako obyčejná citace. Nerozbije se, jen ztratí barvu.

Vložení článku do jiného (`![[Článek]]`) standardní Markdown nezná a jiný editor ho vypíše doslova. **Článek se nevkládá, odkazuje se na něj** (`md/no-wikilink`). Proto ani navigační lišta `menu.md` vkládaná do rozcestníku: navigaci dělá strom souborů a rozcestník v `README.md`.

## Kde článek leží

Rozhodovací otázka: **dá se ten text použít i mimo tohle repo?**

| Odpověď | Kam patří |
| --- | --- |
| Ne, popisuje tohle repo nebo jeho objekt | do repa, viz níže |
| Ano, je to obecné know-how | do vaultu s know-how, mimo projekt |
| Je to pravidlo platné napříč repy | do skillu nebo repa se standardy, ne do projektu |

`md/article-location` Rozsah a umístění jsou dvě různé otázky. Uvnitř repa platí:

| Článek je o čem | Kde leží | Příklad |
| --- | --- | --- |
| o celém repu, o vazbách mezi částmi | `docs/` | `docs/Nasazení/Nasazení.md` |
| o jednom objektu, tedy proceduře, tabulce, modulu | v adresáři objektu, spolu s jeho kódem | `20_dim/nsp20DimUcet/nsp20DimUcet.md` |

**Článek pojmenovaný po objektu leží u toho objektu.** Stejná logika jako u kódu: procedura neleží v centrálním `procedures/`, ale ve své vrstvě. Kdo hledá popis procedury, hledá ho tam, kde je procedura. Objekt, který má článek, dostane vlastní adresář a jeho kód leží v něm, viz Adresář článku. Objekt bez článku zůstává souborem ve své vrstvě.

Cenou je, že se články nedají vyjmenovat jedním výpisem `docs/`. `md/readme-index` **Rozcestník v `README.md` proto není volitelný.** Je to jediné místo, kde je vidět, co všechno je zdokumentované.

## Adresář článku

`md/article-folder` **Článek dostává vlastní adresář, jakmile k němu patří příloha** (obrázek, dokument, ukázka, soubor `-TMP`, export do PDF) nebo podčlánek. Všechno, co k článku patří, pak leží v tom adresáři nebo v jeho podadresářích. Dokud k článku nic takového nepatří, zůstává jako samostatný soubor přímo v tematické složce. V kořeni vaultu nebo repa a ve strukturální složce, jako je `docs/` nebo `tasks/`, dostává článek vlastní adresář vždy, bez ohledu na přílohy.

Důvod: článek je celek. Přesune se nebo smaže jako jeden adresář a nezůstanou po něm osiřelé přílohy. Ve společné složce na přílohy nebylo poznat, co patří ke kterému článku.

**Název adresáře je volný**, doporučený je krátký a výstižný: `Obsidian/Obsidian nastavení 🌐.md`. Se článkem se shodovat nemusí. Název článku je česká věta, a kdyby ji adresář opakoval, cesty by byly zbytečně dlouhé a každé přejmenování článku by měnilo i cesty k přílohám. Marker 🌐 na adresáři pravidlo nevyžaduje. Kdo chce mít veřejnost vidět i ve stromu adresářů, udržuje ho ručně.

**Jednotkou je adresář, ne soubor.** V adresáři článku smí ležet víc souborů `.md`: vedle článku poznámky, seznam úkolů, přepisy a jiné pomocné texty. Všechny jsou rovnocenné a platí pro ně stejná pravidla. Na web jde každý podle svého markeru 🌐. **Podadresář, ve kterém leží `.md`, je samostatný článek** a přílohy v něm patří jemu.

Platí to stejně ve vaultu s know-how i ve wiki kostky: článek bez přílohy leží volně v tematické složce, s první přílohou dostává vlastní adresář. V `docs/` a v `tasks/` dostává článek vlastní adresář vždy, viz výjimka výše. Článek o objektu leží v adresáři objektu, třeba plnicí procedury, a s ním i kód objektu: `20_dim/nsp20DimUcet/` obsahuje `nsp20DimUcet.md`, `nsp20DimUcet.sql` a případně skript tabulky. Kód objektu je jeho přílohou, adresář proto vzniká vždy.

Přejmenování článku adresář neovlivní. Přejmenování nebo přesun adresáře se dělá v Obsidianu, který opraví odkazy na články i přílohy v něm, viz `md/rename-in-obsidian`.

Vlastní adresář nedostávají soubory, jejichž jméno a umístění určuje nástroj nebo konvence:

| Soubor | Proč |
| --- | --- |
| `README.md` | titulní strana repa na GitHubu a rozcestník vaultu |
| `CLAUDE.md`, `CLAUDE_Project.md`, `AGENTS.md` | AI je hledá podle jména |
| `LICENSE.md`, `CHANGELOG.md`, `CONTRIBUTING.md` | konvence GitHubu |
| `SKILL.md` a články vedle něj | adresář skillu je jejich adresářem |
| `tasks/tasks.md` | rozcestník úkolů, viz `pankostka-tasks` |
| rozcestník vnořeného vaultu | leží v jeho kořeni, třeba `Wiki<Kostka>/<Kostka>.md` |
| šablony Obsidianu | nejsou to články, ale kostry, složku šablon určuje `.obsidian/templates.json` |

## Přílohy

`md/attachment-own-folder` Příloha je soubor, který článek doplňuje, ale sám článkem není: obrázek, XML vzorek, tabulka, dokument od dodavatele. **Leží v adresáři článku**, obvykle přímo vedle souboru `.md`. Podadresář je povolený, třeba když je příloh hodně, jen v něm nesmí ležet `.md`, jinak je to samostatný článek. Společná složka `Attachments/` v kořeni vaultu nebo v tematické složce se nepoužívá: příloha v ní nepatří žádnému článku.

Leží-li víc článků bez přílohy pohromadě v tematické složce podle `md/article-folder` a jeden z nich přílohu dostane, stěhuje se do vlastního adresáře i s ní. Příloha vedle víc článků bez vlastních adresářů je nejednoznačná a skript ji hlásí jako `md/article-folder`.

Odkaz na přílohu v adresáři jiného článku je dovolený, pokud funguje. Když se ten článek přesune nebo smaže, rozbitý odkaz ukáže `md/no-broken-link`. Kdo chce mít článek nezávislý, dá mu vlastní kopii přílohy.

Pravidlo *dokumentace se píše v Markdownu* mluví o tom, co se píše, ne o tom, co někdo pošle. Přijatý soubor (Word od dodavatele, screenshot, export) je příloha a sám o sobě se do Markdownu nepřevádí. Jakmile se ale stane autoritativním popisem něčeho v repu, **převeď ho na článek**: binární dokument se nedá diffovat, hledat v něm ani publikovat. Po převodu je z něj historický podklad, ne druhý zdroj pravdy. Podklad, který už nemá funkci, dostane sufix `-TMP`, takže zůstane na disku, ale ne v gitu.

Aby přílohy vznikaly na správném místě samy, má Obsidian nastavené `attachmentFolderPath` na `./`, tedy *do stejné složky jako aktuální soubor*. V jiném editoru se vkládání obrázků nastaví stejně, pokud to editor umí, jinak se obrázek přesune vedle článku ručně. Platí to i pro soubory bez vlastního adresáře: obrázek vložený do `README.md` leží vedle něj.

`md/attachment-name` Vložený obrázek pojmenuje Obsidian sám jako `Pasted image 20260727145759.png`, tedy nic neříkajícím číslem. **Přejmenuj ho hned podle obsahu**, třeba `Mapování krok 1.png`. Obsidian si odkaz opraví sám, v jiném editoru se opraví ručně. Jinak se název přílohy nekontroluje, do adresy na webu ho převede slug. Náhledový obrázek pro web se jmenuje přesně jako článek (`Obsidian nastavení.png`), protože ho generátor webu hledá podle názvu.

### Soubory -TMP

Pomocné soubory k článku, tedy testovací dotazy, výstupy měření, podklady, které už neplatí, a export do PDF, leží v adresáři článku se sufixem `-TMP`. Smažou se s článkem a je jasné, k čemu patří. Na pojmenování se nekontrolují, takže PDF může nést název článku.

`md/no-link-to-tmp` **Veřejný článek na soubor `-TMP` neodkazuje.** Soubor není v gitu ani na webu, takže čtenář narazí na mrtvý odkaz. Interní článek odkazovat smí, třeba úkol na výstup měření, protože ho čte ten, kdo soubor má na disku.

**Cokoli, co má `-TMP` v názvu souboru nebo kdekoli v cestě, není v gitu ani na webu.** Rozepsaný článek mimo git proto dostane sufix na adresáři: `Nový článek-TMP/Nový článek.md`. Adresář se sufixem `-TMP` vyřadí i všechno uvnitř. Když má sufix jen soubor článku, přílohy vedle něj se commitnou bez článku. Pravidlo `md/article-folder` proto hlásí obrázek nebo dokument v adresáři, ve kterém jsou jen články `-TMP`.

## Soubor -AI

`md/ai-file` **Článek může mít vedle sebe soubor `<Článek>-AI.md`, který píše AI.** Článek je člověka: krátké shrnutí, rozhodnutí a otázky, které musí vyřešit on. Soubor `-AI` nese všechno ostatní: technický detail, popis skriptů, ověřená fakta, posouzené varianty a odůvodnění. Člověk ho kontrolovat nemusí, takže AI může psát podrobně, aniž by tím zahltila článek.

Důvod: AI produkuje víc textu, než člověk stíhá číst a promazávat. Když je obsah ve dvou vrstvách s jasnými rolemi, kontroluje člověk jen tu krátkou.

- **Zdrojem pravdy je článek.** Když se soubor `-AI` s článkem rozejde, platí článek a soubor `-AI` se opraví.
- **Rozhodnutí jsou jen v článku.** Soubor `-AI` je nanejvýš odůvodňuje. Tím se zúží, co se může rozejít.
- **Odkazují na sebe navzájem.** Článek má jeden řádek s odkazem na soubor `-AI`, soubor `-AI` začíná odkazem zpět a větou, že ho píše AI a při rozporu platí článek. AI před prací na článku otevře i jeho soubor `-AI`.
- **AI píše do souboru `-AI`, článek mění jen minimálně**, tedy o to, co má člověk rozhodnout nebo vědět.
- **Zodpovězená otázka se v souboru `-AI` nahradí odpovědí.** Otázka zmizí a zůstane fakt v sekci, kam patří. Stačí, když člověk odpoví v chatu jednou větou.
- **Soubor `-AI` jde do gitu i na web** podle stejných pravidel jako článek. Veřejný článek proto na soubor `-AI` bez markeru 🌐 neodkazuje, viz `md/no-link-to-private`.

### Úprava článku člověkem

Člověk smí z článku mazat, co nepotřebuje. AI pak porovná článek s předchozím stavem a smazaný obsah, který pro ni má cenu, přesune do souboru `-AI`. Aby nic nezmizelo bez možnosti návratu:

1. **Před úpravou musí existovat předchozí stav.** V gitu je to poslední commit: AI svou změnu článku commituje hned, takže `git diff` po úpravě ukáže přesně to, co člověk smazal. Mimo git (vault na sdíleném disku) uloží AI po každém svém zápisu do článku snímek do `%USERPROFILE%\.claude\snapshots\<vault>\<cesta k článku>`, tedy mimo vault, aby ho sdílený disk nesynchronizoval kolegům. Když snímek chybí, AI ho založí, než člověk začne mazat. Záchranou zůstává historie verzí sdíleného disku (OneDrive, SharePoint).
2. **Člověk upraví článek a řekne, že je hotovo.**
3. **AI porovná článek se snímkem nebo commitem** a navrhne, co kam přesune: fakta a odůvodnění do souboru `-AI`, zbytečné nechá zmizet. Smazané rozhodnutí nepřesune a zeptá se, protože do souboru `-AI` nepatří. Na smazané otázky upozorní zvlášť: nejsou podklad pro AI, ale úkol pro člověka, a ze souboru `-AI` je nikdo nepoloží.
4. **AI přesun zapíše až po odsouhlasení** a pak uloží nový snímek nebo commituje.

Ze souboru `-AI` člověk nemaže. Co z něj smaže, je pryč, protože pod ním už žádná další vrstva není.

## Názvy souborů

`md/file-names` Názvy článků a složek:
| Co | Konvence | Příklad |
| --- | --- | --- |
| **Článek** | jako česká věta: velké první písmeno a vlastní jména, mezera jako oddělovač, **s diakritikou** | `Obsidian nastavení.md` |
| **Článek pojmenovaný po objektu** | přesně název objektu, včetně diakritiky, pokud ji objekt má | `DimZakaznik.md`, `DimÚčet.md` |
| **Adresář článku** | volný, krátký a výstižný, s diakritikou, marker 🌐 volitelně | `Obsidian/` |
| **Složka strukturální** | **anglicky, ASCII**, bez emoji | `docs/`, `tasks/` |
| **Složka tematická** | jako článek, bez emoji | `Účetnictví/` |

Název článku je titulek, proto se píše jako česká věta. Velké písmeno u každého slova je anglický zvyk, v češtině působí cize a o velikosti písmen v adrese webu stejně nerozhoduje, slug ji převede na malá.

Adresář článku je součást článku, ne struktura repa, proto smí mít diakritiku i marker. Složka strukturální je součást uspořádání repa nebo nástroje, složka tematická sdružuje články podle obsahu a čte se jako titulek. Rozhoduje povaha názvu, ne jeho autor: co se objeví v cestě, v adrese nebo v konfiguraci, je struktura; co čte člověk jako titulek, je obsah. Struktura zůstává v ASCII, protože se propisuje do skriptů, příkazové řádky a odkazů na GitHubu, kde diakritika naráží na kódování.

Článek pojmenovaný po objektu smí mít diakritiku, aby šel dohledat podle přesného názvu objektu. Do adresy na webu se diakritika stejně nedostane, slug ji odstraní.

## Odkazy

`md/no-wikilink` **Odkaz na článek je standardní markdownový odkaz s relativní cestou**, ne wikilink `[[...]]`:

```markdown
[Obsidian nastavení](../Obsidian%20nastavení/Obsidian%20nastavení.md)
```

Wikilink je syntaxe Obsidianu. GitHub ho vypíše jako holý text a jiný editor ho nemusí otevřít. Standardní odkaz funguje všude. Pravidlo hlásí i vložení článku `![[...]]`, viz Editor.

- **Mezera v cestě se píše `%20`**, tak odkaz zapíše Obsidian. Funguje i cesta v lomených závorkách `[Text](<../Obsidian nastavení/Obsidian nastavení.md>)`. Diakritika a emoji se nekódují.
- **Text odkazu je název článku**, nebo slova věty, ke kterým odkaz patří.
- **Odkaz vede na článek, ne na nadpis v něm.** Kotva nadpisu má v každém nástroji jiný tvar (Obsidian `#Název%20nadpisu`, GitHub `#nazev-nadpisu`). Výjimkou je odkaz na sekci uvnitř téhož článku.

`md/no-broken-link` **Odkaz míří na existující soubor.** Cenou za standardní odkaz je cesta: přesun nebo přejmenování článku ji rozbije. Obsidian odkazy při přejmenování a přesunu opraví sám, jinde se musí opravit ručně, viz `md/rename-in-obsidian`. Proto skript hlásí každý relativní odkaz a obrázek, jehož cíl neexistuje. Cíl se sufixem `-TMP` neověřuje, ten v gitu není. Číslo řádku za cestou (`../20_dim/nsp20DimUcet.sql:179`) skript ignoruje a ověřuje jen soubor.

**Převod starých wikilinků** dělá skript `convert_wikilinks.py`, jen na výslovný pokyn uživatele. Bez `--make` vypíše, co by změnil, s `--make` to zapíše:

```
python ${CLAUDE_SKILL_DIR}/scripts/convert_wikilinks.py <adresář vaultu> [--make]
```

Cíl hledá jako Obsidian, podle názvu v celém adresáři. Nejednoznačný a neexistující cíl a odkaz na nadpis v témž článku nechá a vypíše jako `ponecháno`, ty se převedou ručně. Odkaz na nadpis jiného článku převede na odkaz na článek. Vloženému obrázku dá prázdný popis, který se doplní podle `md/image-markdown-alt`. Před `--make` musí být změny v gitu commitnuté, aby šel převod porovnat a případně vrátit.

`md/image-markdown-alt` **Obrázek se vkládá jako `![Popis obrázku](soubor.png)`**, ne `![[soubor.png]]`. Popis potřebuje generátor webu i čtečka pro nevidomé.

## Frontmatter

Volitelný. Článek bez frontmatteru je plnohodnotný článek.

| Klíč | Kdy | Význam |
| --- | --- | --- |
| `title` | jen když název souboru nemůže být titulkem | přebije název souboru |
| `slug` | jen když se odvozený název nehodí | přebije název výstupního souboru |
| `tags` | volitelně | témata |
| `date` | volitelně | datum vydání ve tvaru `RRRR-MM-DD` |

`md/frontmatter-keys` **Klíče jsou anglicky, protože je čte nástroj.** Generátor webu [obsidian2html](https://github.com/pankostka/obsidian2html) rozumí `title` a `date`. Starší české klíče `titul` a `datum` ignoruje, takže článek s `datum` dostane na webu datum souboru, které se mění při kopírování i synchronizaci.

`md/title-from-filename` **Titulek je název souboru**, jako v Obsidianu. `title` je výjimka pro technický název, třeba článek pojmenovaný po objektu. **Titulek se nebere z nadpisu `# H1`.** Jediné H1 bývá titulek, ale v článku ze šablony to může být první sekce, třeba `# Popis`, a z textu se to poznat nedá.

**Slug je název výstupního souboru, tedy i adresa na webu.** Odvozuje se z názvu článku: malá písmena, bez diakritiky, mezera na pomlčku. `Obsidian nastavení.md` dá `obsidian-nastaveni.html`.

`md/tag-pascal-case` **Tag se píše v PascalCase**, tedy `Obsidian`, `Markdown`, `PowerBI`, `AI`: každé slovo velkým, bez mezer a oddělovačů. Tak, jak je zapsaný, se zobrazí na webu, takže je to i popisek pro čtenáře.

`md/tag-one-variant` **Jedna varianta na tag.** Obsidian páruje tagy bez ohledu na velikost písmen, takže `#Obsidian` a `#obsidian` jsou pro něj jeden tag a nekonzistence se v editoru neprojeví. Generátor webu je ale porovnává jako řetězce: vzniknou dvě stránky téhož tagu, jedna přepíše druhou a část článků ze stránky tagu zmizí, aniž by to build ohlásil.

## Publikace

Co jde na web, určuje **marker 🌐 na konci názvu článku**, ne frontmatter. Chybějící marker znamená neveřejné. `md/no-link-to-private` Veřejný článek nesmí odkazovat na neveřejný ani na soubor `-TMP`. Než článek označíš markerem, upravíš veřejný článek nebo budeš sestavovat web či PDF, přečti si `publishing.md` v adresáři tohoto skillu (`${CLAUDE_SKILL_DIR}/publishing.md`).

## Co do dokumentace nepatří

`md/no-secrets-generated`

- **Hesla, tokeny, connection stringy s přihlašovacími údaji.** Názvy serverů a databází ano.
- **Vygenerované HTML.** Zdroj je Markdown, HTML se z něj dá kdykoli vyrobit znovu.
- **PDF bez sufixu `-TMP`**, pokud to není vědomá výjimka.

`md/utf8-no-bom` **Článek je v UTF-8 bez BOM**, jako každý textový soubor, viz `pankostka-git`.

## Výjimka z pravidla

Vědomé porušení pravidla zapiš HTML komentářem na řádek nálezu nebo na řádek nad ním. Komentář jmenuje identifikátor pravidla a za čárkou důvod:

```markdown
<!-- pankostka: allow md/no-hard-wrap, adresa po řádcích -->
Firma s.r.o.
Ulice 1
```

Identifikátorů může být víc, oddělených čárkou. **Důvod je povinný**, bez něj skript nález hlásí dál. V náhledu editoru ani na webu komentář vidět není.

## Kontrola

Platí, jen když argument výše není prázdný. Argument je cesta k souboru, k adresáři (prochází se rekurzivně), nebo `--changed` pro soubory, které git hlásí jako změněné nebo nové.

1. **Spusť skript** na mechanická pravidla, s argumentem beze změny:

   ```
   python ${CLAUDE_SKILL_DIR}/scripts/check_md.py $ARGUMENTS
   ```

   Když `python` neexistuje, použij `python3`. Skript spouštěj přes Bash, ne přes PowerShell: v PowerShellu volání padá na chybě `The command line is too long`. Skript vypíše jednu řádku na neshodu ve tvaru `soubor:řádek: [identifikátor] zpráva`, řádek s výjimkou `pankostka: allow` a důvodem nehlásí. Pravidla:
   - `md/utf8-no-bom`: soubor není v UTF-8 bez BOM,
   - `md/keyboard-chars`: zakázané znaky mimo bloky kódu a inline kód,
   - `md/no-hard-wrap`: odstavec, odrážka nebo citace zalomená uprostřed věty, tedy na pevnou šířku,
   - `md/article-folder`: článek leží přímo v kořeni vaultu nebo repa, v `docs/` nebo v `tasks/` a není mezi výjimkami z tabulky v části Adresář článku. Dále obrázek nebo dokument v adresáři bez `-TMP`, ve kterém jsou jen články `-TMP`, protože by se commitnul bez článku, a obrázek vedle článku ve společné tematické složce s dalším článkem bez vlastního adresáře, kde není poznat, komu patří,
   - `md/no-wikilink`: odkaz jako `[[...]]`, s návrhem standardního odkazu, když článek ve vaultu najde, a vložení článku `![[...]]`,
   - `md/no-broken-link`: relativní odkaz nebo obrázek, jehož cíl neexistuje,
   - `md/image-markdown-alt`: obrázek jako `![[...]]`, obrázek bez popisu,
   - `md/attachment-own-folder`: vložený obrázek neleží v adresáři žádného článku, tedy ani v jeho adresáři, ani v adresáři jiného článku (třeba společné `Attachments/`),
   - `md/frontmatter-keys`: klíče `titul`, `datum` a `publish`, `date` mimo tvar `RRRR-MM-DD`,
   - `md/tag-pascal-case`: tag mimo PascalCase (podtržítko na začátku je povolené),
   - `md/attachment-name`: nepřejmenovaný obrázek `Pasted image*`,
   - `md/tag-one-variant`: tentýž tag ve více variantách velikosti písmen,
   - `md/no-link-to-private`: článek s markerem 🌐 odkazuje na článek bez markeru,
   - `md/no-link-to-tmp`: článek s markerem 🌐 odkazuje na soubor nebo článek se sufixem `-TMP`.

   Pravidla `md/tag-one-variant` a `md/no-link-to-private` porovnávají články mezi sebou. `md/tag-one-variant` vidí jen kontrolované soubory, takže je úplný jen při kontrole celého vaultu. `md/no-link-to-private` hledá cíl odkazu v celém vaultu, tedy od nejbližšího adresáře s `.obsidian`. Soubory a adresáře se sufixem `-TMP` skript přeskakuje.

2. **Projdi soubory sám** na pravidla, která skript nepokrývá:
   - `md/no-addressing-reader` a `md/czech-style`: oslovení čtenáře a dlouhá souvětí,
   - **věty na samostatných řádcích bez prázdného řádku mezi nimi**: skript je nehlásí, protože nejde o zalomení na pevnou šířku. Obsidian je zobrazí pod sebou, jiné nástroje je ale mohou spojit do jednoho odstavce. Když jde o samostatné myšlenky, navrhni prázdný řádek mezi nimi nebo odrážky,
   - `md/standard-markdown`: syntaxe jen jednoho editoru, třeba zvýraznění `==text==` nebo komentář `%%...%%`,
   - `md/term-article`: jednotná terminologie a pojem článek,
   - `md/article-location` a `md/readme-index`: umístění článku (`docs/` nebo v adresáři objektu spolu s jeho kódem) a rozcestník v `README.md`,
   - `md/article-folder`: článek s přílohou nebo podčlánkem, který zůstal přímo v tematické složce místo vlastního adresáře, mimo případ, který chytí skript (příloha vedle víc článků bez adresáře),
   - `md/file-names`: název článku a složky podle tabulky Názvy souborů,
   - `md/attachment-own-folder`: příloha, která není obrázek, mimo adresář článku. Odkaz na kód nebo jiný soubor repa, který přílohou není, je v pořádku,
   - `md/tag-pascal-case` a `md/tag-one-variant`: tagy zapsané v textu jako `#Tag`, skript čte jen frontmatter,
   - **výjimky ze zakázaných znaků**: skript hlásí i znak v citaci nebo v diagramu mimo blok kódu, takové hlášení posuď a případně vyřaď.

   Soubor, který skript nahlásil jako mimo UTF-8, nečti a nekontroluj.

3. **Vypiš výsledek** po souborech. U každé neshody `soubor:řádek`, identifikátor porušeného pravidla a konkrétní návrh opravy. Neshody ze skriptu a z vlastní kontroly slouč do jednoho seznamu a u sporných případů napiš, proč jsou sporné. Na konec dej souhrn: kolik souborů, kolik neshod podle pravidel.

4. **Nic neopravuj**, dokud uživatel opravy neodsouhlasí. Přejmenování přílohy nebo článku a přesun článku do vlastního adresáře dělej v Obsidianu nebo s opravou všech odkazů, jinak se rozbijí (`md/rename-in-obsidian`). Po přesunu spusť kontrolu znovu, `md/no-broken-link` ukáže, co zbylo. Při přesunu do adresáře přesuň i přílohy, které článek používá, a oprav cesty k obrázkům. Článek při přesunu nepřejmenovávej a adresáři dej krátký název.

U velkého adresáře nejdřív řekni, kolik souborů kontrola obsahuje, a u více než dvaceti se zeptej, jestli pokračovat, nebo zúžit výběr.
