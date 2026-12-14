---
layout: default
title: Programátorská dokumentace
---
# 4. Programátorská dokumentace

**NOISE-CANCELLER-01** · verze dokumentace 1.1 (prosinec 2026).

## 4.1 Určení a technologický základ

Projekt poskytuje kontrolovatelnou referenční implementaci adaptivního digitálního rezonátoru v Pythonu. Používá NumPy pro číselná pole a základní matematické funkce; SciPy je potřeba pouze pro demonstrační či validační načítání MAT souborů. Vlastní filtr není sestaven z knihovního FIR/IIR filtru; referenční rezonátory a adaptační aktualizace jsou explicitně zapsány v kódu.

**Zdroj:** [zdrojový modul výpočetního jádra](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01/tree/main/noise_canceller).

## 4.2 Struktura projektu

| Cesta | Úloha |
|---|---|
| `noise_canceller/__init__.py` | Export veřejného API. |
| Výpočetní modul ve složce `noise_canceller/` | Konfigurace, výpočet a validace adaptivního filtru. |
| `examples/demo.py` | Deterministické vytvoření syntetického signálu a export CSV. |
| `examples/verify_recordings.py` | Volitelný experiment s uživatelem poskytnutými MAT soubory specifického schématu. |
| `tests/test_apnc.py` | Vstupní a funkční jednotkové testy. |
| `tests/test_sensitivity.py` | Matematická kontrola derivační rekurze konečnými diferencemi. |
| `results/real_recordings_metrics.csv` | Souhrn historicky spuštěných interních experimentů; bez veřejných zdrojových EKG. |
| `docs/` | Pět částí veřejné dokumentace a úvodní stránka GitHub Pages. |
| `.github/workflows/pages.yml` | Pracovní postup pro publikaci dokumentace GitHub Pages. |

## 4.3 Veřejné API a datové typy

```python
from noise_canceller import APNCConfig, APNCResult, cancel_ecg

cfg = APNCConfig(
    fs=500.0,
    nominal_hz=50.0,
    mu=0.002,
    beta=1e-6,
    track_span_hz=3.0,
    max_state=1e6,
)
result: APNCResult = cancel_ecg(input_signal, cfg)
```

`APNCConfig` je datová třída s `frozen=True`, tedy konfiguraci nelze po vytvoření měnit přes běžné přiřazení atributů. Metoda `validate()` kontroluje část přípustnosti parametrů.

`APNCResult` obsahuje následující atributy:

| Atribut | Typ | Význam |
|---|---|---|
| `cleaned` | `np.ndarray` | Reziduum `e[n]`; délka N. |
| `estimated_interference` | `np.ndarray` | Odhad `v[n]`; délka N. |
| `frequency_hz` | `np.ndarray` | Frekvenční interpretace interního koeficientu; délka N. |
| `error_rms` | `float` | RMS všech hodnot rezidua. |
| `converged_samples` | `int` | Historicky zavádějící název: skutečně **počet zpracovaných vzorků**, nikoli doložená konvergence. |

Vstup se při volání převádí na NumPy vektor s typem `float`; nesmí být vícerozměrný, obsahovat `NaN`/`Inf` nebo mít méně než čtyři prvky.

## 4.4 Implementační kontrakt a pořadí stavu

Interní proměnné `yc1`, `yc2` znamenají `yc[n-1]`, `yc[n-2]`, podobně `ys1`, `ys2` a citlivostní paměti `pc1`, `pc2`, `ps1`, `ps2`. Všechna rekurzivní vyhodnocení pro jeden vzorek musí používat **stejný dosud neaktualizovaný** koeficient `c`.

Pseudokód odpovídající zdrojovému programu:

```text
initialize reference delay lines from sin/cos(f0)
initialize sensitivities and weights to zero
c := 2*cos(2*pi*f0/fs)

for n in 0 .. N-1:
    yc := c*yc1 - yc2
    ys := c*ys1 - ys2
    v  := w0*yc + w1*ys
    e  := d[n] - v
    pc := yc1 + c*pc1 - pc2        # essential forcing term
    ps := ys1 + c*ps1 - ps2        # essential forcing term
    g  := w0*pc + w1*ps
    next_c  := clip(c + 2*beta*e*g, allowed_interval)
    next_w0 := w0 + 2*mu*e*yc
    next_w1 := w1 + 2*mu*e*ys
    verify finite, bounded state
    write output and interpreted frequency
    shift two-sample delay lines
    set w0,w1,c := next_w0,next_w1,next_c
```

