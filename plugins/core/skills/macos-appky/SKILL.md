---
name: macos-appky
description: Poučenia pre programovanie appiek pre macOS v SwiftUI a AppKit – appka v lište (MenuBarExtra, LSUIElement), otváranie okien vpredu a nad appkou na celú obrazovku, textový editor a kroky Späť, políčka pri prepínaní výberu, skúšanie okien bez zásahu do bežiacej appky. Načítaj pred prácou na oknách, ponuke, nastaveniach alebo editore macOS appky a pri chybe typu „okno sa otvorí na pozadí“.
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
- Keď treba overiť okno a používateľovi tá istá appka práve beží → skús ten istý zdrojový súbor (cez symlink)
  v malej skúšobnej appke s vlastným bundle id, nie v jeho bežiacej appke. Poradie okien zistíš
  z `CGWindowListCopyWindowInfo` aj bez snímky obrazovky. Keď skúška kradne fokus alebo prepína plochy, vopred to
  povedz a varianty spoj do jedného behu.
