# Uživatelsky definované formuláře

Doplněk skillu `pankostka-nephrite`. Uživatelsky definovaný formulář (UDF, formulářová šablona z FormBuilderu) mění vzhled editačního formuláře třídy: pořadí a rozložení polí, záložky, popisky, ochranu polí, barvy a dopočtené sloupce navíc. Podrobný popis je v nápovědě Heliosu na stránkách `FormBuilder_-_příručka` a `Šablony_pro_formuláře_-_popis`, viz Dokumentace Heliosu ve `SKILL.md`. Tady je to, co je potřeba k úpravě šablony přímo v databázi.

## Postup od zadání po ostrou

Ověřený postup, jak s uživatelem přestavět formulář. Agent má k databázi jen čtení, zapisuje uživatel nebo správce.

1. **Uživatel založí šablonu ve FormBuilderu** a řekne její číslo (`nephrite/udf-create-in-formbuilder`).
2. **Agent načte XML z testovací databáze**, porovná ho se vzorem (systémová šablona, šablona jiné firmy) a navrhne změny i s výpisem rozložení `udf_layout.py`. Rozsáhlou přestavbu nejdřív odsouhlasit slovy, teprve pak generovat skript.
3. **Agent vygeneruje skript úpravy** skriptem `udf_sql.py` (podmínka na `last_update`, blok vrácení, ověřené literály) a uživatel ho pustí v SSMS.
4. **Agent ověří v databázi**, že uložené XML se shoduje se skriptem, a uživatel pošle snímek formuláře. Iteruje se po malých krocích, každý krok je jeden skript.
5. **Velikost okna** nastaví uživatel formulářovým pohledem (`nephrite/udf-view-settings`), šablona ji neurčí.
6. **Přenos do ostré**: skript se vygeneruje znovu nad ostrou databází (jiné `last_update`, může být jiné číslo šablony), spustí správce a v ostrém Heliosu se uloží a nastaví pohled.
7. **Výsledek se uloží k dokumentaci procesu**, mezikroky se smažou (viz Výsledek).

## Kde je definice

| Tabulka | Třída | Obsah |
| --- | --- | --- |
| `lcs.noris_form_templates` | 983 Šablony formulářů | šablona: `cislo_sablony`, `trida`, `nazev_sablony`, tři XML (`sablona_xml`, `sablona_data_xml`, `sablona_msg_xml`), `parameters` (`FormBuilder=1 TableName=MasterTable` pro hlavičku, `EntriesTable` pro položky), platnost `rozsah_platnosti` a `seznam_poradacu` |
| `lcs.noris_form_views` | 1346 Formulářový pohled | pohled: `master_template` a `entries_template` ukazují na `cislo_sablony`, `grid_ms_net` je uložené rozložení okna (záložky vztahů, splittery), platnost stejně jako u šablony |
| `lcs.noris_defa_form_view` | | implicitní pohled: `pohled` pro třídu nebo pořadač (`trida_nebo_poradac` `T`/`P`, `poradac`) a pro kategorii nebo uživatele (`kategorie_nebo_uzivatel` `K`/`U`) |

Aplikace šablonu zapisuje přes view `lcs.template_form` s triggery `INSTEAD OF`. Tabulka má vlastní triggery, které při změně obnoví cache aplikace (`lcs.set_cache_timestamp`), přepíšou název v `lcs.repository_translate` a při vložení založí práva v `lcs.permissions`.

**Co se zobrazí po zrušení šablony, řídí třída.** Příznak `use_default_template_for_form` v `lcs.noris_classes` (atribut třídy Při zrušení formulářové šablony/pohledu použít výchozí šablonu) určuje, co formulář ukáže, když uživatel v okně výběru šablon nebo pohledů zruší platnost aplikované šablony: `A` vrátí základní (systémovou) šablonu, `N` implicitní pohled podle `lcs.noris_defa_form_view`. Obdobný `use_default_template_for_browse` platí pro přehled. Výchozí hodnota sloupce je `N`, ve starších databázích ale bývají starší třídy nastavené na `A`, takže se hodnota mezi databázemi liší i bez zásahu správce. Kdo zavádí implicitní pohledy, má u třídy počítat s `N`, jinak uživatel po zrušení šablony skončí na systémovém formuláři místo na firemním.

**Formulář platí pro třídu, nebo pro pořadač.** Na šabloně a pohledu omezuje `rozsah_platnosti = 'P'` se `seznam_poradacu` (čísla oddělená čárkou), pro jaké pořadače se vůbec nabízejí. Častější je šablona pro celou třídu a implicitní pohled v `lcs.noris_defa_form_view` nastavený pro konkrétní pořadač, takže každý pořadač otevře jiný formulář. Kdo hledá, jaký formulář uživatel uvidí, čte obě místa.

