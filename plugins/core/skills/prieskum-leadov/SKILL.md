---
name: prieskum-leadov
description: Postup a poučenia pre hľadanie firiem na oslovenie (leady pre redesign či nový web) a audit cudzích webov – zdroje dát, falošné nálezy auditu, prompty pre lacné modely. Načítaj, keď ide o prieskum trhu, zoznam firiem na oslovenie, audit webov iných firiem alebo ponuku redesignu.
---

# Prieskum leadov

## Postup

- Hotová pipeline je v `~/Developer/GitHub/leady-remeselnici` (zber → audit skriptom → triáž Haiku →
  posudok Sonnet → export do Obsidianu `Unified_Memory/Leady/`). Nový segment alebo región pridaj
  v jej `config.toml` a spusti ju; neprogramuj ju odznova. Návod je v jej `README.md` a `CLAUDE.md`.
- Čo sa dá zmerať (HTTPS, viewport, © rok, rýchlosť, formulár), počíta skript bez AI. Haiku dostane
  len text a metriky, Sonnet len najlepšie leady so snímkami. Od agentov prijímaj jeden riadok.

## Poučenia

- Zdroje firiem vo Švajčiarsku: bezplatný kľúč search.ch je len na súkromné použitie a zakazuje
  hromadné dopyty, preto ho nepoužívaj. OpenStreetMap má remeselníkov málo a často bez mesta, takže
  slúži len ako doplnok. Hlavný zdroj je Google Places Text Search (New): pole s webom spadá do drahšieho
  typu požiadavky (Enterprise, 1 000 mesačne zadarmo), preto vždy nastav strop na spustenie aj na mesiac.
- Verejné servery Overpass (OSM) bývajú preťažené a výslovne nechcú automatické použitie. Ťahaj dáta
  jednorazovo a pri chybe 502 skús iný mirror. Chýbajúci web v OSM neznamená, že firma web nemá.
- Falošné nálezy auditu:
  - chýbajúci odkaz `tel:` nie je chyba, mobily robia čísla klikateľné samy (pokiaľ ich nevypína
    `format-detection`);
  - chyba certifikátu cez Python `urllib` sa ráta len pri expirácii, cudzom hostovi alebo self-signed
    certifikáte. Over ju cez `curl -I` aj s `www`, lebo chyba býva len na jednej z adries;
  - web s menej ako ~300 znakmi textu je skladaný cez JavaScript: načítaj ho cez
    `Chrome --headless=new --dump-dom`, inak hlási chýbajúce Impressum a formulár;
  - `iframe` (mapa, video) nie je zastaraný rámový web, ten je len `frameset`;
  - chýbajúce Impressum alebo Datenschutz môže byť len neobjavený odkaz, označ ho „overiť“.
- Prompt pre Haiku pri nemeckých weboch: jazyk výstupu predpíš výslovne (inak píše po nemecky), vysvetli
  švajčiarsku nemčinu (žiadne „ß“, Helvetizmy ako Offerte sú správne) a zakáž dávať neoverené nálezy
  skriptu do vety pre majiteľa. Výstup skontroluj na vzorke 8 firiem pred spustením na všetky.
- Pred odoslaním správy majiteľovi si web firmy vždy pozri sám.
