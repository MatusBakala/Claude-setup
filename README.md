# claude-setup

Moje univerzálne prostredie pre Claude Code. Jeden plugin (`core`), ktorý funguje v každom projekte –
na počítači aj v cloude – bez toho, aby som pri novom projekte čokoľvek vyberal.

## Čo obsahuje

| Časť | Čo robí |
|------|---------|
| **Pracovné postupy** (skilly) | `fix-bug`, `add-feature`, `change-feature`, `refactor` – Claude si ich vyberie sám podľa úlohy. Spoločná kostra je v `pipeline`: určí veľkosť zmeny, fázy prieskum → plán → TDD → review → overenie → commit, výber modelu a effortu, šablónu zadania pre agenta, úrovne review a dve brány (schválenie nového plánu, commit po overení). Dlhé projekty: `pipeline/dlhy-projekt.md` (vlny, PLAN.md ako odovzdávka). |
| **TDD** (skill) | `tdd` – red → green → refactor a ako rozbehnúť testy bez frameworku (vanilla JS cez `node:test`, Python cez pytest/unittest). |
| **Agenti** | Orchestrátor (hlavná session) deleguje podľa náročnosti: `hladac` (Haiku high – hľadanie), `code-explorer` (Sonnet medium – tok kódu), `architect` (Opus high – plán po vlnách), `implementer` (Sonnet medium – jedna časť plánu, TDD, číta len svoje súbory), `code-reviewer` (Sonnet medium), `security-reviewer` (Sonnet high), `build-error-resolver` (Sonnet low). Model a effort pri volaní mení orchestrátor len podľa tabuľky v `pipeline`. |
| **Preferencie** | `plugins/core/context/preferencie.md` – môj „globálny CLAUDE.md“. Vkladá sa do každej session. |
| **Učenie** | Observer na pozadí (Haiku) sleduje prácu a navrhuje *inštinkty*. `/poucenia` ich dá na schválenie a schválené uloží natrvalo. `/instinkty` = stav, evolve, nastavenia. |

## Advisor

Advisor je vstavaná funkcia Claude Code: slabší model sa v dôležitej chvíli poradí so silnejším,
ktorý prečíta jeho konverzáciu. Plugin ho nastaviť nevie (z nastavení pluginu platia len `agent`
a `subagentStatusLine`), preto hook `scripts/ensure-advisor.py` pri štarte session zapíše
`"advisorModel": "opus"` do `~/.claude/settings.json` – **raz na zariadenie a len ak tam kľúč nie je**.
Neskoršia voľba cez `/advisor` (aj `/advisor off`) ostane. Iný model: `CORE_ADVISOR_MODEL=sonnet`,
vypnúť: `CORE_ADVISOR_MODEL=off`.

Kto ho volá: orchestrátor na Sonnete (pri zložitom rozhodnutí, opakovanej chybe, pred „hotovo“),
`implementer` (najviac 2× na časť, len technická pochybnosť v rámci zadania) a `build-error-resolver`
(raz). Orchestrátor na Opuse, `architect`, `hladac`, `code-explorer` ani revieweri ho nevolajú.
Nastavenie platí hneď alebo najneskôr od ďalšej session (v cloude sa prejavilo hneď).

## Kontrola zadania a odovzdávky

Nástroj Agent v Claude Code nemá povinné polia – celé zadanie je jeden voľný `prompt`, takže
šablónu z `pipeline` by držala len disciplína orchestrátora. Hook `scripts/brief-check.py` ju
vynúti:

- **PreToolUse (Agent)** – zadanie pre `implementer` bez riadkov Cieľ, Čítaj, Upravuj, Testy,
  Hotovo keď (pri `isolation: worktree` aj bez Bázy s commitom) zablokuje s dôvodom.
- **SubagentStop (`core:implementer` aj vlastný `implementer`)** – report (posledná správa alebo nástroj
  SubagentHandback) bez `commit: <sha>` alebo `BLOCKED` vráti agentovi raz
  do práce; pri druhom zastavení ho pustí a rozhodne orchestrátor.

Ostatných agentov nekontroluje. Vypnúť: `CORE_BRIEF_CHECK=off`.

## Ako funguje učenie

```
práca → hooky zapisujú volania nástrojov aj tvoje správy → observer (Haiku, effort low, max 1× za 20 min
      od 60 zápisov, najstarších 500 na beh, 8:00–23:00 – v cloude bez okna; vidí schválené inštinkty,
      aby ich nenavrhoval znova)
      → automatické inštinkty (lokálne, ~/.local/share/ecc-homunculus)
      → /poucenia: schváliť / upraviť / zamietnuť
      → schválené: projektové → <projekt>/.claude/instincts/   globálne → plugins/core/instincts/ (toto repo)
      → na začiatku každej session sa vložia do kontextu (schválené ako pravidlá, automatické ≥ 0.7 ako tipy)
```

Claude Code nahradí výstup hooku dlhší ako 10 000 znakov ukážkou prvých 2 000. Preferencie a inštinkty preto
vkladajú dve samostatné volania `session-context.py` a zo schváleného inštinktu ide do kontextu len riadok
`short`. Keby sa inštinkty aj tak nezmestili, posledné ostanú len ako id s priečinkom, kde sa dajú dočítať.

Lokálne automatické inštinkty v cloude zaniknú s kontajnerom – preto je dôležité občas spustiť `/poucenia`.

## Mapa pamäte v Obsidiane

`scripts/memory-map.py` zapíše všetko, čo si Claude pamätá, ako prepojené poznámky do Obsidian vaultu:
preferencie, schválené aj automatické inštinkty, projekty (CLAUDE.md + ich inštinkty), auto-memory
Claude Code, agentov a skilly. Vstup je `Mapa.md`, tabuľka na filtrovanie `Prehlad.base`.

