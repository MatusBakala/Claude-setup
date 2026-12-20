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
