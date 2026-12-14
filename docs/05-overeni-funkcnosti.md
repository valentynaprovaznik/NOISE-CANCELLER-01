---
layout: default
title: Ověření funkčnosti
---
# 5. Popis ověření funkčnosti softwaru

**NOISE-CANCELLER-01 · opravená APNC IIIa · protokol verze 1.1 · prosinec 2026**

## 5.1 Cíl a hranice ověření

Cílem je doložit, že veřejný zdrojový program implementuje zamýšlené rekurze, přijímá definované vstupy a v kontrolovaných experimentálních podmínkách dovede snížit chybu způsobenou známou sinusovou interferencí. Ověření je rozděleno na **algebraickou kontrolu**, **jednotkové testování**, **reprodukovatelný syntetický příklad** a **interní experiment na měřených EKG záznamech**.

Nejde o zkoušku zdravotnického prostředku ani o průkaz klinické způsobilosti. Samotné snížení energie 50Hz složky neprokazuje, že byly zachovány diagnosticky významné charakteristiky EKG.

## 5.2 Testovací prostředí a reprodukovatelnost

Jádro programu je napsáno v Pythonu a používá knihovnu NumPy; import interních MAT dat využívá SciPy. Spuštění nevyžaduje specializovaný hardware.

```bash
git clone https://github.com/valentynaprovaznik/NOISE-CANCELLER-01.git
cd NOISE-CANCELLER-01
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m examples.demo
```

Doporučená dokumentace každého pokusu: datum, commit SHA, verze Pythonu a NumPy, parametry konfigurace, délka a jednotky vstupu, způsob předzpracování, frekvence a amplituda přidaného rušení, délka vynechaného náběhu, definice výsledné metriky. Publikované CSV z interních experimentů uvádí metriky, ale neobsahuje všechny detaily nezbytné k nezávislé replikaci bez neveřejných zdrojových záznamů.

## 5.3 Metriky

Pro syntetický či experimentální signál se známým původním průběhem `s[n]` a uměle přidaným rušením `i[n]` se používají:

```text
d[n] = s[n] + i[n]
e[n] = d[n] - estimated_interference[n]

RMSE_before = sqrt(mean((d[n] - s[n])^2))
RMSE_after  = sqrt(mean((e[n] - s[n])^2))

error_reduction_dB = 20 * log10(RMSE_before / RMSE_after)
```

Metriky se vyhodnocují na stejném vybraném intervalu; v interním testu to byly **poslední 8 s** desetisekundového záznamu. Kladné číslo v dB znamená menší RMSE vůči původnímu záznamu. Tato definice **není** totožná s tradičním měřením útlumu výkonu 50Hz složky ani s klinickým skóre kvality EKG.

Při simulovaném rušení s frekvencí `f_noise` byla použita rovněž:

```text
mean_frequency_error_hz = mean(abs(internal_frequency_hz[n] - f_noise))
```

Toto je chyba interní frekvenční interpretace modelu, nikoli odhad skutečné frekvence sítě z nezávislého měřicího zařízení.

## 5.4 Algebraická validace opravené IIIa

Při výchozích stavech citlivostí rovných nule a při pevně dané posloupnosti koeficientů `c[k]` se ověřuje citlivost vůči **společnému** aditivnímu posunu historie `c[k] + theta`:

```text
pc[n] = yc[n-1] + c[n]*pc[n-1] - pc[n-2]
ps[n] = ys[n-1] + c[n]*ps[n-1] - ps[n-2]
```

Nezávislá numerická derivace pro malý krok `h` je:

```text
(y[n; +h] - y[n; -h]) / (2*h)
```

Veřejný test [`tests/test_sensitivity.py`](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01/blob/main/tests/test_sensitivity.py) srovnává rekurzivně vypočtenou citlivost s konečnými diferencemi na 80vzorkové sekvenci koeficientů; akceptační mez maximální absolutní odchylky činí `2e-6` pro konkrétní testovací případ. Toto **neověřuje** úplný gradient celého online adaptivního systému, stabilitu ani konvergenci filtru.

## 5.5 Automatické testy

Veřejný adresář [`tests/`](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01/tree/main/tests) obsahuje následující čtyři jednotkové testy:

| Test | Podmínka | Ověřovaná vlastnost | Rozsah závěru |
|---|---|---|---|
| `test_constant_tone_is_reduced` | 500 Hz, čistá 50Hz sinusovka, 2500 vzorků, parametrický krok s prakticky fixním koeficientem. | RMS rezidua v závěrečném úseku pod testovací mezí. | Potlačení testovací sinusoidy, nikoli skutečného EKG. |
| `test_reject_invalid_nyquist` | Příliš nízká vzorkovací frekvence. | Vyvolání `ValueError`. | Ověření vybrané chyby konfigurace. |
| `test_shapes` | Nulový vstup o délce 100, vzorkování 500 Hz. | Délka výstupu a konečnost interní frekvence. | Správné rozměry a základní numerická kontrola. |
| `test_common_shift_derivative` | 80 koeficientů a numerická diferenciace. | Shoda s buzenou citlivostní rekurzí. | Algebraická, nikoli systémová validace. |

Tyto testy jsou veřejně spustitelné; jejich úspěch v daném prostředí lze ověřit příkazem `python -m unittest discover -s tests -v`. **Veřejný repozitář zatím neobsahuje automatickou CI sestavu, která by po každé změně spouštěla jednotkové testy.**

## 5.6 Syntetický experiment s modelovým EKG

