---
name: poucenia
description: Kontrola a schválenie toho, čo sa Claude naučil – prejde automaticky naučené inštinkty od observera aj poučenia z aktuálnej práce, navrhne pravidlá na schválenie a schválené uloží natrvalo (tematické do skillu, ktorý sa načíta pri danej téme, projektové do repa projektu, globálne do pluginu). Použi na „/poucenia“, „čo si sa naučil“, „zapamätaj si to“, „ulož si to pravidlo“, alebo po tom, čo ťa používateľ opravil či sa vyriešila netriviálna chyba.
---

# Poučenia

Most medzi automatickým učením (observer na pozadí, model Haiku) a trvalými pravidlami.
Automaticky naučené inštinkty žijú lokálne v `ecc-homunculus` a v cloude by zanikli s kontajnerom.
Až schválením sa stanú trvalými a platia všade.

## Kde čo je

- **CLI na inštinkty:** `<plugin>/learning/scripts/instinct-cli.py`, kde `<plugin>` je adresár
  dve úrovne nad týmto skillom (base directory skillu → `../..`). Spúšťaj cez `python3`.
- **Automaticky naučené:** `python3 <cli> status` ich vypíše (projektové aj globálne). Súbory sú v
  `${XDG_DATA_HOME:-~/.local/share}/ecc-homunculus/projects/<hash>/instincts/personal/<id>.md`
  (projektové; `<hash>` je v hlavičke výstupu `status`) a v `…/ecc-homunculus/instincts/personal/` (globálne).
- **Schválené projektové:** `<koreň projektu>/.claude/instincts/<id>.md` – commitujú sa s projektom.
- **Schválené globálne:** `plugins/core/instincts/<id>.md` v repe `MatusBakala/claude-setup`.
- **Tematické skilly:** `plugins/core/skills/<téma>/SKILL.md` v repe `claude-setup` (napr. `xcode`),
  sekcia `## Poučenia`. Projektový tematický skill: `<koreň projektu>/.claude/skills/<téma>/SKILL.md`.

## Ako sa čo načítava (podľa toho vyber miesto)

- **Projektové aj globálne inštinkty** vkladá hook na štarte **každej** session (globálne vo všetkých
  projektoch, projektové v každej session toho projektu). Stoja kontext vždy, aj keď sa téma neotvorí.
- **Skill** sa načíta, **až keď je téma v hre** (podľa `description`). Poučenie v ňom nestojí nič,
  kým sa s témou nepracuje.

Preto: poučenie, ktoré platí len pri jednom nástroji, technológii alebo type práce (Xcode, TradingView,
Pine, git rebase, Cloudflare …), patrí do **tematického skillu**, nie medzi inštinkty. Ak taký skill
existuje, dopíš ho tam; ak nie, založ ho (krátky `description`, ktorý jasne povie, kedy sa má načítať,
napr. „pred prvým volaním nástroja mcp__xcode__*“). Medzi vždy načítané inštinkty patrí len to, čo sa
môže hodiť **v ktorejkoľvek** session (všeobecný postup, shell, git, preferencie). Pri pochybnosti skill.

## Postup

1. **Zber kandidátov**
   - `python3 <cli> status` – automaticky naučené inštinkty.
   - Z aktuálnej konverzácie: kde ťa používateľ opravil, čo bola netriviálna príčina chyby,
     čo bola slepá ulička, aký postup sa osvedčil. Len veci, ktoré sa budú **opakovať** – nie jednorazové fakty.
   - Preskoč kandidátov, ktorí už sú medzi schválenými (rovnaké alebo podobné `id` / význam).

2. **Návrh** – ukáž tabuľku, každý kandidát jeden riadok:

   | # | Pravidlo (keď … → urob …) | Kam | Confidence | Zdroj |
   |---|---------------------------|-----|------------|-------|

   Kam (pozri „Ako sa čo načítava“):
   - **skill `<téma>`** (globálny v pluginu alebo projektový) – poučenie viazané na nástroj či tému;
   - **projekt** – inštinkt pre konvencie, štruktúru, knižnice konkrétneho projektu, ktoré platia
     takmer pri každej práci v ňom;
   - **globálne** – inštinkt pre všeobecné postupy, shell, git, bezpečnosť, tvoje preferencie.
   Pri pochybnosti medzi inštinktom a skillom skill; medzi projektom a globálnym projekt.
   Pri každom automatickom inštinkte zhodnoť, či dáva zmysel – Haiku sa mýli; zlé navrhni zamietnuť.