- Zapne sa nastavením vaultu v `~/.claude/memory-map.json`
  (`{"vault": "/cesta/k/vaultu", "folder": "Claude", "scan_dirs": ["~/Developer"]}`)
  alebo premennou `CLAUDE_MEMORY_MAP_VAULT`. Bez nich hook nerobí nič (napr. v cloude).
- Hook `SessionEnd` mapu obnoví na konci každej session; ručne: `python3 plugins/core/scripts/memory-map.py`.
- Mapa je len na čítanie – zdroj pravdy ostávajú pôvodné súbory. Skript prepíše a zmaže iba poznámky,
  ktoré sám vytvoril (`<priečinok>/.memory-map.json`); tvoje vlastné poznámky v priečinku nechá tak.
- Mapa kopíruje obsah CLAUDE.md, inštinktov a auto-memory do vaultu – ak sa vault synchronizuje
  do cloudu, nedávaj do týchto súborov tajomstvá.
- Poznámky z agenta Hermes: ak vo vaulte existuje priečinok `Hermes/` (názov sa dá zmeniť kľúčom
  `hermes_folder`), vypíše ich skript do sekcie „Z Hermesa“ v `Mapa.md` (najnovších 30). Do priečinka
  nikdy nezapisuje. Hook `SessionStart` (`scripts/vault-sync.py`) pred tým spraví `git pull --ff-only`
  vo vaulte, ak je to git repozitár, takže poznámky z iných počítačov sú vidieť hneď na začiatku session.
- Testy: `python3 -m unittest discover plugins/core/tests`.

## Inštalácia

### Na počítači (raz)

V Claude Code:

```
/plugin marketplace add MatusBakala/claude-setup
/plugin install core@matus
```

Platí potom pre všetky projekty. Aktualizácia po zmene v repe:
`claude plugin marketplace update matus && claude plugin update core@matus`.
Automaticky: `/plugin` → **Marketplaces** → `matus` → **Enable auto-update** (pri vlastných
marketplace je predvolene vypnuté); nová verzia sa načíta od ďalšej session.

### V cloude (claude.ai/code)

Cloud session pluginy deklarované v `.claude/settings.json` repa **neinštaluje**
(pozri dokumentáciu „What carries over from your setup“). Plugin preto nainštaluje
**setup script prostredia** – raz pre prostredie, platí pre každú session a každý projekt v ňom:

1. claude.ai/code → menu prostredia → **Edit**.
2. **Setup script**:
   ```bash
   #!/bin/bash
   claude plugin marketplace add MatusBakala/Claude-setup && claude plugin install core@matus
   ```
3. Ak je repo súkromné, pridaj `MatusBakala/Claude-setup` aj do **Repositories** toho prostredia,
   inak ho setup script nestiahne.

`templates/project-settings.json` sa hodí len pre lokálne projekty, kde chceš, aby Claude Code
ponúkol inštaláciu pluginu aj niekomu inému, kto repo naklonuje.

## Úpravy

- Preferencie: `plugins/core/context/preferencie.md`
- Postupy: `plugins/core/skills/*/SKILL.md`
- Agenti: `plugins/core/agents/*.md`
- Observer: `plugins/core/learning/config.json` (`enabled`, interval, min. počet pozorovaní)
- Dočasne vypnúť pozorovanie: `touch ~/.local/share/ecc-homunculus/disabled`
- Pätička v pull requestoch: `.github/workflows/pr-paticka.yml` maže „Generated by Claude Code“, ktorú cloud dopíše
  aj pri vypnutom nastavení. Staršie pull requesty vyčistíš cez Actions → Run workflow.

Po úprave zvýš `version` v `plugins/core/.claude-plugin/plugin.json` – claude.ai synchronizuje plugin z GitHubu len po zlúčení PR so zvýšenou verziou (inak treba ručne Re-sync).

## Licencia

MIT – pozri `LICENSE`. Priečinok `plugins/core/learning/` obsahuje kód tretej strany pod licenciou MIT
(`plugins/core/learning/LICENSE-ECC`); tento súbor musí ostať, kým sa učiaci systém neprepíše.

Vlastné úpravy v `learning/` (v kóde označené komentárom `claude-setup:`):
- `hooks/observe.sh` – pozoruje aj cloud sessions (`remote*`) a JetBrains; maskuje aj samotné kľúče
  bez kľúčového slova (GitHub, Anthropic/OpenAI, AWS, Slack, Google, JWT, PEM); čistenie po 30 dňoch
  maže aj spracované archívy (`processed-*`).
- `agents/observer-loop.sh` – effort observera je nastavený (`ECC_OBSERVER_EFFORT`, predvolene low);
  observer štartuje bez konektorov, MCP serverov, pluginov, hookov a skillov; číta len svoj dátový priečinok
  a zapisuje len inštinkty; dostane zoznam schválených aj už naučených inštinktov; analyzuje **najstaršie** záznamy a archivuje len tie,
  zvyšok počká na ďalší beh (predtým sa pri veľkej aktivite staršie záznamy stratili).
- `agents/session-guardian.sh` – zámok starší ako 10 minút sa považuje za neplatný; v cloude
  (`CLAUDE_CODE_REMOTE=true`) sa nepoužíva časové okno 8:00–23:00 (kontajner beží v UTC).
- `scripts/detect-project.sh`, `agents/start-observer.sh` – súbor `.observer.lock` sa zapisuje do
  dátového priečinka observera, nie do koreňa tvojho repa.
- `agents/observer.md` – len dokumentácia (nikde sa nenačítava), hodnoty zosúladené s `config.json`.
