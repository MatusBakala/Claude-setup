---
name: ios-appky
description: Poučenia pre programovanie appiek pre iPhone – App Intents, akčné tlačidlo a Skratky, mikrofón a schránka na pozadí, Live Activity, simulátor, inštalácia a diagnostika na iPhone (devicectl, podpisový profil). Načítaj pred prácou na iOS appke, pred testom na iPhone a pri chybe, ktorá sa ukáže len na zariadení.
---

# iOS appky

Overené poučenia pre appky pre iPhone. Build a Xcode MCP rieši skill `xcode`, SwiftUI na Macu skill `macos-appky`.

## Poučenia

- Keď nie je jasné, ako sa iOS správa (App Intents, akčné tlačidlo, zvuk na pozadí, Live Activity), alebo sa chystáš
  povedať, že sa niečo nedá → najprv over SDK a dokumentáciu Apple a pozri open-source appku, ktorá to už robí
  (súbory cez `gh api`). Až potom navrhni príčinu alebo povedz, že sa to nedá, lebo obchádzka často existuje
  a hádanie stojí ďalšie kolá testov na telefóne.
- Keď používateľ hlási chybu z testu na iPhone a appka píše diagnostický log do svojich dokumentov → stiahni ho sám
  (`xcrun devicectl device copy from --device <udid> --domain-type appDataContainer --domain-identifier <bundle id>
  --source Documents/<log> --destination <scratchpad>`) a čítaj len záznamy od posledného pokusu, namiesto toho, aby
  si si ho pýtal. Loguj stavy, chybové kódy a dĺžky, nie obsah (hlas, text, kľúče).
- Simulátor ani appku nespúšťaj len na ukážku → spusti ich, až keď to úloha potrebuje (overenie obrazovky, skúška
  správania). Na otázku, čo sa dá, odpovedz z dokumentácie a z príkazov ako `xcrun simctl list`.
- Keď App Intent (napr. z akčného tlačidla) zapína mikrofón, kým je appka na pozadí → najprv spusti Live Activity,
  lebo `AudioRecordingIntent` bez nej nahrávanie zastaví. Keď potom `AVAudioSession.setActive(true)` hodí
  `cannotInterruptOthers` (560557684, `'!int'`), nastav `.playAndRecord` s `.mixWithOthers` a skús znova, lebo
  appka na pozadí nesmie prerušiť zvuk iných appiek. Overené na iOS 27.2.
- Keď appka na pozadí potrebuje dostať text do schránky → nespoliehaj sa na `UIPasteboard`, lebo zápis z pozadia
  iOS potichu zahodí (`changeCount` sa nezmení). Nech App Intent vráti text (`ReturnsValue<String>`) a do schránky
  ho zapíše akcia Kopírovať do schránky vo vlastnej skratke používateľa.
- Pred testom na iPhone pri bezplatnom účte (personal team) → skontroluj `ExpirationDate` podpisového profilu
  (`security cms -D -i` na súbor v `~/Library/Developer/Xcode/UserData/Provisioning Profiles/`), lebo platí 7 dní
  a potom sa appka nespustí. Vtedy ju zostav a nainštaluj znova.
- Keď klávesnica, widget alebo iné rozšírenie appky v simulátore zmizne alebo sa správa zle → skôr než určíš príčinu,
  prečítaj najnovší záznam o páde v `~/Library/Logs/DiagnosticReports/`, lebo pád rozšírenia sa inak neohlási.
- Keď inštaluješ novú verziu na iPhone, kde už appka funguje → nainštaluj ju cez starú a nikdy ju neodinštaluj, lebo
  by sa zmazali jej dáta. Potom over cez `xcrun devicectl device info files`, že dáta (napr. modely) ostali.
- Keď appka používa systémový model Apple (napr. `SpeechAnalyzer`) → over ho automatickou kontrolou priamo v iPhone,
  lebo simulátor môže model hlásiť ako nainštalovaný, aj keď nefunguje, a Mac má voľnejšie limity. iPhone napríklad
  odmietne druhú súbežnú analýzu (`SFSpeechErrorDomain` 16), preto živý náhľad ukonči pred konečným prepisom.
- Keď po akcii v simulátore čítaš diagnostický súbor alebo log → počkaj, kým sa záznam objaví (najviac pár sekúnd),
  a čítaj časový úsek, ktorý akciu pokrýva, lebo skorý prázdny výsledok neznamená, že kód nebežal.
- Keď ťuknutie v simulátore otvára okno, ponuku alebo klávesnicu → počkaj, kým sa obrazovka ustáli, a až potom pošli
  ďalšie gesto alebo čítaj výsledok, lebo gesto poslané počas otvárania sa stratí.
- Keď iPhone appka strieda veľké modely → počas prepnutia meraj najnižšiu voľnú pamäť (`os_proc_available_memory()`
  každých 0,25 s), nie stav po ňom, a skús oba smery. Časti modelu načítavaj po jednej, lebo Core ML si pri načítaní
  dočasne vezme pamäť na celé váhy a pamäť uvoľneného modelu vráti iOS až asi o sekundu. Veľký súbor čítaj po blokoch
  v `autoreleasepool`, inak zostane v pamäti celý.
- Keď po inštalácii skúšaš appku s modelom Core ML → najprv počkaj, kým sa model pripraví, lebo iOS ho po každej
  inštalácii upravuje pre telefón nanovo a pri veľkom modeli to trvá desiatky sekúnd. Dovtedy to neber ako chybu appky.
- Keď pri iPhone appke nie je po ruke Mac → logiku bez závislosti od iOS daj do samostatného Swift balíka a testuj ju
  cez `swift test` na Linuxe, zostavenie a testy v simulátore nechaj na macOS v GitHub Actions (spúšťaj ich len pri
  zmene appky, sú pomalé). Kľúčenku, polohu na pozadí a upozornenia over na skutočnom telefóne a dovtedy ich hlás ako
  neoverené.
