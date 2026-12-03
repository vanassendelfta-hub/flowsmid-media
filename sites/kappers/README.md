# Kapperspagina (kappers.flowsmid.nl)

Landingspagina van Flowsmid voor kappers en barbers: de afsprakensite in lease.

- `index.html` is de pagina zoals hij live staat. Kleine tekstwijzigingen kun je hier direct doen.
- `bron/` bevat de losse inhoud (`pagina.html`), de eigen stijl (`pagina.css`) en `build.py`. Dat script zet de pagina in elkaar met de stijl, het menu en de intro van flowsmid.nl (uit opgeslagen kopieën van de homepage en /werk).
- `img/` zijn schermopnames van de intro's van de voorbeeldontwerpen. Dat zijn concepten, geen klanten: de pagina toont alleen de intro en linkt er niet naar. Alleen de algemene demo (kapperdemo.flowsmid.nl) is gelinkt.
- Prijzen en voorwaarden op de pagina volgen het leasecontract in `flowsmid.contract_sjablonen`. Verandert het contract, pas dan ook de pagina aan.
- `build.sh` + `vercel.json` gaan naar het Vercel-project `kappers`; de build haalt de bestanden van deze branch op via jsDelivr, vastgepind op een commit.