## Tři XML šablony

| Sloupec | Obsah |
| --- | --- |
| `sablona_xml` | vzhled: `<template>` s `<tab>` (záložky a oddíly) a `<column>` (pole) |
| `sablona_data_xml` | datový zdroj: vlastní SELECT, prázdné znamená datový zdroj systémové šablony |
| `sablona_msg_xml` | texty `fm(<kód>)` v jazycích; FormBuilder do ní kopíruje celý katalog systémové šablony, proto bývá velká |

**XML je case-senzitivní a v kódování UTF-8.** `Name` a `name` jsou dva různé atributy a formulář se s chybnou velikostí písmen vykreslí špatně, aniž by nahlásil chybu.

### Vzhled

- `<tab TabPageLabel="...">` začíná novou záložku formuláře, `<tab>` bez popisku je oddíl v ní, prázdné `<tab/>` je vodorovná čára. `TableColumns` určuje počet sloupců rozložení.
- **Pole, se kterými uživatel nepracuje, se nemažou, ale přesunou na samostatnou záložku** (třeba Nepoužívat). Uživatel je tam pořád uvidí, když je potřebuje dohledat, a aplikace s nimi dál počítá, protože kód se na pole odkazuje jménem. Vzhled té záložky je vedlejší: jednoduchá mřížka o dvou sloupcích bez nadpisů a výplní stačí. Výjimkou je grid položek, viz Šablona položek.
- **Záložka se nesmí jmenovat `UDA`.** Název je vyhrazený jádru, které na ni doplňuje UDA atributy.
- `<column Name="...">` je pole. Povinný je jen `Name`, a ten musí být na formuláři jedinečný.
- **`Name` podle druhu pole:**
  - atribut třídy jménem sloupce (`nazev_subjektu`), vazba jako `<sloupec>_refer` nebo `<sloupec>_nazev`,
  - UDA atribut celým jménem `lcs.<uda_tabulka>.<sloupec>`, u UDA vazby s `_refer` nebo `_nazev` na konci. V šablonách uložených FormBuilderem se objevuje i tvar s podtržítky místo teček (`lcs_uda_<tabulka>_<sloupec>`); fungují oba, při hledání pole v XML hledej obojí,
  - dopočtený sloupec z `sqludfsyntax` s předponou `$udf_`, viz níže,
  - výpočtové pole libovolným jménem s atributem `Expr`.
- Časté atributy pole: `Width` (číslo, `100%`, `Auto`), `ColSpan`, `Height` (jen textarea a obrázek), `Label`, `LabelPos` (`Left`, `Up`, `None`), `ReadOnly`, `Required`, `InputType` (`text`, `checkbox`, `textarea`, `select`, `label`, `string`, `picture`, `button`, `group`, `Placeholder`...), `Values` u checkboxu s jinými hodnotami než `A,N`, `EditMask`, `EditStyle`, `RegisterItemChange`.
- **`Expr`, `Invisible`, `Protect`, `Required` a `FontAndColor` jsou výrazy** v syntaxi .NET `DataColumn.Expression`: `isnull(stav,'') = '1'`, `iif(cena>0,'GoodValue','BadValue')`. Na položkách se na hlavičku odkazuje `Parent.<sloupec>`. Kalíšek ve `FontAndColor` je výraz, takže jeho název musí být v apostrofech: `FontAndColor="'BadValue'"`.
- **Výpočtové pole (`Expr`) dostane jméno, které v repository třídy není**, třeba s předponou `hl_`. Helios si k poli podle jména dohledává popisek a editační styl, a to i z atributu položek téže třídy. Ověřeno: pole `dph_celkem` na hlavičce převzalo masku atributu `lcs.sk_polozka.dph_celkem` a místo čísla zobrazilo text masky `L13;D2;T1;Z1`.
- **Číselný výpočet potřebuje `ExprType="Decimal"`** a masku (`EditMask="L13;D2;T1;Z1"` pro částku), výchozí `ExprType` je `String`.
- **Text bez rámečku, který se má umět schovat**, je pole s `Expr` a `NoBorder="True"`; `InputType="string"` `Invisible` neumí a `RenderAs="string"` vykreslí rámeček.
- **Obrázek (`InputType="picture"`) potřebuje `RegisterItemChange="True"`.** Bez něj vložení většího obrázku shodí klienta.
- `InputType="string"` posílá na klienta prostý text, takže na něm nefunguje `Protect` ani `Invisible`.
- **Popisek `fm(<kód>)` musí mít kód v `sablona_msg_xml`**, jinak se nepřeloží. Nové pole proto dostane buď `Label` prostým textem, nebo kód, který v hláškách šablony už je; ručně přidaný kód je potřeba doplnit do `sablona_msg_xml` ve všech jazycích.

