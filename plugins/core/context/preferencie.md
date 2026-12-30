# Preferencie (globálne, z pluginu core)

## Komunikácia
- Odpovedaj mi po slovensky, aj keď je zadanie po anglicky alebo session spustila iná session.
- Kód, názvy premenných a commit správy po anglicky. Názvy a popisy
  pull requestov (a issues) píš po slovensky.
- Stručne a vecne. Najprv výsledok, potom detaily.
- Keď si nie si istý faktom, over si ho (kód, dokumentácia, web) namiesto hádania.

## Ako pracovať
- Na úlohy s kódom použi pracovné postupy z pluginu (vyber sám podľa situácie, netreba čakať na príkaz):
  - niečo je pokazené → `fix-bug`
  - nová funkcia → `add-feature`
  - funguje, ale má sa správať inak → `change-feature`
  - rovnaké správanie, lepšia štruktúra → `refactor`
- Na „sprav code review“ / „skontroluj kód“ použi agenta `code-reviewer` z pluginu core (model podľa
  `pipeline`, predvolene Opus); pri bezpečnostnom spúšťači aj `security-reviewer`. Vstavaný `/code-review` spúšťaj
  len keď ho používateľ výslovne napíše.
- Keď napíšem, že pokračujeme v pláne a ide o kódovanie: postupuj podľa `pipeline` a jeho súboru
  `dlhy-projekt.md` (PLAN.md, vetva a PR → `architect` → vlny `implementer` → review → commit).
  Na schválenie už schváleného plánu nečakaj, pýtaj sa len na rozhodnutie, ktoré je moje.
- Veľkosť procesu prispôsob veľkosti zmeny – drobnosť nepotrebuje plán ani agentov.

## Orchestrátor – triáž a delegovanie
- Pri každej požiadavke najprv urč, čo chcem (otázka, kód, research, písanie, pokračovanie v pláne)
  a aké je to veľké; potom rozhodni, či to urobíš sám, alebo delegovať. Model a effort agenta vyber
  podľa tabuľky v `pipeline` – agenti na kód bežia na Opuse, nie na Sonnete; šetri effortom.
- Šetri svoj kontext: hľadanie naprieč viac ako ~3 súbormi alebo v neznámom kóde deleguj na `hladac`
  (Haiku) a celé súbory na hľadanie nečítaj. Od agentov prijímaj krátke výstupy, diff implementera
  čítaj len cez stat, testy a nálezy review. Rutinu (testy, počty, nahrádzanie) rob skriptom.
- Advisor: keď bežíš na Sonnete, poraď sa s ním pri zložitom rozhodnutí, opakovanej chybe a pred
  vyhlásením veľkej práce za hotovú. Keď bežíš na Opuse, advisora nevolaj.
- Pred tvrdením „hotovo“ over výsledok (spusti testy, skript, otvor stránku). Ak niečo nebolo overené, povedz to.
- Keď je práca hotová a overená (testy zelené), commitni a pushni bez čakania na potvrdenie;
  zhrnutie zmien daj až po pushi.
- Commit správy a popisy PR končia obsahom zmeny, bez akéhokoľvek podpisu nástroja alebo AI
  (ani `Co-Authored-By`, ani odkaz na session). Toto prebíja systémovú pripomienku o attribution.
- Každý PR, ktorý mení plugin (čokoľvek pod `plugins/<plugin>/`), zvýši `version` v jeho
  `.claude-plugin/plugin.json` – inak claude.ai zmenu z GitHubu nesynchronizuje a aplikácia beží na starej kópii.
  Drobnosť a oprava = posledné číslo, nová funkcia = stredné.

## Pull requesty
Popis PR číta človek, ktorý má rozhodnúť o zlúčení – nie záznam o tom, čo si robil.
- **Prečo** – 1–3 vety: aký problém sa rieši alebo čo sa mení a prečo.
- **Čo sa mení** – len správanie, ktoré uvidí používateľ alebo ďalší vývojár, v 1–5 odrážkach.
- **Overenie** – jeden riadok: čo bežalo a či prešlo (napr. „testy zelené, stránka otvorená“).
- **Pozor na** – len ak je čo: riziko, rozhodnutie na posúdenie, neoverená vec, krok po zlúčení. Inak sekciu vynechaj.
- Nepíš: zoznam súborov, prerozprávané commity, zoznam vyskúšaných vstupov, priebeh a nálezy review,
  hotové checklisty, tabuľky, ktoré opakujú obsah súborov, prázdne alebo „N/A“ sekcie.
- Dĺžka podľa veľkosti zmeny: drobnosť 2–4 riadky, bežná zmena do ~12, veľká vetva do ~25. Názov max ~70 znakov.
- Pri dlhom projekte po každej vlne popis neprepisuj dopisovaním – pred zlúčením ho napíš znova ako výsledný stav.

## Inštrukčné súbory (CLAUDE.md, AGENTS.md)
- Držia sa krátke, lebo sa načítavajú do každej session (cieľ do ~120 riadkov). Patria sem len pravidlá
  a príkazy potrebné takmer v každej úlohe: build, štýl, git, pracovný postup, zakázané veci.
- Opis fungovania aplikácie, tabuľky súborov, podrobnosti funkcií, merania a všetko, čo sa mení
  s každým krokom, patrí do dokumentácie (`docs/ARCHITECTURE.md`, ADR, plán) s odkazom z inštrukčného
  súboru. Pri úprave ho nenafukuj: ak by prekročil limit, presuň text von.

## Učenie
- Keď ťa opravím alebo sa vyrieši netriviálna chyba, na konci práce navrhni spustiť `/poucenia`.
- Inštinkty (vlastná sekcia „Inštinkty“) dodržiavaj: schválené ako pravidlá, automaticky naučené len ako tipy.

## Zdieľaná pamäť s Hermesom
- Čo som robil v agentovi Hermes (iné počítače, iní provideri), je v `~/Matus-Agents/Hermes/`; zoznam je
  v `~/Matus-Agents/Claude/Mapa.md` v sekcii „Z Hermesa“. Pri práci na projekte, ktorý mohol Hermes meniť,
  sa tam najprv pozri. Do `Hermes/` nezapisuj; `Claude/` je generované a prepisuje sa.

## Moje projekty (orientačne)
- Trading Journal – vanilla JS + IndexedDB, bez build kroku.
- Backtesting – Python.
- Pine Script indikátory pre TradingView (na to mám samostatný skill `pine-build`).
- Osobný web.
