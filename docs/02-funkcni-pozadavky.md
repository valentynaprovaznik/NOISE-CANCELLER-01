---
layout: default
title: Analýza funkčních požadavků
---
# 2. Analýza funkčních požadavků

**Projekt:** NOISE-CANCELLER-01 · **Předmět:** experimentální předzpracování biologických signálů · **Verze dokumentace:** 1.1 (prosinec 2026).

## 2.1 Vymezení problému

Biologické signály s nízkou amplitudou mohou být při měření zatíženy úzkopásmovou periodickou interferencí. U EKG se často sleduje síťové rušení v okolí 50 Hz. Jednoduchá frekvenční zádrž může ovlivnit i užitečné složky signálu. Cílem řešení je vytvořit výzkumný softwarový nástroj, který modeluje periodickou interferenci rekurzivně generovanými harmonickými referencemi, průběžně upravuje váhy modelu a odhadnuté rušení odečítá.

Tento software je implementací **matematicky opravené APNC IIIa**. Netvrdí úplnou rekonstrukci původní disertace, ani neobsahuje odlišný algoritmus připravovaného vynálezu.

## 2.2 Účastníci a scénáře použití

**U1 – Výzkumník:** má digitalizovaný jednokanálový EKG signál, zná vzorkovací frekvenci, nastaví parametry a získá odhad interference a výstup.

**U2 – Vývojář:** čte zdrojový kód, zjišťuje pořadí rekurzivních aktualizací, používá API a testuje reprodukovatelnost.

**U3 – Ověřovatel výsledku:** spustí automatické testy a syntetickou demonstraci, zkontroluje logiku měření a porovná numerické výstupy s veřejným protokolem.

## 2.3 Funkční požadavky

| ID | Požadavek a předpoklady | Očekávaný výstup | Způsob ověření |
|---|---|---|---|
| F01 | Převzít konečný jednorozměrný numerický signál délky nejméně 4 vzorky. | Vektor zachovávající délku vstupu. | Jednotková kontrola rozměru a hodnot. |
| F02 | Přijmout vzorkovací frekvenci a nominální frekvenci interference. | Inicializované harmonické reference. | Kontrola konfigurace a rekurzí. |
| F03 | Generovat dvě referenční sekvence rekurencí druhého řádu se společným koeficientem. | Stav dvojice referenčních větví. | Inspekce implementace a test sinusoidy. |
| F04 | Vypočítat odhad rušení jako součet referencí vážených koeficienty. | `estimated_interference`. | Ověření identity `cleaned = input − estimated_interference`. |
| F05 | Aktualizovat dvě amplitudové váhy podle chyby odhadu. | Aktualizovaný stav vah pro další vzorek. | Kontrola rovnic a experimentu. |
| F06 | Vypočítat buzené citlivostní rekurze opravené APNC IIIa. | Pomocný pseudogradientní člen. | Konečné diference při společném posunu historie koeficientů. |
| F07 | Aktualizovat společný koeficient rezonátoru v povoleném intervalu. | Nový koeficient a interní frekvenční stopa. | Kontrola kódu; test mezí a konečnosti. |
| F08 | Vrátit reziduum, odhad rušení a stopu interního koeficientu převedeného do Hz. | Struktura `APNCResult`. | Test tvarů výstupů. |
| F09 | Odmítnout konfiguraci porušující nastavené Nyquistovo omezení nebo záporné adaptační kroky. | `ValueError`. | Jednotkový test pro nevhodné `fs`. |
| F10 | Zastavit výpočet při nadlimitním či nekonečném vnitřním stavu. | `FloatingPointError`. | Kontrola větve v kódu; automatizované pokrytí všech režimů dosud není zajištěno. |
| F11 | Poskytnout reprodukovatelný syntetický příklad a zápis tabulky CSV. | `results/demo.csv` po spuštění příkladu. | Ruční spuštění demonstrace. |
| F12 | Podporovat oddělené vyhodnocení na uživatelem poskytnutých MAT datech konkrétního schématu. | Tabulka chyb a frekvenční odchylky. | Skript `examples/verify_recordings.py`, vyžaduje neveřejná data a SciPy. |

