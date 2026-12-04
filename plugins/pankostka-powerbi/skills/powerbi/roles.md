# Role a zabezpečení

Doplněk skillu `pankostka-powerbi`.

Role sémantického modelu jsou v `definition/roles/<Role>.tmdl`, jeden soubor na roli, plus `ref role` v `model.tmdl`.

## Pojmenování

`powerbi/role-name` **Role se jmenuje podle skupiny v AD nebo Entra, kterou zastupuje, jedna skupina je jedna role.** Název je `Role` a za ním významová část názvu skupiny bez technického obalu AD (prefixů, podtržítek a pomlček): PascalCase, bez diakritiky, jednotné číslo. Skupina `_PBI-CM-Finance` má roli `RoleCMFinance`, skupina `_PBI-GS-Management` roli `RoleGSManagement`. V holdingu, kde se skupiny zakládají po společnostech a používají napříč modely, z toho vyjde `Role<Společnost><Skupina>`. `<Skupina>` je okruh uživatelů, obvykle útvar (`Finance`, `Obchod`) nebo úroveň (`Management`, `Users`). Kde se skupiny zakládají pro jeden model (`PBI-Prodej-User`), vyjde `Role<Model><Skupina>`, tedy `RoleProdejUser`. Prefix `Role` je systémová věc, tedy anglicky. Microsoft žádnou konvenci nemá.

Proč ne přesně název skupiny: model nemá být svázaný s konvencí pojmenování v AD, přiřazení v Service drží objekt skupiny, takže přejmenování skupiny v AD roli nerozbije, a z modelu není vidět přesný název skupiny. Proč ne jméno modelu v názvu, když skupina k modelu nepatří: role žije uvnitř modelu a Service ji ukazuje u něj. Stejný název role v několika modelech je naopak výhoda, fulltext přes repa ukáže všechny modely, kde má skupina přístup. Název role se v TMDL musí obalit apostrofy, pokud obsahuje mezeru, tečku, dvojtečku nebo rovnítko, proto jedním slovem.

Dvě skupiny se stejným omezením mají každá svou roli se stejnými filtry. Až se jejich práva rozejdou, upraví se jen jedna role a v Service se nic nepřeřazuje.

Členství se nepřiřazuje jednotlivcům, vždy **bezpečnostní skupinou** v AD nebo Entra. Nastavuje se v Power BI Service u **sémantického modelu** (ne u reportu), v nabídce Security.

## Na co si dát pozor

- **Přejmenování role ruší přiřazení skupin.** Service drží členství u role podle jména, po nasazení přejmenované role se musí naklikat znovu. Jméno se má vybrat napoprvé.
- **Členství v rolích se sčítá.** Kdo je ve dvou skupinách, vidí sjednocení obou rolí. Člen užší skupiny (`_PBI-CM-Finance`) proto nesmí být zároveň v širší (`_PBI-CM-Management`), jinak omezení nezabere.
- **Model s rolemi potřebuje i roli bez omezení.** Uživatel s právem Viewer, který není v žádné roli, dostane při otevření chybu. Kdo je ve workspace Admin, Member nebo Contributor, RLS i OLS obchází a roli nepotřebuje. Proto se testuje přes *Test as role*, ne otevřením reportu na sobě.
- `powerbi/rls-not-ols` **Pokud uživatelé chodí do modelu Excelem, omezuj přes RLS, ne OLS.** OLS objekt odstraní z metadat a kontingenční tabulka, která na něj odkazuje, spadne s chybou. RLS jen odfiltruje řádky: tabulka i míry zůstanou v seznamu polí a vrátí prázdno, sešit dál funguje. Zneviditelnění celé faktovky se pak píše jako `tablePermission Fact<Entita> = FALSE()`.
- **RLS na sdílenou dimenzi omezí všechny faktovky, které na ní visí.** Když má omezení dopadnout jen na jednu faktovku, patří filtr přímo na ni.
- **Dynamická RLS** přes `USERPRINCIPALNAME()` a mapovací tabulku má smysl teprve tehdy, když se právo liší osoba od osoby. Pro pravidlo platné celé skupině stačí filtr přímo v roli. Kdyby na ni došlo, patří ručně udržovaná data do konfigurační tabulky v databázi a mapovací tabulka do modelu **odpojená** (bez vazby, filtr se čte v DAX). Obousměrné vazby kvůli RLS nezaváděj. Mapovací tabulka potřebuje vlastní filtr na `USERPRINCIPALNAME()`, jinak z ní každý přečte seznam všech uživatelů.
- **Dotaz pod přihlášeným uživatelem závisí na jeho rolích.** Když míra z faktovky schované přes RLS vrátí prázdno, nemusí to být chyba modelu.

**Exportované sešity RLS nechrání.** Hodnoty napočtené v cache kontingenční tabulky zůstávají v souboru bez ohledu na role, takže hotové `.xlsx` předané uživateli je plnohodnotná kopie dat.