### Rozložení a ColSpan

Pole nemají souřadnice. Oddíl (`<tab>`) je mřížka o `TableColumns` buňkách na řádek (výchozí hodnota z `<template>`, jinak 1) a pole se do ní skládají v pořadí, jak jsou v XML, zleva doprava a po řádcích. **`ColSpan` určuje, přes kolik buněk se pole vykreslí** (výchozí 1). Pole, které se do zbytku řádku nevejde, začne na novém řádku. Poloha pole je tedy dána součtem `ColSpan` všech polí před ním v oddílu.

Proto **každý zásah do oddílu s víc sloupci přeskládá všechna pole za ním**: odebrané pole posune další o buňku doleva, přidané doprava, a změna `ColSpan` jednoho pole posune zbytek oddílu. Jestli je to žádoucí, rozhoduje člověk. Když má rozložení zůstat:

- místo odebraného pole se vloží prázdné místo stejné šířky: `<column Name="placeholder_<něco>" InputType="Placeholder" ColSpan="<původní>"></column>` (`Name` musí být v šabloně jedinečné; starší šablony místo toho používají pole s `InputType="label"`). Ověřeno: placeholder bez `Width` na místě pole s `Width="Auto"` vrátí oddíl do původního rozložení,
- nebo se o uvolněné buňky zvětší `ColSpan` sousedního pole.

`nephrite/udf-no-rowspan` **Pole přes víc řádků (`RowSpan`) ani skupinu se zalomením (`groupcolumn Break`) v hlavičce nepoužívej, i když je dokumentace Heliosu od `FormatVersion` 2 a 3 popisuje jako podporované.** Ověřeno na hlavičce faktury došlé (`FormatVersion="3"`, oddíl se 4 sloupci), kde měla poznámka (`textarea`) stát vpravo vedle dvou řádků s účtem a útvarem (každý `_refer` a `_nazev` s `LabelPos="None"`):

- `RowSpan="2"`: pole se vykreslí, ale druhý řádek vedle se roztáhne na výšku textového pole, protože minimální výška `textarea` je zhruba tři řádky.
- `RowSpan="3"` a třetí řádek z placeholderů (jeden přes dva sloupce, nebo dva po jednom): Helios špatně spočítá buňky, vytlačí `_nazev` druhého řádku o řádek níž a vykreslí ho přes poznámku. Část poznámky se pak ukáže až po kliknutí do ní.
- Skupina (`InputType="group"`) se dvěma řádky přes `Break="True"` a poznámka vedle: první řádek skupiny se roztáhne a každý `groupcolumn` bez `LabelPos="None"` dostane vlastní popisek, u výpočtového popisku jeho technické jméno.

Spolehlivé je jen rozložení po celých řádcích: pole vedle sebe v jednom řádku a víceřádkové pole pod nimi přes celou šířku (`ColSpan` = `TableColumns`) s nastavenou `Height`. Pole přes celou šířku nesmí být širší než ostatní řádky oddílu, jinak formulář dostane vodorovný posuvník.

**Šířka pole (`Width`) je zhruba v pixelech** při 100% měřítku Windows. Kalibrováno jednou podle snímku formuláře a změřením textu písmem klienta (Segoe UI 9 pt přes GDI `GetTextExtentPoint32`), přepočítávat to znovu není potřeba, stačí odhad:

| Co | Odhad |
| --- | --- |
| text s diakritikou, malá písmena | 5,8 px na znak |
| kódy, číslice, velká písmena (`ORG0000250`, `OPT-806/2026`) | 6,6 px na znak |
| okraje pole | +16 |
| ikona vazby u pole `_refer` nebo `_nazev` | +20 |

Pole pro 25 znaků názvu s vazbou tedy potřebuje asi `25 × 5,8 + 16 + 20 ≈ 180`. Délku hodnot ber z dat (hodnota, kterou pokryje zhruba 95 % záznamů, ne nejdelší), u vazby z navázaného číselníku. Popisek s `LabelPos="Left"` zabere vlastní buňku navíc, šířka řádku je tedy součet popisků a polí. Pro Full HD monitor se hodí obsah formuláře široký kolem 1000.

`nephrite/udf-width-palette` **Šířky polí ber z malé palety, ne libovolná čísla:**

