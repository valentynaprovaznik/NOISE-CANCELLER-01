---
layout: default
title: Technická dokumentace
---
# 3. Technická dokumentace

## Architektura a tok dat
Implementační jádro: `noise_canceller/apnc_iiia.py`. Pomocné moduly: `examples/demo.py` a automatické testy `tests/`.

Tok zpracování: diskrétní vstupní signál → dvojice rekurzivních referenčních větví → vážený odhad interference → odečtení od vstupu → výpočet citlivostí a aktualizace koeficientů → další vzorek.

## Matematický model
Pro vstup `d[n]`, společný koeficient rezonátoru `c[n]`, referenční signály `yc[n]` a `ys[n]`:

```text
yc[n] = c[n] * yc[n-1] - yc[n-2]
ys[n] = c[n] * ys[n-1] - ys[n-2]
v[n]  = w0[n] * yc[n] + w1[n] * ys[n]
e[n]  = d[n] - v[n]
```

**Matematicky opravené citlivostní rekurze APNC IIIa:**

```text
pc[n] = yc[n-1] + c[n] * pc[n-1] - pc[n-2]
ps[n] = ys[n-1] + c[n] * ps[n-1] - ps[n-2]
g[n]  = w0[n] * pc[n] + w1[n] * ps[n]
```

Aktualizace:

```text
c[n+1]  = clip(c[n] + 2 * beta * e[n] * g[n], c_min, c_max)
w0[n+1] = w0[n] + 2 * mu * e[n] * yc[n]
w1[n+1] = w1[n] + 2 * mu * e[n] * ys[n]
```

Citlivosti reprezentují derivace vůči **společnému aditivnímu posunu historie koeficientů** při pevných počátečních stavech. Nejde o okamžitou derivaci podle jediného `c[n]` ani o plný gradient uzavřeného adaptivního systému. Frekvenční aktualizace představuje online pseudogradientní pravidlo.

## Inicializace
`c0 = 2*cos(2*pi*f0/fs)`. Referenční harmonické větve se inicializují hodnotami cos/sin pro indexy −1 a −2; citlivosti i amplitudové váhy nulami. Meze `c_min` a `c_max` vymezují zvolený interval frekvenčního odhadu.

Omezení koeficientu je implementační zásah **nad rámec základního odvození** a samo o sobě nezaručuje globální stabilitu rezonátoru s proměnným koeficientem.

## Datové struktury a API
`APNCConfig(fs, nominal_hz, mu, beta, track_span_hz, max_state)`: konfigurace. `cancel_ecg(np.ndarray, APNCConfig) -> APNCResult`: zpracování. `APNCResult` obsahuje pole `cleaned`, `estimated_interference`, `frequency_hz` a souhrnné položky `error_rms`, `converged_samples`. Poslední položka aktuálně udává počet zpracovaných vzorků, nikoliv prokázanou konvergenci.

## Výpočetní vlastnosti
Časová složitost O(N), pomocná paměť O(1) mimo výstupní pole O(N). Není deklarována schopnost práce v tvrdém reálném čase.

## Provenience
Odvození navazuje na APNC IIIa z disertační práce (VUT, 1996), především na buzené derivační rekurze; v historické souhrnné tabulce byly identifikovány rozpory. Disertace a neveřejné EKG záznamy nejsou v repozitáři publikovány.

[Úvod](index.html) | [Programátorská dokumentace](04-programatorska-dokumentace.html)
