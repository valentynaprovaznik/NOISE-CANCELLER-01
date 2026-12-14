# NOISE-CANCELLER-01

**Software pro adaptivní potlačování rušení v biologických signálech**

Research software implementing an adaptive digital resonator for experimental biomedical signal preprocessing, particularly suppression of periodic power-line interference in ECG.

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

Experimentální software není zdravotnickým prostředkem a není určen ke klinickému rozhodování. Uvedené výsledky ověřování se vztahují pouze na popsané zkušební podmínky.

Práva k software a podmínky jeho využití musí potvrdit příslušný vlastník práv. Zveřejnění kódu samo o sobě neuděluje open-source licenci.
