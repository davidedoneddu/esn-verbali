# Riassunto dell'assemblea per la wiki (DokuWiki)

Il riassunto serve a chi apre la pagina dell'assemblea sulla wiki di sezione: deve far capire in un minuto cosa è stato deciso e cosa c'è da fare. Il verbale resta il documento ufficiale e va linkato.

## Contenuto

1. **Intestazione:** tipo e numero dell'assemblea, data, luogo, link al verbale (Google Doc o PDF, se l'utente lo fornisce; altrimenti un segnaposto da sostituire).
2. **In breve:** 3-5 righe sui temi principali della seduta.
3. **Decisioni e votazioni:** una riga per votazione con quesito ed esito (approvato / non approvato, con i numeri).
4. **Punti discussi:** per ogni punto dell'ODG una o due righe sul contenuto, senza ripetere il verbale.
5. **Cose da fare:** attività decise o promesse in assemblea, con chi se ne occupa e la scadenza, se sono state dette. Se manca il responsabile, scrivi "da definire".
6. **Prossime date:** eventi e scadenze annunciati.

Niente dati personali oltre ai nomi e ai ruoli già nel verbale, niente dati omessi, niente `[VERIFICARE]` irrisolti: se un dato non è confermato, lascialo fuori dal riassunto.

## Sintassi DokuWiki

- Titoli: `====== Titolo ======` (livello 1), `===== Sezione =====` (livello 2), `==== Sottosezione ====` (livello 3). Più segni di uguale = titolo più grande.
- Elenco puntato: due spazi, asterisco, spazio: `  * voce`. Elenco numerato: `  - voce`. Sottolivello: due spazi in più.
- Grassetto `**testo**`, corsivo `//testo//`.
- Link: `[[https://indirizzo|testo del link]]`; link interno alla wiki: `[[namespace:pagina|testo]]`.
- Tabella: `^ Intestazione ^ Intestazione ^` per la riga di intestazione, `| cella | cella |` per le righe.
- Una riga vuota separa i paragrafi.

Se l'utente ti mostra una pagina di assemblea già presente sulla wiki, segui la sua struttura e i suoi titoli invece dello schema qui sopra.

## Esempio (dati di fantasia)

```
====== III Assemblea Ordinaria - 15/03/2027 ======

**Luogo:** Sala riunioni della sede · **Verbale:** [[https://docs.google.com/...|Verbale 27.03.15-O3]]

===== In breve =====
Approvati il bilancio consuntivo e l'attivazione degli Erasmus come soci. Presentato il calendario degli eventi del semestre.

===== Decisioni e votazioni =====
^ Punto ^ Quesito ^ Esito ^
| 2 | Approvazione del bilancio consuntivo | Approvato (9 favorevoli, 0 contrari, 0 astenuti) |
| 3 | Attivazione degli studenti Erasmus come soci | Approvato (7 favorevoli, 1 contrario, 1 astenuto) |

===== Punti discussi =====
  * **Comunicazioni Board:** pubblicato il calendario degli eventi del semestre.
  * **Bilancio consuntivo:** esercizio chiuso in pareggio; proposti aggiornamenti economici trimestrali.

===== Cose da fare =====
  * Presentare un aggiornamento economico trimestrale nella prossima assemblea (Tesoriere)
  * Inviare il calendario degli eventi a tutti i soci (Segretario, scadenza da definire)

===== Prossime date =====
  * 20 marzo: cena di benvenuto
```
