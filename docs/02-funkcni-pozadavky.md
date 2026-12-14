---
layout: default
title: Analýza funkčních požadavků
---
# 2. Analýza funkčních požadavků

## Úloha a cílové použití
Program má z měřeného biologického signálu odhadovat úzkopásmovou periodickou interferenci a odečítat ji bez externího synchronizovaného síťového referenčního měření. Cílovou skupinou jsou výzkumní pracovníci v digitálním zpracování signálů.

## Funkční požadavky

| ID | Požadavek | Ověření |
|---|---|---|
| F01 | Přijímat konečnou posloupnost reálných čísel a údaj o vzorkování. | Test validace vstupu |
| F02 | Generovat dvě rekurzivní harmonické referenční větve druhého řádu. | Kontrola kódu |
| F03 | Odhadovat interferenci váženým součtem referencí. | Test sinusoidy |
| F04 | Aktualizovat dvě amplitudové váhy a jeden společný koeficient. | Kontrola kódu |
| F05 | Vypočítat buzené citlivostní rekurze opravené IIIa. | Konečné diference |
| F06 | Vrátit zpracovaný signál, odhad rušení a stopu interního odhadu frekvence. | Test rozměrů |
| F07 | Odmítnout vzorkování nevyhovující Nyquistově mezi. | Jednotkový test |
| F08 | Podporovat reprodukovatelnou demonstraci a ověření. | Demonstrační skript |

## Nefunkční požadavky
Sekvenční deterministický výpočet; bez speciálního hardwaru; veřejně kontrolovatelný zdrojový kód; jednoznačné jednotky; rozpoznání numericky neplatných výsledků.

## Akceptační kritéria
Jednotkové testy musí proběhnout bez chyby a demonstrační skript musí vytvořit CSV. Experimentální adaptace na nenominální frekvenci není garantovanou funkcí a hodnotí se samostatně.

## Mimo rozsah
Klinické použití, diagnostika, odstranění veškerých artefaktů, garantované zvýšení kvality každého měření, APNC IIIb 2 či pásmová filtrace adaptační chyby.

[Úvod](index.html) | [Technická dokumentace](03-technicka-dokumentace.html)
