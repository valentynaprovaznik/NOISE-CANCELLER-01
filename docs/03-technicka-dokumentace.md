---
layout: default
title: Technická dokumentace
---
# 3. Technická dokumentace

**NOISE-CANCELLER-01:** matematicky opravená implementace APNC IIIa pro experimentální potlačování periodického rušení v biologických signálech. Verze dokumentace 1.1 (prosinec 2026).

## 3.1 Účel technického řešení

Digitálně vzorkovaný biologický signál `d[n]` je v modelu považován za součet neznámého užitečného signálu `s[n]` a úzkopásmové interference `i[n]`, případně dalších složek, které se cíleně neodstraňují:

```text
d[n] = s[n] + i[n]
```

Úkolem výpočetního jádra je vytvořit adaptivní odhad `v[n]` periodické interference a odvodit reziduum `e[n]=d[n]-v[n]`. **Odhad není rozkladem signálu s matematickou garancí jedinečnosti:** část užitečného EKG spektra může ležet blízko rušivé frekvence.

## 3.2 Architektura

```text
  vstup d[n] ---------------------------(+)-> e[n] -> cleaned
                                          ^
                                          |
                                          (-)
                                         v[n]
                                          ^
                           vážená dvojice referencí
                          /                     \
                   yc[n], w0[n]             ys[n], w1[n]
                          \                     /
                        společné c[n]; rekurze II. řádu
                                        |
                         buzené citlivosti pc[n], ps[n]
                                        |
                         pseudogradientní aktualizace c
```

Architektura obsahuje jediný průchod vzorky. Nejsou potřeba FFT, externí síťový referenční kanál ani specializovaný digitální signálový procesor. Tato implementace používá běžné operace NumPy a Python, ale samotnou vzorkovou smyčku realizuje v Pythonu.

## 3.3 Definice veličin

| Symbol | Význam |
|---|---|
| `n` | Index diskrétního vzorku. |
| `d[n]` | Vstup s interferencí. |
| `yc[n]`, `ys[n]` | Dvě kvadraturní referenční větve rezonátoru. |
| `c[n]` | Společný koeficient obou referenčních rekurzí. |
| `w0[n]`, `w1[n]` | Adaptivní amplitudové váhy. |
| `v[n]` | Odhad interference. |
| `e[n]` | Reziduum – výstup. |
| `pc[n]`, `ps[n]` | Buzené citlivostní posloupnosti. |
| `mu`, `beta` | Krok amplitudové a koeficientové adaptace. |
| `fs`, `f0` | Vzorkovací a nominální interferenční frekvence. |

## 3.4 Referenční rezonátory

Obě referenční větve sdílejí aktuální `c[n]`:

```text
yc[n] = c[n] * yc[n-1] - yc[n-2]
ys[n] = c[n] * ys[n-1] - ys[n-2]
```

Pro konstantní `c=2*cos(omega)` a odpovídající inicializaci jsou řešením harmonické posloupnosti s úhlovou frekvencí `omega`. To však **není důkaz**, že pro měnící se `c[n]` zůstává amplituda referencí omezená.

Odhad interferenční složky a výstup:

```text
v[n] = w0[n]*yc[n] + w1[n]*ys[n]
e[n] = d[n] - v[n]
```

## 3.5 Opravené citlivostní rovnice APNC IIIa

Při formálním uvažování stejného aditivního posunu celé historie koeficientů `c[k] + theta` (pro `k <= n`) a pevných počátečních stavech vznikají derivováním rekurzí vzhledem k `theta` **buzené** citlivostní rekurze:

```text
pc[n] = yc[n-1] + c[n]*pc[n-1] - pc[n-2]
ps[n] = ys[n-1] + c[n]*ps[n-1] - ps[n-2]
```

V první z rovnic se budicí člen `yc[n-1]` objeví derivací součinu `c[n]*yc[n-1]`; analogicky vzniká `ys[n-1]`. **Vynechání těchto členů je chybou**, pokud mají pomocné posloupnosti reprezentovat uvedené derivace. Homogenní pomocné rekurze s nulovými semeny by vracely pouze nuly.

Citlivost odhadu na společný posun při **aktuálních vahách držených fixně**:

```text
g[n] = w0[n]*pc[n] + w1[n]*ps[n]
```

Pro kvadratickou okamžitou chybu `E[n]=e[n]^2` a pevné váhy lze odvodit směr `-dE/dtheta = 2*e[n]*g[n]`. Pro adaptivní systém jako celek nejde o úplný gradient podle všech minulých aktualizací koeficientů a vah; v dokumentaci je proto použit termín **pseudogradient**.

Proti mylné interpretaci: okamžitá parciální derivace `yc[n]` pouze podle aktuálního `c[n]` při fixních dřívějších stavech je `yc[n-1]`, **nikoli** celá posloupnost `pc[n]`.

## 3.6 Aktualizační pravidla

Následující hodnoty se vypočítávají z údajů příslušných k právě zpracovávanému vzorku `n`:

