---
layout: default
title: Uživatelská příručka
---
# 1. Uživatelská příručka

**NOISE-CANCELLER-01 — Software pro adaptivní potlačování rušení v biologických signálech**

Verze dokumentace: 1.1 · prosinec 2026 · výzkumný software, nikoliv zdravotnický prostředek.

## 1.1 Účel, princip použití a cílová skupina

Program slouží k experimentálnímu předzpracování jednorozměrných digitalizovaných biologických signálů s úzkopásmovou periodickou interferencí. Typickým příkladem je interference elektrické sítě o nominální frekvenci 50 Hz v EKG. Algoritmus **APNC IIIa – matematicky opravená varianta** odhaduje periodickou složku ze samotného vstupu a tento odhad odečítá. Nevyžaduje samostatně naměřenou síťovou referenci.

Primární uživatel: pracovník výzkumu a vývoje se znalostí vzorkování a digitálního zpracování signálů. Program neprovádí klinickou interpretaci, diagnostiku, detekci arytmií ani automatickou kontrolu zachování morfologie EKG.

## 1.2 Co program umí a co neumí

- Zpracovává konečný **jednokanálový** vektor reálných čísel; vícesvodové EKG je nutno zpracovat po jednotlivých svodech.
- Konstruuje odhad úzkopásmové periodické interference a vrací reziduální signál.
- Zpřístupňuje vektor odhadnuté interference a interní časový průběh parametru převedeného na frekvenci.
- Umožňuje nastavit nominální frekvenci, adaptační kroky a meze aktualizace koeficientu.
- Obsahuje příklad na **syntetickém EKG podobném** průběhu a automatické testy.

Program **negarantuje** požadovaný útlum pro každý záznam, výstup v absolutních fyzikálních jednotkách, stabilitu při libovolných parametrech ani účinnost pro libovolně kolísající frekvenci. Nejde o univerzální odstraňovač pohybových nebo elektrodových artefaktů.

## 1.3 Instalace

Požadavky: Python 3.10+; knihovna NumPy a pro práci s MATLAB MAT soubory také SciPy. Uvedené minimální verze jsou v souboru `requirements.txt`. Výpočet nevyžaduje GPU ani specializovaný hardware.

```bash
git clone https://github.com/valentynaprovaznik/NOISE-CANCELLER-01.git
cd NOISE-CANCELLER-01
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Na Windows se prostředí aktivuje příkazem `.venv\Scripts\activate`. Příkazy se spouštějí **z kořenového adresáře repozitáře**; projekt není distribuován jako instalovatelný balíček PyPI.

## 1.4 První spuštění: reprodukovatelná demonstrace

```bash
python -m examples.demo
```

Skript vytváří 10sekundový syntetický průběh připomínající EKG se vzorkováním 500 Hz; přidá sinusovou interferenci 50 Hz a zavolá filtr. Výsledky uloží do `results/demo.csv` (tento soubor vznikne až po spuštění příkladu). Jde o výukový model, nikoli referenční databázi skutečných EKG.

Změna parametrů:

```bash
python -m examples.demo --fs 500 --duration 10 --noise-hz 50 --mu 0.002 --beta 0.000001 --out results/demo.csv
```

Z demonstračního skriptu lze zjistit chybu vůči **syntetickému známému čistému průběhu**. Není správné přenášet takto získaný výsledek na klinická data.

## 1.5 Použití pro vlastní vektor

```python
import numpy as np
from noise_canceller import APNCConfig, cancel_ecg

fs = 500.0
time = np.arange(5000) / fs
measured_signal = 0.1 * np.sin(2 * np.pi * 50 * time)
config = APNCConfig(fs=fs, nominal_hz=50.0, mu=0.002, beta=1e-6)
result = cancel_ecg(measured_signal, config)

