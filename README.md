# esn-verbali

Skill per Claude che redige i verbali delle assemblee delle sezioni ESN partendo da audio, trascrizione o appunti, e li consegna come .docx impaginato con la carta intestata della sezione.

## Cosa fa

1. Raccoglie i dati formali della seduta (convocazioni, presenze, deleghe, ODG, votazioni) dagli appunti di chi verbalizza. Se non ci sono appunti, li ricava dalla registrazione e produce una bozza con un avviso in testa e tutti i dati ricostruiti evidenziati in giallo, da verificare prima dell'invio.
2. Trascrive l'audio in locale con Whisper, se l'ambiente lo permette; altrimenti chiede una trascrizione fatta con altri strumenti.
3. Omette e segnala i dati sensibili.
4. Scrive lo svolgimento in stile da verbale: terza persona, discorso indiretto, né riassunto né trascrizione.
5. Elenca i punti da verificare e genera il .docx (`AA.MM.GG-Tn.docx`), controllando che i numeri delle votazioni tornino.
6. Su richiesta, prepara il riassunto dell'assemblea in sintassi DokuWiki da incollare nella wiki di sezione e un messaggio breve per il gruppo WhatsApp (decisioni, cose da fare, prossime date).

All'inizio chiede, una volta sola, i dati che di solito si dimenticano (presenti, convocazioni, ODG, orari effettivi, chi presiede e chi verbalizza): sono facoltativi.

La configurazione (`config/sezione.yaml` e la carta intestata) sta dentro la skill: si compila una volta prima di caricarla. Dopo il caricamento la skill è legata all'account: non serve caricare altro sul singolo dispositivo.

## Struttura

```
verbale-assemblea-esn/       la skill
  SKILL.md                   istruzioni per Claude
  config/sezione.yaml        dati della sezione: da compilare
  references/                stile, dati sensibili, trascrizione, formato dei dati
  scripts/transcribe.py      trascrizione locale (faster-whisper)
  scripts/build_verbale.py   generazione del .docx (python-docx, pyyaml)
  assets/esempio_verbale.json
examples/milano-bicocca/     configurazione di esempio di ESN Milano-Bicocca
```

## Come adattarla alla propria sezione

1. Compila `verbale-assemblea-esn/config/sezione.yaml` (nome, cariche, mailing list).
2. Esporta la carta intestata della sezione in .docx (da Google Docs: File > Scarica > Microsoft Word), mettila in `verbale-assemblea-esn/assets/carta_intestata.docx` e indica il percorso in `carta_intestata`.
3. Comprimi la cartella `verbale-assemblea-esn` in un .zip.

## Installazione

- **Claude (app e web):** carica lo .zip dalle impostazioni di Claude, nella sezione dedicata alle skill. La trascrizione dell'audio di solito non è disponibile in questo ambiente: la skill chiederà la trascrizione.
- **Claude Code:** le skill attivate nell'account Claude si caricano anche in Claude Code se si accede con lo stesso account; in alternativa si copia la cartella in `~/.claude/skills/`. Qui la trascrizione locale funziona dopo `pip install faster-whisper python-docx pyyaml`.

## Privacy

L'audio di un'assemblea contiene dati personali dei soci. Annunciate la registrazione all'apertura della seduta, usate solo account della sezione, preferite la trascrizione locale e cancellate audio e trascrizione dopo l'approvazione del verbale. Non caricate in questo repository verbali reali, trascrizioni o elenchi di soci.

## Licenza

MIT, vedi `LICENSE`. La carta intestata di ciascuna sezione non è inclusa nel repository: ogni sezione usa la propria. Logo e marchio ESN non sono coperti dalla licenza.
