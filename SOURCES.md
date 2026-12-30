# Fonti e licenze

- [OpenFootball football.json](https://github.com/openfootball/football.json) e [OpenFootball world](https://github.com/openfootball/world): dataset pubblici con copertura selettiva per competizione e stagione. Verificare le condizioni del singolo dataset.
- [Mart Jürisoo international_results](https://github.com/martj42/international_results): risultati internazionali maschili; dataset indicato come CC0.
- [OpenLigaDB](https://www.openligadb.de/en/license): API pubblica senza registrazione o chiave, con molte leghe oltre alla Bundesliga. L'importazione interroga l'elenco delle leghe disponibili per la stagione corrente e acquisisce le partite di calcio pubblicate. Licenza ODbL 1.0: attribuzione richiesta e obblighi share-alike per database derivati redistribuiti.

La copertura non è completa di tutti i campionati, divisioni, squadre, categorie femminili e partite dal 1950. Le fonti possono cambiare disponibilità, struttura e licenze. Nessun risultato viene generato artificialmente.
- [open-matchday](https://github.com/oladeeayo/open-matchday): archivio CSV aggiornato quotidianamente con 147 competizioni per la stagione 2026/27, incluse leghe nazionali, coppe e tornei internazionali. Importato come fonte supplementare per risultati e calendari; i punteggi già presenti nel nostro archivio non vengono sovrascritti. **Condizioni dichiarate dal progetto: uso informativo, di ricerca, educativo e non commerciale; non è consentita la rivendita o redistribuzione come feed commerciale.** Attribuzione: open-matchday contributors; upstream e limiti descritti nel repository.
- [Football-Charts – Football Results Dataset](https://github.com/ddevetak/football-results-dataset): risultati recenti per 92 leghe in 42 paesi (stagioni 2023–2026), licenza CC BY 4.0. Importato come fonte supplementare e deduplicato per data e squadre; attribuzione a Damir Devetak / football-charts.com.

- Correzioni puntuali dei risultati: referti e match center ufficiali dei club/organizzatori. Ogni voce in `data/results_overrides.json` riporta la fonte ufficiale utilizzata; i punteggi non vengono dedotti.

- Serie A 2026/27 (giornate 6-16): risultati riconciliati con i comunicati ufficiali del Giudice Sportivo della Lega Serie A n. 55, 56, 60, 63, 66, 73, 76 e 85, oltre ai calendari/risultati ufficiali delle squadre per le giornate precedenti. I riferimenti ai comunicati sono conservati nel codice di importazione.
- Serie A 2024/25, 38ª giornata: risultati verificati con [Ahram Online](https://english.ahram.org.eg/NewsContentP/6/546720/Sports/Italy-Serie-A-results-amp%3B-fixtures-Final-matchday.aspx) e [Football Italia](https://football-italia.net/serie-a-results/?season=2024).