Veřejný skript [`examples/demo.py`](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01/blob/main/examples/demo.py) vytváří 10 s modelového, nikoli fyziologicky validovaného EKG podobného průběhu složeného z Gaussových komponent přibližujících P/QRS/T a sinusovou interferenci 50 Hz s amplitudou 0,2 v arbitrárních jednotkách. Výchozí vzorkování je 500 Hz, `mu=0.002`, `beta=1e-6`.

Výstupní `results/demo.csv` má sloupce:

| Název sloupce | Význam |
|---|---|
| `time_s` | Čas v sekundách. |
| `clean_reference` | Známý syntetický model před přidáním rušení. |
| `ecg_with_noise` | Součet modelu a rušení. |
| `filtered_ecg` | Reziduum po zpracování. |
| `estimated_noise` | Vypočtený odhad interference. |
| `estimated_hz` | Interní interpretace koeficientu rezonátoru v Hz. |

Skript vypisuje RMSE před/po zpracování na intervalu po prvních dvou sekundách; **výsledek se může změnit s parametry a úpravami kódu**. V protokolu proto není předem garantována konkrétní hodnota.

## 5.7 Interní experiment na čtyřech reálných EKG záznamech

Interně byly zpracovány čtyři desetisekundové soubory:

| Identifikace | Vzorkovací frekvence | Počet vzorků |
|---|---:|---:|
| `ekg_s11_I.mat` | 500 Hz | 5000 |
| `ekg_s38_V3.mat` | 500 Hz | 5000 |
| `ekg_s5_V4.mat` | 500 Hz | 5000 |
| `ekg_zlaty.mat` | 250 Hz | 2500 |

Postup: každý záznam byl normalizován hodnotou 99. percentilu absolutní amplitudy (při nulovém rozsahu použit bezpečnostní limit); poté se přidal harmonický signál amplitudy 0,2 o frekvenci 50 Hz nebo 49 Hz a počáteční fázi 0,4 rad. Zpracování použilo `nominal_hz=50`, `mu=0.002`, `beta=1e-6`, výchozí šířku pásma a bezpečnostní mez. RMSE se vyhodnocovala oproti původnímu normalizovanému záznamu na úseku po dvou sekundách. **Samotný původní EKG signál není zárukou absence již přítomného rušení.**

Přesné historicky zaznamenané hodnoty obsahuje [`results/real_recordings_metrics.csv`](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01/blob/main/results/real_recordings_metrics.csv). Souhrn:

| Záznam | Snížení RMSE při 50 Hz | Snížení RMSE při 49 Hz |
|---|---:|---:|
| `ekg_s11_I.mat` | 27,27 dB | 6,94 dB |
| `ekg_s38_V3.mat` | 21,11 dB | 6,93 dB |
| `ekg_s5_V4.mat` | 21,11 dB | 7,09 dB |
| `ekg_zlaty.mat` | 17,70 dB | 0,02 dB |

Čísla jsou **výsledkem konkrétního interního experimentu**, nikoli obecnou výkonnostní specifikací. Zejména při 49 Hz je účinnost podstatně horší a u souboru `ekg_zlaty.mat` v dané konfiguraci prakticky nulová. Měření neprokazuje robustní frekvenční adaptaci. Podkladové EKG soubory se z důvodu jejich neveřejného původu nezveřejňují.

## 5.8 Jak interní experiment reprodukovat

Skript je zveřejněn jako [`examples/verify_recordings.py`](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01/blob/main/examples/verify_recordings.py). Uživatel musí mít **legitimně získané originální soubory** v očekávaném MAT schématu. Příklad:

```bash
python -m examples.verify_recordings   data/ekg_s11_I.mat   data/ekg_s38_V3.mat   data/ekg_s5_V4.mat   data/ekg_zlaty.mat   --out results/verification_local.csv
```

Soubor `results/verification_local.csv` obsahuje frekvenci, vstupní a výstupní chyby i zvolenou metriku. Při srovnání s veřejným protokolem zaznamenejte verze závislostí a aktuální commit SHA. Bez neveřejných měřených dat lze plně reprodukovat pouze syntetickou demonstraci a jednotkové testy.

## 5.9 Interpretace výsledků a rizika

**Doložené:** existence konkrétní implementace opravené citlivostní rekurze, přítomnost funkčního testovacího souboru, reprodukovatelný syntetický scénář a interně získané metriky pro čtyři soubory.

**Nedoložené:** obecná stabilita pro libovolně časově proměnný koeficient; bezpečné klinické nasazení; robustní 49Hz nebo 51Hz sledování; potlačení interferencí s proměnnou amplitudou či harmonickými složkami; zachování diagnosticky významné ST morfologie; srovnání s nejlepšími současnými metodami.

**Doporučená další validace:** testovat různé fáze a amplitudy, krokové změny frekvence, dlouhé záznamy, různá vzorkování, více souborů s jasnou proveniencí a metriky zachování morfologie. Žádné takové nové výsledky zde nejsou deklarovány.

## 5.10 Závěr ověření

Zveřejněné podklady umožňují nezávislou kontrolu matematické implementace a vybraných experimentálních funkcí. Potlačení 50Hz umělé interference bylo v uvedených interních testech dosaženo, nicméně účinnost pro odchýlenou frekvenci závisí na nastavení a dostupná data nedovolují obecnou výkonovou garanci. Způsobilost výsledku k evidenci typu R – Software a jeho výzkumná novost se hodnotí **odděleně** od samotné funkčnosti programu.

[Úvod](index.html) | [Uživatelská příručka](01-uzivatelska-prirucka.html)