```text
w0[n+1] = w0[n] + 2*mu*e[n]*yc[n]
w1[n+1] = w1[n] + 2*mu*e[n]*ys[n]
c[n+1]  = clip(c[n] + 2*beta*e[n]*g[n], c_min, c_max)
```

`clip` je praktické omezení implementace, nikoliv součást matematického důkazu stability. Při krajních hodnotách může ovlivnit optimální bod i průběh adaptace. Aktuální implementace **neobsahuje samostatnou pásmovou filtraci adaptační chyby**.

## 3.7 Inicializace

Nechť `omega0=2*pi*f0/fs`. Výchozí stav:

```text
c[0]  = 2*cos(omega0)
yc[-1] = cos(-omega0)       yc[-2] = cos(-2*omega0)
ys[-1] = sin(-omega0)       ys[-2] = sin(-2*omega0)
pc[-1] = pc[-2] = 0        ps[-1] = ps[-2] = 0
w0[0]  = w1[0] = 0
```

Pevná citlivostní semena jsou konzistentní s derivací při pevných počátečních referenčních hodnotách. Pokud by počáteční hodnoty byly samy považovány za funkce perturbačního parametru, jejich derivace by se musely započítat jinak.

Koeficientové meze jsou vypočteny z `f0 +/- track_span_hz` pomocí `2*cos(2*pi*f/fs)`. Protože je na tomto frekvenčním intervalu kosinus klesající, dolní mez `c_min` přísluší vyšší frekvenci. Zpětný výpočet interpretované frekvence je:

```text
f_internal[n] = fs/(2*pi)*acos(c[n+1]/2)
```

Toto číslo je vnitřní modelový parametr; **není nezávislým odhadem fyzikální frekvence** ověřeným proti externímu měření.

## 3.8 Detailní pořadí operací

1. Načtěte `d[n]` a starší referenční i citlivostní stavy.
2. Ze současného `c[n]` vypočtěte `yc[n]` a `ys[n]`.
3. S vahami `w0[n]`, `w1[n]` vypočtěte `v[n]` a `e[n]`.
4. Vypočtěte `pc[n]`, `ps[n]` a `g[n]` z **původních** vah a koeficientu.
5. Odděleně vytvořte následující `c[n+1]`, `w0[n+1]`, `w1[n+1]`; u `c` použijte mezní interval.
6. Zkontrolujte konečnost a maximální velikost stavu; až potom zapište výsledky a přesuňte dvouvzorkové paměti.
7. Opakujte pro další vzorek.

Důležité je neaktualizovat koeficient mezi výpočtem referencí a výpočtem jejich citlivostí v témže vzorku: změnilo by to definovaný model.

## 3.9 Implementační moduly a datové struktury

`APNCConfig` je neměnná datová třída s `fs`, `nominal_hz`, `mu`, `beta`, `track_span_hz` a `max_state`. `APNCResult` obsahuje tři pole a dvě skalární souhrnné hodnoty. Hlavní veřejná funkce má signaturu `cancel_ecg(input_signal, config: APNCConfig) -> APNCResult`.

- Výpočetní jádro: [`noise_canceller/apnc_iiia.py`](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01/blob/main/noise_canceller/apnc_iiia.py).
- Syntetický model: [`examples/demo.py`](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01/blob/main/examples/demo.py).
- Kontrola na interních MAT souborech: [`examples/verify_recordings.py`](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01/blob/main/examples/verify_recordings.py).
- Automatické testy: adresář [`tests/`](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01/tree/main/tests).

## 3.10 Výpočetní složitost, přesnost a bezpečnostní omezení

Každému vstupnímu vzorku odpovídá konečný počet skalárních operací; časová složitost je tedy **O(N)**. Reference, citlivosti a váhy vyžadují **O(1)** průběžné paměti. Tři uložené výstupní vektory a dočasná kopie vstupu vyžadují **O(N)** paměti. Reálný čas nebyl měřen.

Kontrola `max_state` zachytí některé scénáře numerické divergence; nezaručuje stabilitu před překročením mezí. Parametry `mu`, `beta` jsou nenormalizované a mohou být citlivé na amplitudové měřítko. Veškeré klinické použití vyžaduje samostatnou validaci.

## 3.11 Původ matematického modelu a vymezení novosti

Základem je rodina metod APNC z disertační práce (1996). V souhrnné tabulce původního textu došlo k nesouladu s buzenými derivacemi uvedenými v detailním odvození; v NOISE-CANCELLER-01 jsou použity **matematicky konzistentní buzené vztahy**. Program je experimentální implementace, jejíž samostatná výzkumná novost podle pravidel RIV musí být posouzena zvlášť. Samotné doplnění správných derivačních členů automaticky neprokazuje celosvětovou novost výsledku.

**Vyloučení:** tento repozitář neobsahuje APNC IIIb 2 ani implementaci jakéhokoli neveřejného návrhu pro budoucí patent.

[Úvod](index.html) | [Programátorská dokumentace](04-programatorska-dokumentace.html)
