# Football History

Archivio consultabile dei risultati calcistici disponibili dal 1950. Sito statico gratuito, aggiornato tramite GitHub Actions.

## Pubblicazione
1. In GitHub apri **Settings → Pages**.
2. In **Build and deployment**, seleziona **Deploy from a branch**, branch **main**, cartella **/(root)** e salva.
3. In **Actions**, abilita i workflow se richiesto. Avvia manualmente **Update Football History data** con **Run workflow**.

Il sito sarà pubblicato all'indirizzo `https://wbaumiao-oss.github.io/Football-History/` quando GitHub Pages avrà completato il deployment.

## Dati e limiti
Il sito mostra esclusivamente risultati importati da fonti pubbliche: non contiene risultati inventati. La copertura è parziale e dipende dai dataset disponibili. Non equivale a un archivio completo di tutti i campionati, divisioni e calcio femminile dal 1950.

Fonti e condizioni: vedere [SOURCES.md](SOURCES.md). Gli aggiornamenti sono programmati ogni sei ore, ma non sono in tempo reale e dipendono da GitHub Actions e dai fornitori.

## Avvio locale
Richiede Python 3.10+:
```bash
python scripts/import_and_export.py
python -m http.server 8000
```
Apri http://localhost:8000.
