---
name: macos-appky
description: Poučenia pre programovanie appiek pre macOS v SwiftUI a AppKit – appka v lište (MenuBarExtra, LSUIElement), otváranie okien vpredu a nad appkou na celú obrazovku, textový editor a kroky Späť, políčka pri prepínaní výberu, ťahanie odkazov z prehliadača, ⌘V bez kliknutia do poľa, čísla a obrázky z cudzích stránok, spúšťanie cudzích programov (Process), skúšanie okien bez zásahu do bežiacej appky. Načítaj pred prácou na oknách, ponuke, nastaveniach, editore, vkladaní a ťahaní alebo podprocesoch macOS appky a pri chybe typu „okno sa otvorí na pozadí“ či „potiahnutý odkaz sa nepridá“.
---

# macOS appky

Overené poučenia pre SwiftUI a AppKit na macOS. Build a Xcode MCP rieši skill `xcode`.

## Poučenia

- Keď appka v lište (`LSUIElement`, `MenuBarExtra`) otvára okno → nespoliehaj sa na `openWindow` a `NSApp.activate()`,
  lebo macOS takú žiadosť môže odmietnuť a okno ostane vzadu alebo na inej ploche. Po `openWindow` nájdi `NSWindow`
  a v tomto poradí: nastav `collectionBehavior = [.moveToActiveSpace, .fullScreenAuxiliary]`; ak okno nie je na
  aktívnej ploche, `orderOut`; potom `orderFrontRegardless()`, až potom `NSApp.activate(ignoringOtherApps: true)`
  a `makeKey()`. Skoršia aktivácia prepne používateľa na inú plochu.
- Keď oknu zo scény SwiftUI meníš `collectionBehavior` → stráž ho cez KVO a hneď ho vráť, lebo SwiftUI si pri
  ukázaní a skrytí okna nastaví svoju voľbu (pri okne s pevnou veľkosťou `.fullScreenNone`).
- Keď appka sama mení text, ktorý používateľ zároveň upravuje → nepouži `TextEditor`, ale `NSTextView`
  v `NSViewRepresentable` s vlastným `UndoManager` a po zmene zvonka zavolaj `removeAllActions()`, lebo staré kroky
  Späť ukazujú na iné miesta textu a ⌘Z ho poškodí alebo vyhodí výnimku. Zmeny cez Späť a Znova prenes do modelu
  z `NSUndoManagerDidUndoChange` a `NSUndoManagerDidRedoChange`, `textDidChange` pri nich neprichádza.
- Keď jeden pohľad s vlastným `@State` (napr. políčko na kľúč) slúži viacerým položkám podľa výberu → daj mu
  `.id(položka)`, lebo SwiftUI ho pri prepnutí považuje za ten istý a rozpísaný text v ňom nechá; tajný kľúč by sa
  tak uložil k inej službe. Over to: niečo napíš, prepni výber a políčko musí byť prázdne.
- Keď má okno prijímať odkazy ťahané z prehliadača → nepouži `dropDestination` ani `onDrop`, ale `NSView`
  v `NSViewRepresentable` na pozadí okna s `registerForDraggedTypes([.URL, .string])`, ktorý číta
  `draggingPasteboard`. Safari k odkazu pribaľuje prísľub súboru a SwiftUI vtedy neodovzdá nič, ani adresu. Test musí
  pustiť do okna `NSFilePromiseProvider` s adresou, obyčajný odkaz chybu neukáže.
- Keď má ⌘V fungovať bez kliknutia do poľa → spracuj `paste(_:)` v delegátovi appky, kde končí reťaz odpovedajúcich.
  Text s `.textSelection(.enabled)` však po kliknutí príkaz pohltí a položku ponuky vypne, preto v podtriede
  `NSApplication` prepíš `target(forAction:to:from:)` aj `sendAction(_:to:from:)`: pri needitovateľnom `NSTextView`
  vráť delegáta. Podtriedu vytvor pred `App.main()` čítaním jej `shared`.
- Keď appka zobrazuje údaje z cudzích stránok → číslam daj pri čítaní rozumný strop a prevádzaj ich cez
  `Int(exactly:)`, lebo `Int()` na priveľkom `Double` zhodí celú appku. Obrázky nenačítavaj cez `AsyncImage`, nemá
  limit a malý súbor sa môže rozbaliť na gigabajty: obmedz stiahnuté bajty, over rozmery a zmenši ich cez ImageIO.
- Keď appka spúšťa cudzí program → ukončuj aj jeho podprocesy: ak má vlastnú skupinu (`getpgid(pid) == pid`), pošli
  signál na `-pid`, najprv SIGTERM a po krátkej lehote SIGKILL. Pri zatváraní appky vráť
  z `applicationShouldTerminate` `.terminateLater` a odpovedz až po ich skončení, inak ostanú bežať samy.
- Keď treba overiť okno a používateľovi tá istá appka práve beží → skús ten istý zdrojový súbor (cez symlink)
  v malej skúšobnej appke s vlastným bundle id, nie v jeho bežiacej appke. Poradie okien zistíš
  z `CGWindowListCopyWindowInfo` aj bez snímky obrazovky. Keď skúška kradne fokus alebo prepína plochy, vopred to
  povedz a varianty spoj do jedného behu.
