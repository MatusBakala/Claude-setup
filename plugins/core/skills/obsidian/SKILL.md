---
name: obsidian
description: Poučenia pre prácu s Obsidian trezormi z terminálu a skriptov – Obsidian CLI, Bases (.base), zápis poznámok skriptom. Načítaj pred zápisom do trezoru, pred tvorbou alebo úpravou .base súboru a pri volaní príkazu `obsidian`.
---

# Obsidian

Syntax `.base` súborov a Markdownu popisujú skilly `obsidian:obsidian-bases` a `obsidian:obsidian-markdown`.
Tu sú overené poučenia z praxe.

## Poučenia

- `obsidian` CLI mimo priečinka trezoru hlási „Vault not found“: pridaj `vault=<názov trezoru>`
  (napr. `obsidian vault=Unified_Memory …`).
- Nový alebo upravený `.base` over hneď: `obsidian vault=<trezor> base:query path="<cesta>.base"
  view="<pohľad>" format=csv` pre každý pohľad. Prázdny výsledok pri existujúcich poznámkach znamená
  zlý filter.
- Keď skript zapisuje do poznámok, ktoré upravuje aj používateľ: prepisuj len vlastné kľúče a blok medzi
  značkami. Otestuj to tak, že pole zmeníš cez `obsidian property:set`, spustíš skript a overíš, že pole
  prežilo. Obsidian pri tom prepíše formát YAML (úvodzovky), na čo musí byť skript pripravený.
  Testovaciu poznámku potom vráť zo zálohy.
- Keď program zapisuje do poznámok cudzí text (názov súboru, prepis reči, obsah z webu) → okrem znakov Markdownu
  zneškodni aj `<%` a `%>`, lebo doplnok Templater môže text medzi nimi spustiť ako kód, a `::`, z ktorého Dataview
  robí vlastnosť. V texte daj spätnú lomku aj dovnútra značky (`\<\%`, `%\>`, `\:\:`), samotné `\<%` značku nechá celú.
  Vo vlastnostiach (YAML) píš hodnoty v dvojitých úvodzovkách a `<` a `>` ako `\u003c` a `\u003e`.
  Overené parserom Markdownu a JSON, so samotnými doplnkami neskúšané.
