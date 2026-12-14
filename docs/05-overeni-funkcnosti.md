---
layout: default
title: Ověření funkčnosti
---
# 5. Popis ověření funkčnosti softwaru

## Rozsah a omezení
Ověření je experimentální, nikoli klinická validace nebo zkouška zdravotnického prostředku. Provozní funkčnost a základní vlastnosti jsou doloženy jednotkovými testy a reprodukovatelným experimentem se syntetickou interferencí. Historické grafy a numerická pozorování disertace nelze automaticky pokládat za validaci matematicky opravené IIIa.

## Automatické jednotkové testy
Příkaz:
```bash
python -m unittest discover -s tests -v
```
Ověřuje (1) útlum 50Hz čisté sinusoidy, (2) zamítnutí vzorkování v rozporu s Nyquistovou podmínkou, (3) tvar a konečnost výsledků a (4) správnost buzené citlivostní rekurze vůči konečným diferencím při společném aditivním posunu koeficientů. Tyto testy kontrolují vybrané vlastnosti, nikoli celkovou robustnost.

## Syntetická demonstrace
Příkaz:
```bash
python -m examples.demo
```
Generuje desetisekundový deterministický modelový průběh (fs 500 Hz) a přidanou sinusovou interferenci 50 Hz. CSV s časem, referenčním čistým modelem, vstupem, výstupem a odhadem rušení lze vyhodnotit nezávisle.

## Experimenty na skutečných EKG záznamech
Při přípravě projektu byly interně zkoumány čtyři neveřejné desetisekundové EKG záznamy: `ekg_s11_I.mat`, `ekg_s38_V3.mat`, `ekg_s5_V4.mat` (500 Hz) a `ekg_zlaty.mat` (250 Hz). Data byla normalizována podle 99. percentilu absolutní hodnoty a byla přidána známá sinusová interference s relativní amplitudou 0,2. Vyhodnocovala se odchylka výstupu vůči záznamu před přidáním interference v posledních 8 sekundách. Původní záznamy mohou obsahovat vlastní rušení.

Při přesné nominální frekvenci 50 Hz bylo pozorováno snížení chyby přibližně o **17,7–27,3 dB** podle záznamu. Při 49 Hz byla účinnost výrazně slabší a závisela na volbě adaptačních parametrů a vzorkovací frekvenci. Z těchto experimentů **nelze** odvozovat obecně garantované sledování změny frekvence, zachování diagnostické morfologie ani klinickou bezpečnost. Údaj o snížení chyby se vztahuje pouze ke konkrétním interním testům a není nezávisle reprodukovatelný bez původních neveřejných dat.

## Matematická kontrola
Test konečných diferencí ověřuje citlivostní rekurzi jako derivaci při společném posunu historie rezonančních koeficientů. Neprokazuje, že by online aktualizace koeficientu představovala úplný gradient celého adaptivního procesu.

## Závěr
Implementace a vybrané funkční testy jsou veřejně dostupné. Zatím nebyla prokázána stabilita pro libovolně dlouhý signál, klinická bezpečnost ani účinnost pro libovolné EKG či síťové interference. Před nasazením do diagnostiky jsou nutné další nezávislé experimenty.

[Úvod](index.html) | [Uživatelská příručka](01-uzivatelska-prirucka.html)
