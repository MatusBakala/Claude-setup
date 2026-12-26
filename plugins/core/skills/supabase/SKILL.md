---
name: supabase
description: Poučenia pre prácu so Supabase – knižnica supabase-js (chyby pri rpc a dopytoch, odhlásenie), konektor Supabase MCP, príprava skúšobného projektu a skúšobných účtov. Načítaj pred písaním alebo opravou kódu, ktorý volá supabase-js, a pred prvým volaním nástroja mcp__Supabase__*.
---

# Supabase

## Poučenia

- Keď ošetruješ chybu pri `rpc()` alebo `from()` zo `supabase-js` → daj ju ako druhý parameter `.then(ok, chyba)`,
  lebo výsledok nie je Promise a `.catch` na ňom nemusí existovať. Dopyt sa navyše odošle až pri `.then` alebo `await`,
  takže samotné volanie bez nich neurobí nič. Chyba z databázy príde v `{ error }`, preto kontroluj aj ju.
- Keď treba databázu pripraviť (schéma, migrácie, skúšobné údaje) a Supabase MCP je pripojený → sprav to sám a výsledok
  over dopytom, namiesto toho, aby si používateľovi dával SQL na vkladanie. Najprv si potvrď, že máš správny projekt.
  Do ostrej databázy zapisuj len na výslovný pokyn, čítať ju môžeš.
- Keď píšeš odhlásenie → over, že prihlásenie z úložiska zariadenia naozaj zmizlo, a inak ho zmaž sám, lebo
  `auth.signOut()` chybu nevyhodí, len ju vráti v `{ error }`, a pri vypršanom prihlásení bez siete ho môže nechať
  uložené. Po návrate siete je potom človek znova prihlásený. Vyskúšaj aj zavretie stránky počas odhlasovania.
- Keď potrebuješ skúšobné účty → založ ich priamo v databáze skúšobného projektu (`auth.users` a `auth.identities`,
  heslo ako bcrypt, textové polia s tokenmi prázdne, nie `null`) a over ich skutočným prihlásením. Nepoužívaj
  registráciu, lebo tá pošle potvrdzovací e-mail na vymyslenú adresu. V ostrom projekte to nerob.