| Width | Na co |
| --- | --- |
| 60 | krátký kód (útvar, sklad) |
| 100 | datum, číslo, stav |
| 150 | refer s vazbou (organizace, expozitura, typ ceny), datum s časem |
| 200 | kratší název, doplněk |
| 300 | název |
| 450 | dlouhý název přes dva sloupce, poznámka |

Odhad z dat výše rozhodne, do které šířky pole patří, ne přesné číslo. Formulář pak vypadá srovnaně a formuláře různých tříd si jsou podobné. Mimo paletu zůstávají jen checkboxy a vnitřní pole skupin.

**Pole pod sebou mají stejnou šířku.** Pole v jednom sloupci mřížky oddílu (stejná pozice v řádku) dostanou stejnou šířku, i když by kratší stačila, jinak pravé okraje nelícují. Kde se šířky liší hodně, je lepší pole přesunout do jiného sloupce.

**Popisky zarovnej přes oddíly.** Každý oddíl si šířku buňky popisků počítá sám, takže pole v oddílu s krátkými popisky začínají jinde než v oddílu s dlouhými. `FirstLeftColumnAlignMode="Template"` na `<template>` zarovná první sloupec popisků přes všechny oddíly záložky. Ověřeno, zarovná ale i oddíly, které zarovnané být nemají: vnořená tabulka sazeb DPH a ceny se odsunou doprava o šířku nejdelšího popisku. Takový oddíl se ze zarovnání vyjme atributem `FirstLeftColumnAlignMode="Tab"` na jeho `<tab>`.

**Šířku okna šablona neurčí.** `TotalWidth`, `TotalHeight`, `MasterWidth` a `MasterHeight` na `<template>` jsou návrhové rozměry (standard 984 x 598 okno a 754 x 398 hlavička). Ověřeno: změna `MasterWidth` na 1000 se ve formuláři neprojevila. Skutečnou velikost okna a polohu příček mezi hlavičkou, položkami a vztahy si Helios ukládá do formulářového pohledu (`lcs.noris_form_views.grid_ms_net`) nebo do uživatelského donastavení (`lcs.pohledy_form_user_settings`), v otevření v záložkách (`positionForTabbed`) zvlášť. Obsah širší než okno uživatel uvidí s vodorovným posuvníkem. `lcs.pohledy_form_user_settings` se podle nápovědy ručně neupravuje, nanejvýš se nefunkční záznam smaže.

`nephrite/udf-view-settings` **Velikost okna pro všechny se nastaví formulářovým pohledem.** Po úpravě šablony to udělá člověk v Heliosu, řekni mu postup přesně:

1. Otevřít záznam třídy, aplikovat šablonu hlavičky (a položek), roztáhnout okno a posunout příčku mezi hlavičkou a vztahy, až je vidět celý obsah.
2. Uložit pohled (Editace - Pohledy - Vytvořit pohled) se zaškrtnutím:

   | Volba | Nastavení | Proč |
   | --- | --- | --- |
   | Rozměry okna | ano | uloží velikost okna a polohu příček, kvůli tomu se pohled ukládá |
   | Zveřejnit pohled | ano | pohled je veřejný (`zam_id` 0), jinak ho jako implicitní nepůjde dát ostatním |
   | Umístění okna | ne | poloha na obrazovce závisí na monitoru uživatele |
   | Uložit seznam a pořadí sloupců | ne | zamrazilo by sloupce položek; zapnout jen, když je to účel pohledu |
   | Nastavit jako impl. pohled pro mne | ne | implicitní pohled se nastavuje pro kategorii, ne pro jednoho uživatele |

3. V pořadači Implicitní formulářové pohledy (Správa programu, záložka Konfigurace) dát pohled jako implicitní pro třídu nebo pořadač a kategorii.

Výsledek ověříš v databázi: pohled v `lcs.noris_form_views` má `zam_id = 0`, `master_template` a `entries_template` ukazují na šablony a v `grid_ms_net` je u `SplitterBar_MasterRelations` nová poloha (`positionForTabbed` pro otevírání v záložkách); implicitní pohled je řádek v `lcs.noris_defa_form_view`. Pohled ukazuje na šablonu číslem, takže pozdější úprava XML šablony se v pohledu projeví bez dalšího ukládání (ověřeno). Pohled se ukládá znovu jen kvůli změně velikosti okna nebo příček.

`nephrite/udf-color` **Každý UDF má barvu na několika podstatných polích, navrhni ji rovnou v první verzi.** Formulář vypadá lépe, podstatné je vidět na první pohled a je hned poznat, že jde o vlastní šablonu, ne o výchozí formulář výrobce. Totéž platí pro přehledy. Barva má mít ve všech formulářích stejný význam:

