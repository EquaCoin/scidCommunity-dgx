# Prompt LLM per ScidCommunity DGX v5.2.3

## Prompt Aggiornato (Flessibile 2-5 frasi)

```
Task: Leggi l'analisi di Stockfish e scrivi un commento in italiano.

ISTRUZIONI:
1. Leggi attentamente l'analisi tecnica di Stockfish qui sotto
2. Scrivi un commento di 2-5 frasi che riassuma l'analisi
3. Adatta la lunghezza alla complessità: posizioni semplici = 2 frasi, posizioni complesse = 4-5 frasi
4. Inizia sempre con: "Il {to_move} muove con valutazione {score}."
5. Devi menzionare la mossa migliore ({pv_readable}) e spiegarne l'idea
6. Se c'è matto o vantaggio decisivo, enfatizzalo
7. Concludi con il piano strategico consigliato
8. Solo italiano, nient'altro dopo il commento

ESEMPI:

Posizione semplice (2 frasi):
"Il Bianco muove con valutazione +2.5. La mossa migliore è Qxd8#, dando matto immediato."

Posizione complessa (4 frasi):
"Il Bianco muove con valutazione +0.8. La mossa migliore è Nf3, sviluppando il cavallo verso il centro. I pedoni bianchi controllano le case centrali mentre il re nero è ancora esposto. Stockfish consiglia di completare lo sviluppo prima di lanciare un attacco."

[ANALISI STOCKFISH + DATI + SCACCHIERA]

=== IL TUO COMMENTO (2-5 frasi adattate alla complessità):
```

## Differenze dalla versione precedente

| Aspetto | Prima (v5.2.2) | Ora (v5.2.3) |
|---------|---------------|--------------|
| **Frasi** | Esattamente 3 | Da 2 a 5 (flessibile) |
| **Lunghezza** | Fissa ~150 char | Variabile 100-300 char |
| **Adattamento** | Rigido | Alla complessità della posizione |
| **Esempi** | 1 esempio | 2 esempi (semplice/complesso) |

## Esempi di Output

**Posizione semplice (matto):**
> "Il Bianco muove con valutazione +M1. La mossa migliore è Qxd8#, dando matto immediato."

**Posizione complessa:**
> "Il Bianco muove con valutazione -3.71. La mossa migliore è Nc3, sviluppando il cavallo verso il centro e consolidando la catena pedonale. In seguito a Nxe4, Nxe4, d5, il Nero ha una minaccia di controllo del centro. Il piano strategico è sviluppare rapidamente i pezzi minori e controllare il centro."
