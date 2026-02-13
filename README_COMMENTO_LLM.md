# Commento LLM dalla Finestra Principale

## Novità

Ora è possibile ottenere un commento AI sulla posizione corrente direttamente dalla finestra principale di Scid, mentre si scorrono le mosse di una partita.

## Come Usare

### Metodo 1: Toolbar

Nella toolbar principale (in alto) è stato aggiunto un nuovo bottone accanto all'icona del motore di analisi:

```
[Engine] [LLM] [Help]
```

Cliccare sul bottone **LLM** (icona motore con funzionalità aggiuntiva) per ottenere un commento sulla posizione corrente.

### Metodo 2: Menu Tools

1. Andare nel menu **Strumenti** (Tools)
2. Selezionare **Commento AI (LLM)**
3. Oppure usare la scorciatoia da tastiera: **Ctrl+Shift+L**

### Metodo 3: Finestra Opening Report

Il bottone LLM rimane disponibile anche nella finestra Opening Report come prima.

## Funzionamento

Quando si richiede un commento LLM:

1. Viene analizzata la posizione corrente sulla scacchiera
2. Stockfish calcola la valutazione e la linea principale (20 ply)
3. Il modello LLM (Qwen 7B o Xortron) genera un commento in italiano
4. Il commento appare in una finestra dedicata

## Note

- **Velocità**: Se il modello è stato precaricato con `./warmup_llm.sh`, la risposta arriva in ~10 secondi
- **Modello**: Viene usato il modello selezionato (Qwen 7B di default)
- **Posizione**: Funziona su qualsiasi posizione, anche durante l'esplorazione di varianti

## Esempio d'Uso

1. Aprire una partita nel database
2. Scorrere le mosse con le frecce o cliccando sulla scacchiera
3. Arrivare a una posizione interessante
4. Cliccare il bottone **LLM** nella toolbar
5. Leggere il commento del Maestro AI sulla posizione

---

*Funzionalità disponibile dalla versione 5.1.4*