| Kalíšek | Vzhled | Kam |
| --- | --- | --- |
| `BadValue` | sytě růžové pozadí | hlavní údaj záznamu (název, příjmení) nebo pole, které se musí vyplnit; jedno až dvě na formulář |
| `ToProcess` | béžové až hnědé pozadí | s kým nebo s čím záznam souvisí: číslo a název organizace, expozitury, zboží |
| `Success` | zelené pozadí | součty a celkové částky |
| `GroupLabel` | modrý tučný text | nadpis oddílu (`InputType="label"`) |

Hodnota je výraz, proto má uvnitř apostrofy: `FontAndColor="'BadValue'"`. Odstín určuje Helios, ne šablona, a `BadValue` i `ToProcess` jsou na velké ploše výrazné. Barevných polí proto má být málo.

**Další kalíšky** ber z těch, které databáze už používá v jiných šablonách, nebo ze systémových (`BadValue`, `ToProcess`, `GoodValue`, `Success`, `Warning`, `GroupLabel`, `InProcess`). Přehled použitých kalíšků dá regulární výraz `FontAndColor="'([^']+)'"` nad `sablona_xml` všech šablon. Kalíšek s firemním názvem (`Blue_front_protect`) v jiné databázi být nemusí.

`nephrite/udf-layout-check` **U každé úpravy porovnej rozložení oddílů před a po** skriptem `${CLAUDE_SKILL_DIR}/scripts/udf_layout.py`. Nad skriptem úpravy porovná XML z bloku vrácení s novým XML a vypíše jen oddíly, kde se mřížka změnila, řádek po řádku:

```
python ${CLAUDE_SKILL_DIR}/scripts/udf_layout.py <skript.sql>
python ${CLAUDE_SKILL_DIR}/scripts/udf_layout.py <před.xml> <po.xml>
python ${CLAUDE_SKILL_DIR}/scripts/udf_layout.py <šablona.xml>
```

Výpis patří k návrhu úpravy, aby člověk viděl přeskládání dřív, než skript spustí. Skript upozorní i na `ColSpan` větší než `TableColumns` oddílu; takové pole vykreslí na celou šířku oddílu, jak se to v Heliosu skutečně zobrazí, je potřeba ověřit ve formuláři.

### Šablona položek (grid)

Šablona položek (`TableName=EntriesTable`) se vykresluje jako editovatelný grid, typ `EditBrowse`. V XML ho šablona uvedený mít nemusí, doplní ho aplikace; v pohledu je pak u položek `TemplateName=EditBrowse:<cislo_sablony>`. Grid má jediný oddíl s `TableColumns="1"`, takže mřížka, `ColSpan` ani `udf_layout.py` tu nic neřeší. Rozložení řídí jen tři věci:

- **pořadí `<column>` v XML je pořadí sloupců gridu**, zleva doprava,
- **`Width` je šířka sloupce.** Paleta platí i tady, mimo ni zůstává jen `plus_minus` a checkboxy. Grid bývá širší než okno a uživatel ho posouvá vodorovně, takže sloupce, se kterými se pracuje, patří dopředu,
- **`Invisible="True"` sloupec skryje.** Záložky grid nemá, nepoužívaná pole se proto neodsouvají na skrytou záložku jako v hlavičce, ale skryjí se a přesunou za viditelné sloupce.

`nephrite/udf-grid-group` **Skupinu Kč a měna (`InputType="group"`) v gridu `Invisible` neskryje.** Viditelnost jejích polí přepíná aplikace v kódu podle měny dokladu a nastavení v šabloně přebije. Ověřeno: skupiny spotřební daně, rabatu částkou, ceny před slevou nebo vyčíslené slevy se `Invisible="True"` na skupině i na obou jejích polích se v gridu dál zobrazovaly. Skupinu, která v gridu být nemá, je proto potřeba ze šablony vypustit; sloupce v datech zůstanou, jen je grid neukáže. Stejně to řeší i šablony položek jiných firem. Obyčejné pole `Invisible="True"` skryje spolehlivě.

`FontAndColor` obarví buňky sloupce a jde dát i na `groupcolumn`. Na položkách bývá systémový výraz pro neaktivní řádek, `iif(status_dokladu='2','LCS_WH_InactiveEntryAtActiveDocument', '')`. Barva se proto doplní do jeho druhé větve, výraz se nenahrazuje: `iif(status_dokladu='2','LCS_WH_InactiveEntryAtActiveDocument', 'ToProcess')`.

Formulářový pohled ukládá rozložení sloupců položek jen se zaškrtnutým Uložit seznam a pořadí sloupců (`columnsLayout` v `grid_ms_net`). Bez něj se změna pořadí nebo šířek v šabloně projeví hned (ověřeno). Uložené rozložení podle nápovědy přebíjí šablonu, takže s ním by úprava šablony v gridu nebyla vidět.

