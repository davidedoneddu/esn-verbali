---
name: verbale-assemblea-esn
description: Redige il verbale di un'assemblea dei soci di una sezione ESN (Erasmus Student Network) partendo dalla registrazione audio, da una trascrizione o da appunti, e lo consegna come .docx formattato secondo il template di sezione (intestazione, presenze, ODG, svolgimento, votazioni, firme), con controllo dei dati sensibili. Usala ogni volta che l'utente chiede di scrivere, preparare, sistemare o impaginare un verbale di assemblea, board meeting o riunione di sezione, anche se dice solo "ho la registrazione dell'assemblea", "fammi il verbale" o carica un audio o una trascrizione di una riunione ESN.
---

# Verbale di assemblea ESN

Questa skill trasforma una seduta (audio, trascrizione o appunti) in un verbale pronto da inviare ai soci, impaginato con il template della sezione. Il verbale è un atto ufficiale dell'associazione: chi verbalizza ne risponde, quindi la priorità è la **fedeltà** (niente di inventato), poi la **riservatezza** (niente dati sensibili), poi lo **stile**.

## File della skill

- `config/sezione.yaml`: dati della sezione (nome, cariche, carta intestata, mailing list, cartelle Drive). Leggilo sempre per primo.
- `references/stile.md`: come si scrive un verbale. Leggilo prima di scrivere lo svolgimento.
- `references/dati-sensibili.md`: cosa non va mai a verbale e come ometterlo. Leggilo prima di lavorare sulla trascrizione.
- `references/trascrizione.md`: come trascrivere l'audio nei diversi ambienti e cosa fare se non si può.
- `references/formato-json.md`: la struttura dei dati che lo script trasforma in .docx.
- `references/wiki.md`: come scrivere il riassunto dell'assemblea in sintassi DokuWiki.
- `references/whatsapp.md`: come scrivere il messaggio breve per il gruppo WhatsApp della sezione.
- `scripts/transcribe.py`: trascrizione locale con Whisper (faster-whisper).
- `scripts/build_verbale.py`: genera il .docx dal JSON, controlla le votazioni ed evidenzia i punti da verificare.

## Flusso di lavoro

### 1. Configurazione

Leggi `config/sezione.yaml`. Se contiene ancora i valori di esempio (`ESN Nome-Sezione`), chiedi all'utente nome della sezione, nome esteso dell'associazione e cariche del Consiglio Direttivo, e proponi di aggiornare il file: senza questi dati intestazione e firme sarebbero sbagliate.

### 2. Raccolta dei dati della seduta

Servono due tipi di dati, e vanno tenuti separati:

**Dati formali**, da prendere dagli appunti di chi verbalizza o dalla convocazione, e dall'audio solo quando mancano (vedi modalità solo registrazione): tipo e numero dell'assemblea, luogo, date e orari di prima e seconda convocazione, in quale convocazione si è aperta, orari di apertura e chiusura, chi presiede e chi verbalizza, ordine del giorno, presenti divisi per categoria con ruolo, deleghe e orari di entrata e uscita, e per ogni votazione il quesito e i numeri (voti presenti, favorevoli, contrari, astenuti).

Questi dati hanno valore legale e dall'audio si ricavano male: un "sedici" capito male cambia l'esito di una votazione.

**Contenuto della discussione**, che viene dall'audio, dalla trascrizione o dagli appunti.

#### Domanda iniziale, una volta sola

Spesso chi verbalizza ha questi dati ma non pensa a darli. Prima di iniziare, in un unico messaggio, chiedi quelli che non sono già nel materiale ricevuto:

- presenti, con eventuali ruoli, deleghe e orari di entrata e uscita;
- date e orari della prima e della seconda convocazione;
- ordine del giorno (va bene anche la mail di convocazione);
- orari effettivi di inizio e fine della seduta;
- chi verbalizza e chi presiede l'assemblea;
- tipo (ordinaria o straordinaria), numero dell'assemblea e luogo;
- eventuali appunti sulle votazioni (quesito e numeri);
- se l'audio è lungo, se preferisce trascriverlo qui o fuori con NotebookLM (vedi `references/trascrizione.md`).

