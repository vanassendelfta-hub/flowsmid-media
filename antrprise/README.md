# Antrprise: tabblad Socials

Antrprise (antrprise.flowsmid.nl, Vercel-project `antrprise`) wordt gebouwd uit `src/index.html` plus deze patch.
`build.mjs` in het Vercel-project haalt `socials.mjs` van deze branch op (vastgepind op een commit) en past hem toe op `index.html`.

- Tabblad Socials: de post van de dag met artwork, tekst en hashtags om te kopiëren, acties om af te vinken en een knop "Ik heb hem geplaatst".
- Gegevens: Supabase-project `jhtqfchuirulifpcykko`, tabel `public.social_posts`. Een nieuwe rij maakt via een trigger een taak aan met een herinnering, en die geeft de pushmelding.
- De rijen komen van de geplande taak "Flowsmid: dagelijkse Instagram-post" (draaiboek op branch `instagram`).
- Wijzigen: pas `socials.mjs` aan, commit, en zet de nieuwe commit in `build.mjs` van het Vercel-project.
- Wie `index.html` van de live site haalt om hem aan te passen: die bevat de patch al. De patch slaat zichzelf dan over.

## Product en privé-app (dec 2026)

- `app/`: Antrprise als Flowsmid-product (antrprise.flowsmid.nl, Vercel-project `antrprise`). Ieder een eigen account, Socials met een gekoppeld account (`public.social_accounts`). De Socials-patch zit er al in.
- `prive/`: de privé-app zoals hij was, nu op antrprs.flowsmid.nl (Vercel-project `antrprs`).
- Beide Vercel-projecten halen bij het bouwen de bestanden van deze branch op, vastgepind op een commit in hun `build.mjs`.