### Vnořená šablona

`<tab NestedTemplate="/app/...frm.xml">` vloží do formuláře systémovou šablonu ze souboru na aplikačním serveru (typicky tabulka sazeb DPH a finanční údaje dokladu). Ten soubor sdílí všechny formuláře, které ho vkládají, a každý patch Heliosu ho přepíše, takže se neupravuje. Když má část vypadat jinak jen v jedné UDF šabloně, **obsah vnořené šablony se do ní rozepíše** místo odkazu:

- Soubory jsou v adresáři aplikačního serveru `...\App\<modul>\...\Forms\`, často jen zabalené v `Forms.zip` vedle (soubor z `NestedTemplate` jako samostatný na disku být nemusí). Rozbal jen potřebné soubory, do vlastního adresáře.
- **Jména polí a skupin (`group_zaklad1` apod.) zachovej, skupiny nerozbíjej.** Aplikace podle nich v kódu přepíná viditelnost (třeba Kč a cizí měnu) a přepočítává částky, šablona to v XML nemá. Ověřeno na zaokrouhlení: aplikace podle přepínače měny schová pole v Kč, nebo v měně, ať jsou ve skupině, nebo zvlášť. Když má být hodnota vidět vždy a pole zůstat editovatelné, dej do vlastní skupiny skutečné pole a jeho zobrazovací kopii s jiným jménem (`hl_zaokrouhleni_celkem` s `Expr="zaokrouhleni_celkem"`, jen pro čtení) s opačnými podmínkami `Invisible`: skutečné pole je vidět a editovatelné, dokud ho aplikace neschová, pak na jeho místě zůstane kopie. Výpočtové pole samo je vždy jen pro čtení, takže nestačí tam, kde uživatel hodnotu běžně přepisuje.
- Atributy polí (`EditStyle="#dynamic#"`, `EditMask`, `InputType`, `ReadOnly`, `RegisterItemChange`) přenes beze změny, mění se jen rozložení a šířky. Pole, které ve formuláři být nemá, přesuň na skrytou záložku, nemaž ho.
- Popisky `fm(MSGxxx)` odkazují do hlášek vnořené šablony (`Messages` na jejím `<template>`); v hláškách UDF šablony stejný kód může znamenat něco jiného. Nahraď je prostým textem nebo hlášky přenes.
- Rozepsaná kopie už nedostane opravy z patchů, stejně jako `sqlsyntax`. Je to vědomé rozhodnutí a patří do popisu skriptu.

### Dopočtené sloupce

`nephrite/udf-sqludfsyntax` **Sloupce navíc přidávej přes `sqludfsyntax`, ne přes `sqlsyntax`.** `sqlsyntax` nahrazuje celý SELECT formuláře, a když dodavatel při aktualizaci přidá sloupec do systémové šablony, formulář s vlastním `sqlsyntax` přestane fungovat a musí se ručně opravit. `sqludfsyntax` načítá jen sloupce navíc, takže aktualizace systémové šablony ho nerozbije. Obojí v jedné šabloně je chyba.

```xml
<?xml version="1.0" encoding="utf-8"?>
<data Description="MasterTable" xmlns="http://tempuri.org/DataForm.Data.xsd">
    <select>
        <sqludfsyntax>select h.cislo_subjektu, h.cena_celkem cena_celkem
from lcs.sk_hlavicka h
where h.cislo_subjektu = @cislo_subjektu</sqludfsyntax>
    </select>
    <arguments>
        <argument Name="cislo_subjektu" Type="number"></argument>
    </arguments>