Při čtení kódu si všimněte, že `g` vzniká ze starých vah `w0`, `w1`. Záměna s `next_w0` či `next_w1` by změnila algoritmus.

## 4.5 Ukázka klíčové části zdrojového kódu

```python
yc = c * yc1 - yc2
ys = c * ys1 - ys2
est = w0 * yc + w1 * ys
err = x[n] - est
pc = yc1 + c * pc1 - pc2
ps = ys1 + c * ps1 - ps2
g = w0 * pc + w1 * ps
next_c = float(np.clip(c + 2 * config.beta * err * g, c_min, c_max))
next_w0 = w0 + 2 * config.mu * err * yc
next_w1 = w1 + 2 * config.mu * err * ys
```

Jde o opravenou IIIa s **buzenými citlivostmi**. Tato ukázka není jinou, zjednodušenou metodou.

## 4.6 Příkazy pro vývojáře

Instalace závislostí a kontrola:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m examples.demo
```

Demonstraci spouštějte z kořenového adresáře repozitáře. Skript vytvoří `results/demo.csv`; CSV lze dále zpracovat například v Pythonu, MATLABu nebo tabulkovém editoru.

Volitelné vyhodnocení interních MAT dat, nejsou-li neveřejná data dostupná, se **nespouští**:

```bash
python -m examples.verify_recordings cesta/k/ekg_s11_I.mat cesta/k/ekg_s38_V3.mat --out results/verification_local.csv
```

Schéma MAT souborů musí odpovídat čtečce ve zdroji. Skript nepodporuje obecné formáty EDF, WFDB ani libovolné MATLAB struktury.

## 4.7 Testování a numerické kontroly

Test `test_constant_tone_is_reduced` kontroluje RMS zbývající čisté 50Hz sinusoidy po adaptačním náběhu, nikoliv chybu vůči EKG. `test_reject_invalid_nyquist` prověřuje zamítnutí nevhodné vzorkovací frekvence. `test_shapes` kontroluje rozměr a konečnost interní frekvenční stopy.

Test `test_common_shift_derivative` tvoří nezávislou referenci: postupně prochází předem stanovené koeficienty s malou společnou perturbací `+h` a `−h`, z obou simulací vypočte numerickou derivaci a porovná ji s buzenou rekurzí. Tento test se **nevztahuje** na úplný gradient adaptivní smyčky.

Jednotkové testy nepokrývají všechny hraniční případy (například všechny kombinace nenumerických parametrů, různé délky měření nebo dlouhodobou nestabilitu).

## 4.8 Chybové situace a ladění

- `ValueError`: neplatný vzorkovací interval, chybné adaptační kroky nebo nevhodný vstupní vektor.
- `FloatingPointError`: nekonečný nebo nadlimitní vypočtený stav.
- `ModuleNotFoundError`: chybějící závislost či spuštění mimo kořen repozitáře.

Při ladění ukládejte parametry a minimální syntetický reprodukční příklad. Pokud dochází k divergenci, nejprve zkontrolujte škálu signálu a velikosti `mu`, `beta`. Nelze ji spolehlivě řešit pouze zvýšením `max_state`.

## 4.9 Možnosti rozšíření

Oddělenými budoucími úlohami jsou standardizovaný import biologických dat, verzovaná konfigurace experimentů, benchmarking běhové doby, širší parametrické testy a ochrana před atypickými numerickými případy. Tyto funkce **nejsou vydávány za již implementované**.

Pokud vývojář změní rekurze, musí aktualizovat technický popis, matematický test i validační záznamy. Nepublikujte neveřejná osobní nebo výzkumná data; nepřipojujte dokumenty třetích stran bez ověření práv k jejich zveřejnění.

## 4.10 Práva a omezení užívání

Veřejný zdrojový kód je zpřístupněn pro kontrolu technického řešení. Soubor `LICENSE` neuděluje licenci k modifikaci, redistribuci ani komerčnímu využití; odpovídající rozhodnutí musí učinit vlastník práv. V případě zaměstnaneckého díla je vhodné právní stav ověřit s VUT.

[Úvod](index.html) | [Ověření funkčnosti](05-overeni-funkcnosti.html)
