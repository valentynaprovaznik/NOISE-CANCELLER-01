# NOISE-CANCELLER-01

**Software pro adaptivní potlačování rušení v biologických signálech**

Research implementation of the mathematically corrected APNC IIIa algorithm. The source code and documentation are intended for experimental biomedical signal processing, particularly ECG power-line interference. **APNC IIIb 2 is not included.**

## Dokumentace výsledku R – Software
1. [Uživatelská příručka](docs/01-uzivatelska-prirucka.md)
2. [Analýza funkčních požadavků](docs/02-funkcni-pozadavky.md)
3. [Technická dokumentace](docs/03-technicka-dokumentace.md)
4. [Programátorská dokumentace](docs/04-programatorska-dokumentace.md)
5. [Ověření funkčnosti](docs/05-overeni-funkcnosti.md)

**Webová dokumentace (po aktivaci Pages):** https://valentynaprovaznik.github.io/NOISE-CANCELLER-01/

## Spuštění
```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m examples.demo
```

Experimentální software není zdravotnickým prostředkem a není určen ke klinickému rozhodování. Historické experimenty z disertace nejsou nezávislou validací opraveného algoritmu.

Práva k software a podmínky jeho využití musí potvrdit příslušný vlastník práv. Zveřejnění kódu samo o sobě neuděluje open-source licenci.