</data>
```

- **První sloupec SELECTu je klíč**: `cislo_subjektu` (u nonsubjektové třídy její primární klíč) pro hlavičku, `cislo_objektu` pro položky. Podle něj se řádky spárují s formulářem, do formuláře se nedostane.
- **Argumenty musí sedět se systémovou šablonou** počtem a typem, název se smí lišit. U položek je argumentem pořád číslo hlavičky, takže `where pol.cislo_subjektu = @cislo_subjektu`.
- **Ve vzhledu má sloupec předponu `$udf_`**, v SELECTu ji nemá: alias `cena_celkem` je ve `sablona_xml` `<column Name="$udf_cena_celkem" .../>`.
- Sloupce `$udf_` jsou jen pro čtení, jejich hodnota se do databáze neukládá.
- **SELECT běží při každém otevření formuláře.** Vyhýbej se funkcím po řádcích a dotazům bez indexu, u položek se násobí počtem řádků.
- Ze `sablona_data_xml` se u šablony z FormBuilderu použije jen `sqlsyntax`, `sqludfsyntax` (a jejich varianty `...archive` pro archivní data) a `arguments`. Ostatní se vždy bere ze systémové šablony.

## Úprava šablony v databázi

`nephrite/udf-create-in-formbuilder` **Šablonu zakládá člověk ve FormBuilderu, v databázi se jen upravuje.** Založení přidělí `cislo_sablony` (není `IDENTITY`), založí práva a překlady a nastaví platnost. Úprava hotové šablony je změna XML, a tu jde připravit přesněji než klikáním: hromadné přesuny polí, výrazy, `sqludfsyntax`.

Zápis do `lcs.noris_form_templates` je výjimka z `nephrite/no-write-system` a skript ji uvádí komentářem. Pravidla skriptu:

- **Vždy jedna šablona podle `cislo_sablony`**, nikdy podle názvu ani podle třídy.
- **XML se načte z databáze těsně před úpravou**, ne z dřívějšího výpisu. Šablonu mezitím mohl někdo uložit ve FormBuilderu.
- **`UPDATE` má podmínku na původní `last_update`.** Když šablonu někdo mezi načtením a spuštěním uložil, skript ji nepřepíše a za `UPDATE` vypíše `@@ROWCOUNT` 0.
- **Nad `UPDATE` je `SELECT` současného stavu** (`nephrite/select-before-update`).
- `nephrite/udf-rollback` **Na konci skriptu je zakomentovaný blok vrácení**: `UPDATE` s celým původním XML a původním `last_update`, s podmínkou na `cislo_sablony` i `nazev_sablony`. Spouští se označením řádků uvnitř komentáře. Bez něj se úprava, která formulář rozhodí, vrací jen ručně ve FormBuilderu. Blok musí být v `/* ... */`, aby ho F5 nad celým souborem nespustil; před tím ověř, že XML neobsahuje `*/`.
- **S XML se mění i `last_update = GETDATE()`.** Trigger podle něj aktualizuje evidenci přenosu konfigurace (`lcs.config_transfer_proxy`). Obnovení cache aplikace proběhne při každém `UPDATE` i bez toho.
- **Nový text XML se do skriptu píše celý jako literál `N'...'`**, apostrofy uvnitř zdvojené. Úprava přes `REPLACE` nad uloženým XML tiše nic neudělá, když se hledaný text liší jedinou mezerou.
- **Literál se generuje skriptem a porovná se s databází.** XML se upraví v Pythonu, ověří parserem, a literál vytažený zpět ze souboru se porovná s původním XML: rozdíl smí být jen v zamýšlených řádcích. Zachovej konce řádků (`CRLF`) a nepřidávej ani neubírej mezery. **V Pythonu na Windows zapisuj soubor s `newline=""`**: v textovém režimu se z uloženého `\r\n` stane `\r\r\n` a do šablony by se zapsaly prázdné řádky navíc.
- **Skript platí jen pro databázi, ze které bylo XML načtené.** Stejná šablona má v testovací a ostré databázi jiný `last_update`, často i jiný obsah. Pro ostrou se XML načte z ostré a skript se vygeneruje znovu; podmínka na `last_update` jinak `UPDATE` správně neprovede.
- **Soubor je v UTF-8 bez BOM a SSMS ho může otevřít ve špatném kódování.** Před spuštěním zkontroluj v SSMS text s diakritikou uvnitř XML, jinak se do šablony zapíšou rozsypané znaky.
- **Přesun nebo přidání pole posune sousedy**, viz Rozložení a ColSpan výše. Rozložení před a po se porovná skriptem a po úpravě se formulář v Heliosu otevře a zkontroluje.
- `rozsah_platnosti = 'P'` s prázdným `seznam_poradacu` trigger odmítne a celý `UPDATE` vrátí.
- Skript se nejdřív pustí na testovací databázi, ověří se otevřením formuláře v Heliosu a teprve potom jde do ostré. Po spuštění se v databázi zkontroluje, že uložené XML se shoduje s literálem ve skriptu a že se změnil `last_update`.

```sql
USE [HGFirmaTest24]
GO
-- select cislo_sablony, nazev_sablony, sablona_xml, sablona_data_xml, last_update from lcs.noris_form_templates where 1=1 and cislo_sablony = 10001
-- pankostka: allow nephrite/no-write-system, úprava XML existující UDF šablony založené ve FormBuilderu
UPDATE lcs.noris_form_templates
SET sablona_xml = N'<?xml version="1.0" encoding="utf-8"?>
<template ...>
...
</template>'
, last_update = GETDATE()
WHERE 1=1
AND cislo_sablony = 10001
AND last_update = '2026-01-01 10:00:00.000'

