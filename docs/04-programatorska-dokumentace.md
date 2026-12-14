---
layout: default
title: Programátorská dokumentace
---
# 4. Programátorská dokumentace

## Zdrojový kód
Hlavní výpočetní modul: [noise_canceller/apnc_iiia.py](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01/blob/main/noise_canceller/apnc_iiia.py). V projektu není implementována APNC IIIb 2.

## Veřejné rozhraní
```python
from noise_canceller import APNCConfig, APNCResult, cancel_ecg
result = cancel_ecg(input_signal, APNCConfig(fs=500, nominal_hz=50))
```
Parametry a návratové datové typy jsou uvedeny v technické dokumentaci. Vstupem je jednorozměrné pole konečných numerických hodnot. Výstupem je `APNCResult` s odhadem rušení a reziduem.

## Pseudokód
```text
for each sample d[n]:
    yc, ys = update_second_order_reference_recursions()
    estimate = w0*yc + w1*ys
    e = d[n] - estimate
    pc, ps = update_FORCED_sensitivity_recursions()
    g = w0*pc + w1*ps
    c_next = clip(c + 2*beta*e*g)
    w0_next = w0 + 2*mu*e*yc
    w1_next = w1 + 2*mu*e*ys
    shift_all_delays_and_commit_updates()
```

Zásadní znak opravené IIIa: v citlivostních rekurzích jsou přítomny budicí členy `yc[n-1]` a `ys[n-1]`. Bez nich zůstanou při nulových počátečních stavech citlivosti identicky nulové.

## Komponenty
- `noise_canceller/apnc_iiia.py`: konfigurace, výpočet, validace, kontrola limitu stavů.
- `examples/demo.py`: deterministický modelový příklad a export CSV.
- `tests/test_apnc.py`: test vstupu, potlačení sinusoidy a tvaru výsledku.
- `tests/test_sensitivity.py`: nezávislé konečné diference citlivostního modelu.

## Rozšíření a kontrola změn
Při jakékoli změně rekurzí upravte zároveň matematickou dokumentaci, test citlivostí a validační výsledky. Výchozí testy spustíte:
```bash
python -m unittest discover -s tests -v
```
Nedávejte do veřejné historie repozitáře soukromé záznamy EKG, původní disertaci ani neveřejné patentové podklady.

## Licenční podmínky
Repozitář je veřejně čitelný, ale soubor LICENSE výslovně neuděluje otevřenou licenci. Vlastníka práv a licenční režim musí potvrdit instituce.

[Úvod](index.html) | [Ověření funkčnosti](05-overeni-funkcnosti.html)