**Poznámka k průkaznosti:** F01–F12 popisují požadavky na aktuální implementaci; ne všechny větve mají samostatný automatický test. Matici důkazů uvádí kapitola 5.

## 2.4 Nefunkční požadavky

| ID | Oblast | Požadavek | Omezení |
|---|---|---|---|
| N01 | Reprodukovatelnost | Deterministický sekvenční průchod pro stejné vstupy, prostředí a parametry. | Výsledky mohou drobně kolísat s numerickou platformou. |
| N02 | Transparentnost | Čitelný Python kód a explicitní technický popis pořadí aktualizací. | Neposkytuje automatický formální důkaz stability. |
| N03 | Přenositelnost | Python a běžné numerické knihovny bez specializovaného hardwaru. | Není testováno na všech OS a verzích Pythonu. |
| N04 | Datová integrita | Výstupní pole mají délku N a původní vstup se při výpočtu nemění. | Výpočet vytváří vlastní číselné pole. |
| N05 | Numerická kontrola | Detekovat nekonečné hodnoty vstupu a nadlimitní stavy. | Stanovený limit je praktický, nikoli stabilitní záruka. |
| N06 | Bezpečnost a soukromí | Veřejná demonstrace pracuje jen se syntetickými daty. | Skutečná data nejsou součástí repozitáře. |
| N07 | Dokumentace | Veřejná příručka, požadavky, technický popis, programátorský popis a validace. | Licenční podmínky určuje držitel práv. |
| N08 | Výkon | O(N) čas a O(N) prostor na uložené výstupy. | Není specifikován ani ověřen časový limit v reálném čase. |

## 2.5 Rozhraní, vstupy a výstupy

**Vstup:** `cancel_ecg(input_signal, config)`, kde `input_signal` je jednorozměrná posloupnost hodnot převoditelných na `float`. Parametry `APNCConfig` jsou uvedeny v kapitole 1.

**Výstup:** `APNCResult` se třemi poli délky N, jednou RMS hodnotou a polem `converged_samples`. Poslední položka aktuálně označuje **počet zpracovaných vzorků**, a navzdory názvu není indikátorem konvergence.

**Jednotky:** čas v sekundách; frekvence v Hz; amplituda a RMS ve stejných jednotkách jako vstup; adaptační kroky jsou numerické parametry závislé na škále signálu.

## 2.6 Akceptační scénáře

**A1 – Syntetické rušení 50 Hz:** Při výchozím nastavení na konečné harmonické zkušební sekvenci musí funkce vrátit konečné hodnoty a splnit příslušný test redukce sinusoidy.

**A2 – Nesprávné vzorkování:** Při příliš nízkém `fs` musí program výpočet odmítnout.

**A3 – Algebraická korektnost citlivostí:** Na koeficientové sekvenci s pevným počátečním stavem musí buzená citlivost souhlasit s derivací určenou centrální konečnou diferencí v toleranci dané automatickým testem.

**A4 – Reprodukovatelnost:** Příkaz `python -m examples.demo` musí vytvořit CSV; testy `unittest` jsou oddělené od klinického hodnocení.

**A5 – Skutečné EKG:** Výsledky z neveřejných čtyř záznamů lze ověřovat pouze s příslušnými zdrojovými daty. Veřejný souhrn není náhradou nezávislé replikace.

## 2.7 Výslovně nepožadované vlastnosti

Program není certifikovaným zdravotnickým softwarem. Nepodporuje vícesvodovou společnou adaptaci, automatické určení všech typů rušení, práci se streamem v reálném čase, garanci zachování QRS/ST/T morfologie ani všeobecně robustní sledování nenominální frekvence. APNC IIIb 2 a pásmová filtrace adaptační chyby nejsou součástí tohoto výsledku.

## 2.8 Kritéria změnového řízení

Rozšíření veřejného rozhraní vyžaduje úpravu příručky a testů. Změna adaptačních rekurzí vyžaduje nový matematický rozbor a regresní experiment. Každý veřejný validační údaj musí být svázán s konkrétním kódem, parametry, definicí metriky a původem dat. Publikace nesmí zahrnovat neveřejné záznamy ani nechráněné výsledky určené pro případnou patentovou přihlášku.

[Úvod](index.html) | [Technická dokumentace](03-technicka-dokumentace.html)