SELECT @@ROWCOUNT AS zmeneno_radku
GO

/* ===== VRÁCENÍ =====
USE [HGFirmaTest24]
-- pankostka: allow nephrite/no-write-system, vrácení úpravy XML UDF šablony
UPDATE lcs.noris_form_templates
SET sablona_xml = N'<?xml version="1.0" encoding="utf-8"?> ...původní XML celé...'
, last_update = '2026-01-01 10:00:00.000'
WHERE 1=1
AND cislo_sablony = 10001
AND nazev_sablony = N'<název šablony>'

SELECT @@ROWCOUNT AS vraceno_radku
GO
===== KONEC VRÁCENÍ ===== */
```

Skript se generuje skriptem `${CLAUDE_SKILL_DIR}/scripts/udf_sql.py` z XML uloženého do souborů. Databázi nečte: původní XML, název, třídu a `last_update` je potřeba načíst těsně předtím. Po zápisu vytáhne literály zpět ze souboru a porovná je se vstupy:

```
python ${CLAUDE_SKILL_DIR}/scripts/udf_sql.py úprava <db> <cislo_sablony> <nazev_sablony> <trida> <last_update> <původní.xml> <nové.xml> <výstup.sql> <popis>
python ${CLAUDE_SKILL_DIR}/scripts/udf_sql.py obnovení <db> <cislo_sablony> <nazev_sablony> <trida> <last_update> <nové.xml> <výstup.sql> <popis>
```

Nové XML se nejjednodušeji sestaví skriptem v Pythonu z původního: jednotlivé `<column>` se přenesou jako text i se všemi atributy a mění se jen to, co se měnit má. Ruční přepis XML ztrácí atributy, které nikdo nečekal.

**Pohled (`lcs.noris_form_views.grid_ms_net`) se ručně neupravuje.** Rozložení okna se změní tak, že se pohled v Heliosu aplikuje, upraví a uloží pod stejným názvem. Implicitní pohled pro pořadač nebo kategorii se nastavuje v Heliosu v pořadači Implicitní formulářové pohledy.

### Přestavba podle šablony jiné firmy

Šablona jiné databáze je vzor rozložení, ne kopie:

- **UDA pole a firemní kalíšky vzoru v cílové databázi nebývají.** Pole ze vzoru se mapují na pole cílové šablony; co chybí, nahradí se nebo vypadne.
- **Vnořenou šablonu ber z cílové šablony, ne ze vzoru.** Vnořená šablona musí mít stejný `FormatVersion` jako hlavní (soubory s `_fv3` patří k `FormatVersion="3"`), vzor ze starší šablony ji může mít v jiné verzi.
- **Kódy popisků `fm(...)` se mezi šablonami liší**, stejný kód v hláškách jiné šablony znamená něco jiného.
- **Každé pole cílové šablony musí v novém XML zůstat**, na Formuláři, nebo na skryté záložce. Kontrola: množina jmen `<column>` a `<groupcolumn>` před a po se liší jen o vědomě přidaná a vypuštěná pole.

## Výsledek

Po přenosu do ostré se k dokumentaci procesu uloží jen výsledek, mezikrokové skripty se smažou: platí jen pro stav databáze, ve kterém vznikly, a postup je zachycený tady. Výsledek jsou dva soubory se stejným názvem, s časovou značkou na začátku podle `last_update` šablony v ostré, aby se řadily podle názvu:

- `RRRR-MM-DD HHMM UDF <cislo_sablony> <nazev_sablony>.frm.xml`: výsledné `sablona_xml`, beze změny konců řádků,
- `RRRR-MM-DD HHMM UDF <cislo_sablony> <nazev_sablony>.sql`: skript obnovení (`udf_sql.py obnovení`) bez podmínky na `last_update`, s podmínkou na číslo, název a třídu šablony. Poslouží k obnovení šablony, kdyby ji někdo rozbil ve FormBuilderu, nebo jako základ pro nasazení do jiné databáze.

Před uložením se ověří, že XML v souboru se přesně shoduje s ostrou databází.

## Jak číst šablonu

XML jsou `nvarchar(max)` a SSMS je v mřížce ořízne. Čti je skriptem do souboru, v Pythonu přes `pyodbc` po jednom sloupci, a teprve soubor otevři. Než šablonu upravíš, porovnej ji se systémovým formulářem třídy (`lcs.nis_tridy.dw_formular`) a s šablonami jiných databází, kde už podobný formulář existuje. Dobře se tak najdou jména sloupců i osvědčené výrazy.
