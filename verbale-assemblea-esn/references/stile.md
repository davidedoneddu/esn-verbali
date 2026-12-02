# Come si scrive un verbale

Il verbale non è un riassunto schematico e non è una trascrizione parola per parola. Deve permettere a un socio assente di capire, per ogni punto dell'ordine del giorno, cosa è stato presentato, quali posizioni sono emerse, cosa è stato chiarito e cosa è stato deciso.

## Regole

- **Terza persona, forma impersonale, discorso indiretto, presente.** Mai "io" o "noi". "Il Tesoriere presenta...", "Viene chiarito che...", "Si concorda di...".
- **Chi parla si nomina.** Nome e cognome; se la persona ha una carica (Board, Board Supporter, referenti) il ruolo va prima del nome o tra parentesi ("Il Tesoriere Mario Rossi", "Anna Bianchi (HR Manager)"). Dopo la prima citazione basta il ruolo o il nome.
- **Contenuto, non forma.** Restano proposte, domande, obiezioni, risposte, numeri, scadenze, decisioni. Spariscono intercalari, battute, ripetizioni, saluti, digressioni fuori tema, problemi tecnici ("si sente?").
- **Nessun giudizio di chi verbalizza.** Niente aggettivi o valutazioni che chi parla non ha espresso. Un parere si attribuisce: "Anna Bianchi esprime il proprio disaccordo".
- **Interventi uguali si uniscono**: "Anna Bianchi e Luca Verdi osservano che...".
- **Prosa per le discussioni**, elenchi puntati solo per liste concrete (date, proposte multiple, attività svolte, novità di un documento).
- **Lunghezza proporzionata.** Un punto informativo: poche righe. Un punto con dibattito: un periodo per ogni intervento che aggiunge qualcosa di nuovo.
- **Numeri, date, importi esatti**, come sono stati detti. Se incerti: `[VERIFICARE: ...]`.

## Tre modi di scrivere lo stesso intervento

- Troppo schematico: "Orario assemblee: discussione. Rinviato."
- Troppo letterale: "Luca dice: 'Allora, io sinceramente non sono d'accordo, cioè, alle sei e mezza chi lavora non ce la fa ad arrivare, ecco.'"
- Corretto: "Luca Verdi si dichiara contrario ad anticipare le assemblee alle 18:30, ritenendo che renderebbe più difficile la partecipazione dei soci che lavorano."

## Formule ricorrenti

| Situazione | Formula |
|---|---|
| Apertura di un punto | Il/La [Ruolo] [Nome Cognome] presenta / aggiorna i presenti su... |
| Domanda | [Nome Cognome] chiede se / come mai... |
| Risposta senza autore preciso | Viene chiarito che... / Viene precisato che... |
| Proposta | [Nome Cognome] propone di... |
| Esito senza voto | La proposta viene accolta / non viene accolta. / Si concorda di... |
| Parere senza voto | I presenti esprimono un parere favorevole, senza votazione formale. |
| Punto saltato | L'Assemblea vota all'unanimità (N voti favorevoli) il rinvio del punto all'ordine del giorno. |
| Varie ed eventuali vuote | Non emergono ulteriori questioni da discutere. |
| Garanti | All'apertura dell'assemblea si rende necessaria l'elezione di due soci a Garanti dell'Assemblea, [Nome] e [Nome]... |

## Votazioni

Le votazioni hanno valore deliberativo: nel JSON vanno sempre come blocco `votazione` (vedi `formato-json.md`), così lo script le scrive con la formula standard e controlla che i numeri tornino. Il testo che precede la votazione (discussione) va in un normale paragrafo; dopo la votazione si può aggiungere un paragrafo su quanto deciso in seguito (es. un rinvio, un mandato a riformulare).

Quesito e numeri si prendono solo dai dati formali forniti dall'utente.

## Esempio di punto ben scritto (nomi di fantasia)

**3. Bilancio consuntivo**

Il Tesoriere Mario Rossi presenta il bilancio consuntivo dell'esercizio. Evidenzia che l'esercizio si chiude in pareggio e che le spese principali hanno riguardato gli eventi di accoglienza e il materiale promozionale.

Anna Bianchi conferma di aver revisionato il documento e di averne verificato la coerenza dei numeri. Luca Verdi propone di presentare aggiornamenti economici trimestrali in assemblea; il Tesoriere accoglie il suggerimento.

[votazione: palese, 16 presenti, 16 favorevoli, 0 contrari, 0 astenuti, "l'Assemblea approva il bilancio consuntivo"]
