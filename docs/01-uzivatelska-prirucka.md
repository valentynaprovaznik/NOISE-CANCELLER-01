---
layout: default
title: Uživatelská příručka
---
# 1. Uživatelská příručka

## Účel
NOISE-CANCELLER-01 je experimentální software pro potlačování úzkopásmové periodické interference v biologických signálech, zejména EKG. Používá matematicky opravenou variantu APNC IIIa s buzenými citlivostními rekurzemi. Nejde o diagnostický zdravotnický prostředek.

## Systémové požadavky
Python 3.10 nebo novější, NumPy 1.24+; pro případný import souborů MAT také SciPy 1.10+. Není nutný specializovaný hardware.

## Instalace
```bash
git clone https://github.com/valentynaprovaznik/NOISE-CANCELLER-01.git
cd NOISE-CANCELLER-01
python -m pip install -r requirements.txt
```

## Demonstrace
```bash
python -m examples.demo
python -m unittest discover -s tests -v
```
Demonstrační skript vytváří syntetický signál se známou interferencí a zapisuje výsledek do CSV.

## Použití jako knihovna
```python
import numpy as np
from noise_canceller import APNCConfig, cancel_ecg

fs = 500
t = np.arange(5000) / fs
signal = 0.2 * np.sin(2 * np.pi * 50 * t)
result = cancel_ecg(signal, APNCConfig(fs=fs, nominal_hz=50))
cleaned = result.cleaned
estimated_noise = result.estimated_interference
```

## Parametry
- `fs`: vzorkovací frekvence v Hz; musí splňovat Nyquistovo kritérium.
- `nominal_hz`: nominální frekvence interference (výchozí 50 Hz).
- `mu`: adaptační krok amplitudových vah (výchozí 0,002).
- `beta`: adaptační krok koeficientu rezonátoru (výchozí 1e-6).
- `track_span_hz`: mez odchylky interního odhadu od nominální frekvence (výchozí ±3 Hz).
- `max_state`: bezpečnostní limit na vnitřní stav.

Výchozí parametry jsou demonstrační, nikoli obecně optimální pro všechna měření.

## Výstupy
`cleaned` obsahuje vstup po odečtení odhadu rušení; `estimated_interference` odhad periodické složky; `frequency_hz` interní výpočet z koeficientu rezonátoru, nikoliv nezávislé měření sítě. `error_rms` je RMS celého výstupu, nikoliv samostatná metrika útlumu interference.

## Omezení
Stabilita a účinnost závisí na délce měření, amplitudovém měřítku a nastavení parametrů. Potlačení složky 50 Hz samo o sobě neprokazuje zachování diagnosticky relevantní morfologie EKG. Překročení limitu stavu vede k výjimce.

[Úvod](index.html) | [Funkční požadavky](02-funkcni-pozadavky.html)
