# Trascrizione dell'audio

## Prima di iniziare

Chiedi all'utente se i presenti sono stati avvisati della registrazione (va annunciata all'apertura della seduta). Se non lo sono stati, segnalalo ma procedi: la decisione è sua.

Misura la durata dell'audio (`ffprobe -v error -show_entries format=duration -of csv=p=0 file.m4a`). Se supera i 30 minuti e la trascrizione locale è possibile, nella domanda iniziale (una sola, insieme ai dati della seduta) di' quanto potrebbe durare (indicativamente da metà a una volta la durata dell'audio su un portatile senza GPU) e offri la scelta: trascrivere qui oppure farlo fuori con NotebookLM (vedi sotto), che di solito è più veloce. Se l'utente non risponde, procedi con la trascrizione locale.

## Ordine dei tentativi

### 1. Trascrizione locale con `scripts/transcribe.py` (preferita)

Funziona dove puoi eseguire Python con accesso alla rete per la prima installazione: Claude Code, Claude con una cartella del computer collegata, un computer dell'utente. L'audio resta sul dispositivo, che è la soluzione migliore per la privacy.

```bash
pip install faster-whisper        # solo la prima volta
python scripts/transcribe.py assemblea.m4a --out trascrizione.txt \
  --hint "ESN, Erasmus, Plenaria, Board, ODG, Mario Rossi, Anna Bianchi"
```

- `--model`: `small` (predefinito, buon compromesso su CPU), `medium` (più preciso, circa il doppio più lento), `large-v3-turbo` (il più preciso, consigliato con GPU o Mac recenti). Al primo uso il modello viene scaricato da Hugging Face (da circa 0,5 GB a 1,6 GB).
- `--hint`: nomi dei presenti e parole ricorrenti, separati da virgole. Migliorano molto la grafia dei nomi.
- Tempi indicativi su un portatile senza GPU con `small`: da metà a una volta la durata dell'audio. Un'assemblea di due ore può richiedere più di un'ora: avvisa l'utente ed esegui lo script in background se l'ambiente lo permette.
- Formati: m4a, mp3, wav, ogg, webm e la maggior parte dei formati audio e video.
- L'output ha un timestamp `[hh:mm:ss]` a ogni segmento. Se lo script riesce a ricavare l'ora di inizio della registrazione dal nome del file (come `Voce_261130_203931.m4a` o `20261130_203931.m4a`), la scrive in testa e aggiunge a ogni riga anche l'ora reale: `[00:12:34 | 20:52:05]`. Se il nome non contiene l'ora, lo script riporta l'ora dei metadati, che su alcuni telefoni (ad esempio i Samsung) è l'ora di fine e non di inizio: chiedi all'utente quale delle due è giusta, oppure confrontala con un orario detto a voce nella registrazione, e rilancia con `--start 20:39`.

Se l'installazione fallisce per mancanza di rete, se Python non è disponibile o se l'ambiente interrompe i comandi lunghi, non insistere: passa al punto 2.

### 2. Trascrizione fatta dall'utente

Spiega in breve perché non puoi trascrivere qui (o perché conviene farlo fuori) e proponi:

- **NotebookLM con l'account Google della sezione** (il più semplice): nuovo notebook, aggiungi il file audio come fonte (m4a, mp3, wav; fino a 200 MB per file), attendi che venga elaborato, apri la fonte e copia il testo trascritto. Poi incollalo qui o caricalo come file .txt.
- un'app che usa Whisper sul proprio computer (ad esempio MacWhisper su Mac, Buzz su Windows, Mac e Linux): la scelta migliore per la privacy, perché l'audio non esce dal computer;
- Gemini con l'account della sezione, che accetta direttamente il file audio;
- la trascrizione di Google Meet, se la seduta era online.

Le trascrizioni esterne di solito non hanno gli orari a ogni frase: in quel caso orari di entrata, uscita e votazioni non si possono calcolare dall'audio e restano `[VERIFICARE]`, salvo quelli detti a voce. Se la registrazione è più grande di 200 MB, si può dividere in due parti o convertire in mp3 a bitrate più basso prima del caricamento.

Chiedi poi di incollare o caricare la trascrizione. Nel frattempo puoi già preparare intestazione, presenze e ODG con i dati formali.

### 3. Solo appunti

Se non c'è né audio utilizzabile né trascrizione, scrivi il verbale dagli appunti dell'utente, chiedendo i dettagli mancanti punto per punto.

## Limiti da tenere presenti

- Whisper non distingue chi parla: le attribuzioni vanno ricostruite dal contesto e dagli appunti, segnalando con `[VERIFICARE]` quelle incerte.
- I numeri detti a voce (voti, importi, date) vanno sempre confrontati con gli appunti.
- Nomi stranieri e sigle possono uscire storpiati anche con `--hint`: confrontali con l'elenco dei presenti.
