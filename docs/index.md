---
layout: default
title: NOISE-CANCELLER-01
---
# NOISE-CANCELLER-01

**Software pro adaptivní potlačování rušení v biologických signálech**

Výzkumná implementace matematicky opravené varianty **APNC IIIa** pro předzpracování biologických signálů, zejména EKG. Program vytváří odhad úzkopásmové periodické interference a odečítá jej od digitalizovaného vstupního signálu.

## Dokumentace výsledku R – Software
1. [Uživatelská příručka](01-uzivatelska-prirucka.html)
2. [Analýza funkčních požadavků](02-funkcni-pozadavky.html)
3. [Technická dokumentace](03-technicka-dokumentace.html)
4. [Programátorská dokumentace](04-programatorska-dokumentace.html)
5. [Popis ověření funkčnosti](05-overeni-funkcnosti.html)

## Zdrojový kód a reprodukovatelnost
[Veřejný repozitář NOISE-CANCELLER-01](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01) obsahuje [implementaci APNC IIIa](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01/blob/main/noise_canceller/apnc_iiia.py), [automatické testy](https://github.com/valentynaprovaznik/NOISE-CANCELLER-01/tree/main/tests) a demonstrační skript.

**Upozornění:** Výzkumný software není zdravotnickým prostředkem a nelze jej použít pro klinické rozhodování. Tento repozitář neobsahuje algoritmus APNC IIIb 2 ani neveřejné EKG záznamy či disertaci.

**Právní režim:** Institucionální vlastnictví práv vyžaduje potvrzení. Veřejná dostupnost zdrojových souborů nezakládá automatickou licenci k jejich dalšímu užívání.