3. **Rozhodnutie** – opýtaj sa: ktoré schváliť, ktoré upraviť, ktoré zamietnuť, prípadne zmeniť rozsah.
   Nič neukladaj bez odpovede.

4. **Uloženie schválených** – formát súboru (aby fungovalo aj `/evolve`). Ulož len to, čo sa má robiť:
   žiadne dôkazy, dátumy ani opis session – súbor je verejný v repe.

   ```markdown
   ---
   id: kebab-case-nazov
   trigger: when <konkrétna situácia>
   short: <pravidlo na jeden riadok, do 200 znakov, aj s tým, kedy platí>
   confidence: 0.8
   domain: code-style | testing | git | debugging | workflow | file-patterns | trading
   source: approved
   scope: project | global
   ---

   # Názov

   ## Action
   <čo robiť, jedna jasná veta; dôvod len všeobecne, bez odkazu na konkrétnu session>
   ```

   Do kontextu session ide len `short` (pri globálnom inštinkte povinné, stráži ho test), celé znenie
   ostáva v súbore. Všetky inštinkty spolu majú limit 9 500 znakov; čo sa nezmestí, vypíše sa len ako id.

   - **Tematický skill:** poučenie dopíš ako jednu odrážku do sekcie `## Poučenia` v jeho `SKILL.md`
     (bez frontmatteru inštinktu; „keď … → urob …, lebo …“). Nový skill založ s frontmatterom `name` a
     `description`. Globálny skill commitni v `claude-setup` ako pri globálnych inštinktoch nižšie
     (a zvýš verziu pluginu), projektový spolu s projektom.
   - **Projekt:** zapíš do `<koreň projektu>/.claude/instincts/`. Commit spolu s ostatnými zmenami
     alebo samostatne (`chore: add learned instincts`) – podľa brány 2, hneď po schválení inštinktov.
   - **Globálne:** potrebuješ lokálnu kópiu repa `claude-setup`:
     1. Hľadaj v tomto poradí: `$CORE_SETUP_REPO`, `~/claude-setup`, `~/code/claude-setup`, `~/Projects/claude-setup`.
     2. Ak nie je, `git clone https://github.com/MatusBakala/claude-setup.git ~/claude-setup`.
     3. Zapíš do `plugins/core/instincts/<id>.md`, commitni hneď po schválení
        (`chore(instincts): add <id>`) a push.
        **Osobné** inštinkty (opisujú používateľa, jeho osobné veci, účty, rodinu, bydlisko a pod.)
        zapíš do `plugins/core/instincts/osobne/<id>.md` – priečinok je v `.gitignore`, takže ich
        necommituj ani nepushuj.
     4. Ak klon alebo push nejde (napr. cloud session bez prístupu k repu), ulož súbor dočasne
        do projektu ako `.claude/instincts/<id>.md` so `scope: global` a povedz používateľovi,
        že ho treba presunúť do `claude-setup` (urobí to nabudúce `/poucenia` s prístupom).
     5. Pripomeň, že nová verzia pluginu sa načíta po `claude plugin marketplace update matus`
        a `claude plugin update core@matus` (na počítači) – v novej cloud session automaticky.

5. **Upratanie** – schválené a zamietnuté automatické inštinkty zmaž z `ecc-homunculus`
   (cesty pozri vyššie v „Kde čo je“), aby sa nezobrazovali dvakrát.

6. **Súhrn** – pri každom uloženom pravidle napíš, kam sa uložilo (skill, globálne, projekt), a jedným riadkom
   doplň, koľko bolo upravených a zamietnutých.

## Údržba (občas)

Keď schválených inštinktov pribudne (zhruba 10+ v jednej oblasti), navrhni skill `instinkty`
→ `evolve`: zoskupí podobné do nového skillu alebo pravidla v `preferencie.md`.