filtered = result.cleaned
estimated_noise = result.estimated_interference
internal_frequency = result.frequency_hz
print(result.error_rms)
```

Vstupní amplituda může být vyjádřena v jednotkách původního měření; parametry `mu` a `beta` však závisejí na amplitudovém měřítku. Při zásadní změně jednotek (například z V na mV) nelze bez dalšího ponechat stejné numerické nastavení.

### Načtení dat MATLAB MAT

Soubory MAT nemají jednotnou strukturu. Příklad pro vaše interní soubory, které obsahují strukturu `ekg` s poli `signal` a `fvz`, je ve skriptu [`examples/verify_recordings.py`](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01/blob/main/examples/verify_recordings.py). Tento formát **není obecný importér všech MAT souborů**.

## 1.6 Parametry konfigurace

| Parametr | Výchozí hodnota | Význam a upozornění |
|---|---:|---|
| `fs` | povinný | Vzorkovací frekvence [Hz]. |
| `nominal_hz` | 50.0 | Výchozí střed frekvence modelované interference [Hz]. |
| `mu` | 0.002 | Krok LMS aktualizace dvou amplitudových vah. |
| `beta` | 1e-6 | Krok pseudogradientní aktualizace koeficientu rezonátoru. |
| `track_span_hz` | 3.0 | Interval převodu koeficientu do frekvenčního pásma ±3 Hz kolem `nominal_hz`. |
| `max_state` | 1e6 | Absolutní mez kontrolovaných interních stavů. |

Platí `fs > 2*(nominal_hz + track_span_hz)` a `nominal_hz > track_span_hz > 0`. Hodnoty `mu` a `beta` musí být nezáporné. Doporučené nastavení pro konkrétní záznam **nebylo systematicky optimalizováno**. Příliš velký krok může vést k numerické nestabilitě.

## 1.7 Návratové hodnoty a interpretace

| Položka | Datový typ | Interpretace |
|---|---|---|
| `cleaned` | NumPy vektor délky N | Rozdíl mezi vstupním signálem a odhadem interference. |
| `estimated_interference` | NumPy vektor délky N | Odhad periodické složky v jednotkách vstupu. |
| `frequency_hz` | NumPy vektor délky N | Převod aktualizovaného koeficientu rezonátoru na nominální frekvenční interpretaci. Nejde o přímé měření síťové frekvence. |
| `error_rms` | float | RMS celého `cleaned`; není sám o sobě měřítkem útlumu rušení. |
| `converged_samples` | int | **Historicky nevhodně pojmenovaná** položka: aktuální implementace zde vrací počet zpracovaných vzorků, nikoliv okamžik nebo počet vzorků prokázané konvergence. |

## 1.8 Doporučený experimentální postup

1. Zjistěte vzorkovací frekvenci, délku signálu, jednotky amplitudy a očekávanou frekvenci interference.
2. Zachovejte kopii nezpracovaného signálu. U syntetických testů uchovejte také známý čistý referenční průběh.
3. Spusťte zpracování s dokumentovanými parametry; zaznamenejte verzi kódu či commit SHA.
4. Porovnejte průběhy v časové oblasti a spektra před/po zpracování. Zkontrolujte i případné změny mimo interferenční pásmo.
5. Útlum kvantifikujte pouze při odpovídající definici metriky. Pokud znáte čistou referenci `s`, lze spočítat RMSE před/po přidání rušení; bez reference nelze totožnou metriku poctivě vyhodnotit.
6. Zopakujte analýzu pro další úseky a úrovně interference. Oddělte vliv náběhu adaptace (v dokumentovaných testech byl často vynechán úvodní úsek 2 s).

## 1.9 Chybové stavy a řešení problémů

| Projev | Pravděpodobná příčina | Ověření nebo náprava |
|---|---|---|
| `ValueError` | Málo vzorků, vícerozměrný vstup, NaN/Inf, nevhodné `fs`. | Ověřte rozměr, konečnost, minimálně čtyři vzorky a Nyquistovo omezení. |
| `FloatingPointError` | Některý stav překročil mez `max_state` nebo není konečný. | Zkontrolujte jednotky amplitudy, kroky `mu`, `beta` a spektrální obsah. |
| Slabé potlačení 49 Hz | Nedostatečné nebo nevhodné nastavení adaptace. | Proveďte samostatnou parametrickou studii; frekvenční sledování není garantováno. |
| `ModuleNotFoundError` | Není aktivní prostředí nebo se příkaz spouští mimo kořen projektu. | Instalujte závislosti a spusťte příkaz z kořenového adresáře. |

## 1.10 Bezpečnost dat a právní režim

Nevkládejte do veřejného repozitáře pacientská data ani neveřejné soubory disertace. Data pro výzkumné zpracování musí mít odpovídající právní titul a režim ochrany. Zdrojový kód je veřejně čitelný, ale **není tím automaticky udělena open-source licence**; viz soubor `LICENSE` a rozhodnutí vlastníka práv.

[Úvod](index.html) | [Analýza funkčních požadavků](02-funkcni-pozadavky.html)
