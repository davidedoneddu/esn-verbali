# Struttura del JSON per `build_verbale.py`

Un esempio completo è in `assets/esempio_verbale.json`.

```json
{
  "solo_registrazione": false,         // true se i dati formali sono ricavati dall'audio, senza appunti
  "tipo": "ordinaria",                 // "ordinaria" o "straordinaria"
  "numero": 4,                         // progressivo nell'anno associativo (nel titolo diventa IV)
  "data": "2026-11-26",                // data della seduta effettiva (AAAA-MM-GG)
  "luogo": "Sala riunioni della sede",
  "prima_convocazione":   {"data": "2026-11-25", "ora": "19:00"},
  "seconda_convocazione": {"data": "2026-11-26", "ora": "19:00"},
  "aperta_in": "seconda",              // "prima" o "seconda"
  "ora_apertura": "19:16",
  "ora_chiusura": "21:27",
  "presidente":    {"nome": "Mario Rossi", "ruolo": "Presidente"},
  "verbalizzante": {"nome": "Anna Bianchi", "ruolo": "Segretario"},
  "presidente_associazione": {"nome": "Chiara Conti"},   // opzionale: chi firma come Presidente se non ha presieduto

  "presenti": {
    "consiglio_direttivo": [
      {"nome": "Mario Rossi", "ruolo": "Presidente", "entra": "19:20", "esce": "20:40",
       "delega_di": "Luca Verdi", "note": ""}
    ],
    "soci_attivi":    [{"nome": "Sara Neri", "ruolo": "HR Manager"}],
    "soci_aspiranti": [{"nome": "Paolo Gialli"}]
  },

  "odg": ["Comunicazioni Board", "Bilancio consuntivo", "Varie ed eventuali"],

  "apertura": ["Paragrafo su modifiche all'ODG, comunicazioni di apertura o nomina dei garanti."],

  "punti": [
    {
      "titolo": "Bilancio consuntivo",
      "blocchi": [
        {"tipo": "paragrafo", "testo": "Il Tesoriere **Mario Rossi** presenta..."},
        {"tipo": "elenco", "voci": ["prima voce;", "seconda voce."]},
        {"tipo": "votazione",
         "modalita": "palese",              // "palese" o "segreta"
         "maggioranza": "semplice",         // solo per le segrete: "semplice" o "assoluta"
         "voti_presenti": 16,
         "quesito": "Approvazione del bilancio consuntivo 2025-2026",   // opzionale ma consigliato
         "favorevoli": 16, "contrari": 0, "astenuti": 0,
         "esito": "l'Assemblea approva il bilancio consuntivo"}
      ]
    }
  ]
}
```

## Note

- I punti in `punti` vanno nello stesso ordine dell'`odg`; lo script li numera.
- `ruolo`, `entra`, `esce`, `delega_di`, `note` dei presenti sono tutti opzionali. `note` si aggiunge in fondo alla riga (es. "con delega di Sara Neri dalle 20:40").
- Nel testo dei paragrafi `**così**` diventa grassetto.
- Qualsiasi testo che contiene `[VERIFICARE` o `[DATO SENSIBILE OMESSO` viene evidenziato in giallo e conteggiato negli avvisi.
- Per un dato formale mancante usa la stringa `"[VERIFICARE]"` (anche al posto di un numero di voti).
- Se presidente e verbalizzante sono la stessa persona, l'intestazione diventa "Presiede e Verbalizza".
- Con `"solo_registrazione": true` lo script aggiunge in testa un avviso evidenziato ("Bozza ricavata solo dalla registrazione...") e evidenzia in giallo date, orari, presenti e numeri delle votazioni. Nel testo libero puoi evidenziare un dato incerto anche con `==così==`.