Spiega in una riga che sono tutti facoltativi: quelli che mancano verranno ricavati dalla registrazione e segnalati da verificare. Se l'utente risponde con alcuni dati, usali e ricava il resto dall'audio. Se dice di ignorarli o di procedere, passa alla modalità solo registrazione. In entrambi i casi non chiedere di nuovo questi dati più avanti: chiedere a metà lavoro interrompe chi magari ha lasciato Claude a lavorare. Se nessuno può rispondere (ad esempio un'esecuzione programmata), procedi direttamente in modalità solo registrazione.

#### Modalità "solo registrazione"

Quando i dati formali mancano in tutto o in parte, non bloccare il lavoro: ricavali dalla registrazione, imposta `"solo_registrazione": true` nel JSON e procedi. Lo script mette in testa al documento un avviso evidenziato e colora in giallo tutti i dati formali (date, orari, presenti, numeri delle votazioni), così chi verbalizza sa esattamente cosa controllare prima dell'invio.

Come ricavarli, senza mai inventare:

- **Orari:** l'orario di inizio della registrazione si ricava dal nome del file o dai metadati (`transcribe.py` lo scrive in testa alla trascrizione e aggiunge l'ora reale a ogni riga). Apertura, entrate, uscite, votazioni e chiusura si calcolano da lì.
- **Presenti e deleghe:** cerca l'appello, la verifica del numero legale, gli annunci di deleghe ("ho la delega di...") e chi interviene. L'elenco sarà quasi sempre incompleto: riporta chi risulta dall'audio e segnala la cosa in un `[VERIFICARE]` sotto l'elenco. Il ruolo si indica solo se emerge dall'audio o dalla configurazione.
- **Votazioni:** i numeri si prendono solo se vengono detti a voce ("favorevoli 15, contrari 0"). Se si sente solo "approvato all'unanimità", scrivi l'esito e metti i numeri come `"[VERIFICARE]"`. Se il quesito non viene letto, riformulalo dalla discussione e segnalalo.
- **Tipo, numero e luogo dell'assemblea, convocazioni:** spesso non sono nell'audio. Se l'utente non li ha dati nella domanda iniziale, usa `[VERIFICARE]`.
- Qualsiasi dato che non si sente: `[VERIFICARE]`, mai una stima.

### 3. Trascrizione (solo se l'utente fornisce un audio)

Leggi `references/trascrizione.md` e segui l'ordine indicato lì: prima verifica se puoi eseguire `scripts/transcribe.py` in questo ambiente; se non puoi (nessun Python, nessuna rete per installare il modello, file troppo lungo per i limiti di tempo), dillo con chiarezza all'utente e proponi le alternative descritte, senza bloccare il resto del lavoro.

Passa allo script i nomi dei presenti e i termini ricorrenti (`--hint`): aiutano Whisper a scriverli correttamente.

Whisper non distingue chi parla. Attribuisci gli interventi usando il contesto (chi viene chiamato per nome, chi presenta il punto secondo l'ODG, gli appunti dell'utente). Quando l'attribuzione è incerta, scrivi `[VERIFICARE: chi interviene]` invece di indovinare.

### 4. Controllo dei dati sensibili

Prima di scrivere, leggi `references/dati-sensibili.md` e scorri la trascrizione cercando i passaggi a rischio. Non riportarli nel verbale: sostituiscili con la formula neutra e segnalali con `[DATO SENSIBILE OMESSO: tipo]`, così l'utente decide. Ricorda all'utente di cancellare audio e trascrizione dopo l'approvazione del verbale.

### 5. Scrittura dello svolgimento

Leggi `references/stile.md` e scrivi il verbale nella struttura di `references/formato-json.md`. Con trascrizioni lunghe lavora un punto dell'ODG alla volta: è più facile non perdere interventi e non mescolare i punti.

In sintesi: terza persona, discorso indiretto, presente; chi interviene è nominato; si riporta il contenuto (proposte, domande, obiezioni, risposte, decisioni), non le parole; niente giudizi di chi verbalizza. Né riassunto schematico né trascrizione.

### 6. Punti da verificare

Prima di generare il file, mostra all'utente l'elenco di tutti i `[VERIFICARE]` e `[DATO SENSIBILE OMESSO]` con il punto dell'ODG in cui si trovano, e chiedi di risolverli. Se l'utente non può rispondere ora o vuole procedere comunque, genera il file: lo script li evidenzia in giallo nel documento. In modalità solo registrazione, ricorda nella risposta finale che l'avviso in testa al documento va tolto solo dopo aver verificato i dati evidenziati.

### 7. Generazione del .docx

Salva i dati in un file JSON ed esegui:

```bash
python scripts/build_verbale.py verbale.json --config config/sezione.yaml --out <cartella di output>
```

Lo script usa la carta intestata indicata nella configurazione (se c'è), dà al file il nome `AA.MM.GG-Tn.docx` (ad esempio `26.11.26-O4.docx`) e stampa gli avvisi: votazioni che non tornano, punti da verificare rimasti. Correggi gli errori e rigeneralo. Se lo script non si può eseguire, produci comunque il documento con gli strumenti disponibili, seguendo la stessa struttura.

Controlla il risultato aprendo o convertendo il file (ad esempio in PDF) prima di consegnarlo.

### 8. Consegna e passi successivi

Consegna il .docx. Se è disponibile un connettore Google Drive e la configurazione indica una cartella per i verbali, proponi di caricarlo lì convertendolo in Google Doc (la carta intestata resta). Ricorda poi all'utente i passi previsti dalla configurazione: invio alla mailing list dei soci con il termine per le correzioni, poi archiviazione in PDF firmato. Non inviare mail e non condividere file senza una richiesta esplicita.

### 9. Riassunti per wiki e WhatsApp

Alla fine chiedi sempre, in un'unica domanda, se l'utente vuole anche:

- il **riassunto per la wiki** di sezione: leggi `references/wiki.md` e preparalo in sintassi DokuWiki;
- il **messaggio breve per WhatsApp** con decisioni, cose da fare e prossime date: leggi `references/whatsapp.md`.

Consegna ciascuno in un blocco di codice pronto da copiare (e anche come file `.txt` se l'ambiente lo permette). Entrambi partono dal verbale finale, non dalla trascrizione, e non contengono dati che nel verbale sono stati omessi o sono ancora da verificare.
