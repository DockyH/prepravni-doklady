![Přepravní doklady. Mobilní prototyp. Python a SQLite.](portfolio-uvod.jpg)

# Přepravní doklady při výpadku spojení

**Co když se fotografie uložila, ale řidiči na telefonu vypadl signál dřív, než dostal potvrzení?** Když zkusí odeslání znovu, v kanceláři má zůstat jediný doklad.

*Anonymizovaná případová studie · první funkční verze v testovacím prostředí*

## Co jsem řešila

Doklady dříve putovaly do kanceláře jako fotografie v chatu. Řidič potřebuje vědět, jestli snímek dorazil. V kanceláři ho potřebují dohledat a zpracovat.

Při návrhu mobilní webové aplikace jsem proto rozdělila postup podle rolí. Řidič vyfotí doklad nebo vybere snímek, zkontroluje čitelnost a odešle ho. Po přijetí uvidí čas a potvrzovací kód. Správce pracuje s přijatými dokumenty a vidí i stav případné druhé kopie. Pokud se kopírování nezdaří, může ho zopakovat bez dalšího focení.

Přijetí originálu a vytvoření záložní kopie jsem v návrhu oddělila. Řidič může dostat potvrzení, i když ještě zbývá vyřešit druhou kopii. Vývoj probíhal s pomocí AI. Při převzetí porovnávám očekávaný výsledek pro obě role.

## Jak poznám správný výsledek

Příklad používá smyšlené označení prvního odeslání **A**. Aplikace si při opakování ponechá stejný identifikátor požadavku. Díky tomu server pozná, že jde o další pokus dokončit stejnou operaci.

| Situace | Očekávaný výsledek |
| --- | --- |
| Požadavek A s první fotkou dorazí dvakrát | Stejný potvrzovací kód, jediný doklad. |
| Oba pokusy dorazí současně | Oba dostanou stejný kód, přibude jediný doklad. |
| Pod označením A přijde jiná fotka | Server odmítne záměnu. Původní doklad zůstane. |
| Uložení originálu se nezdaří | Řidič nedostane potvrzení o přijetí. Po úspěšném opakování vznikne jediný záznam. |

**Kdy může přesto vzniknout duplicita?** Když řidič vybere snímek znovu jako nový doklad, aplikace mu přidělí nový identifikátor. Ochrana při opakování stejného požadavku proto sama neodhalí každou duplicitní fotografii.

## Co se podařilo ověřit

V GitHub Actions prošly všechny čtyři části automatické kontroly. Samostatně se vyhodnocovaly základní kontroly projektu, databáze, přihlášení a nahrávání souborů. Testy příjmu dokladů zahrnovaly uvedené situace i obnovu po přerušení procesu. Běžely s dočasnou databází a testovacími fotografiemi. Pro vzdálené úložiště druhé kopie se použila simulace.

Případ popisuje funkční první verzi v testovacím prostředí před nasazením. Původní kód a interní protokoly zůstávají soukromé.

## Zkuste si rozdíl mezi opakováním a novým záznamem

Pro portfolio vznikl s pomocí AI samostatný [model v Pythonu a SQLite](potvrzeni.py). S běžným Pythonem 3.9 a novějším ho spustíte bez instalace dalších knihoven.

```sh
python3 potvrzeni.py
```

Pět kontrol zahrnuje i dva souběžné pokusy přes oddělená připojení. Nejdůležitější je porovnat první a poslední případ. Stejné označení a obsah vrátí stejný kód. Tentýž obsah pod novým označením vytvoří další doklad. Takovému chování při opakování téže operace se říká **idempotence**.

Model ukládá jen identifikátor a otisk umělých dat do dočasné databáze. Záměrnou chybou napodobí přerušení před dokončením transakce. Nezkouší skutečný fotoaparát, síť, ukládání fotografií ani provozní službu.

[Katalog projektů](https://github.com/DockyH/DockyH/blob/main/katalog.md) · [Hana Dočekalová](https://github.com/DockyH) · [Kontakt](mailto:h.docekalova@docky.cz)
