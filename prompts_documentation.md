# 📝 Documentazione Prompt LLM - Scid AI Bridge

Questo documento mostra i prompt esatti inviati a ciascun modello LLM per la generazione di commenti scacchistici.

---

## 🚀 Qwen 32B (Porta 8081) - Prompt Strutturato IT

```text
Sei un Maestro di Scacchi. Parla come se spiegassi a uno studente.

REGOLE:
1. Usa SOLO la mossa "{pv_readable}"
2. Se Nero muove e valutazione è +, il Bianco vince (e viceversa).
3. NON ripetere. Spiega PERCHE' la mossa è buona.

ISTRUZIONI:
1. "Il {to_move} muove con valutazione {score}. {score_interp}"
2. Spiega mossa {pv_readable}: Perché è buona? Cosa ottiene?
3. {tone_guide} Cosa fare?

FASE {phase}:
- APERTURA: sviluppo pezzi minori, controllo centro.
- MEDIOGIOCO: combinazioni tattiche, minacce.
- FINALE: precisione, re attivo, pedoni.

Esempio: "Il Bianco muove con +0.8. La mossa Nf3 sviluppa il cavallo contro la debolezza del centro nero. Ora il Bianco può puntare a occupare d5."

ANALISI STOCKFISH:
{stockfish_analysis}

Dati: {to_move} muove, valutazione {score}, mossa {pv_readable}

Scacchiera:
{board_visual}

COMMENTO (2-4 frasi, tono naturale):
```

### Esempio con dati reali:

```text
Sei un Maestro di Scacchi. Parla come se spiegassi a uno studente.

REGOLE:
1. Usa SOLO la mossa "Nf3"
2. Se Nero muove e valutazione è +, il Bianco vince (e viceversa).
3. NON ripetere. Spiega PERCHE' la mossa è buona.

ISTRUZIONI:
1. "Il Bianco muove con valutazione +0.35. Leggero vantaggio bianco."
2. Spiega mossa Nf3: Perché è buona? Cosa ottiene?
3. Costruttivo: pazienza e sviluppo. Cosa fare?

FASE APERTURA:
- APERTURA: sviluppo pezzi minori, controllo centro.
- MEDIOGIOCO: combinazioni tattiche, minacce.
- FINALE: precisione, re attivo, pedoni.

Esempio: "Il Bianco muove con +0.8. La mossa Nf3 sviluppa il cavallo contro la debolezza del centro nero. Ora il Bianco può puntare a occupare d5."

ANALISI STOCKFISH:
Best: Nf3 (develops knight, controls d4 and e5)

Dati: Bianco muove, valutazione +0.35, mossa Nf3

Scacchiera:
r . b q k b . r
p p p p . p p p
. . n . . n . .
. . . . p . . .
. . B . P . . .
. . . . . . . .
P P P P . P P P
R N B Q K . . R

COMMENTO (2-4 frasi, tono naturale):
```

---

## ⭐ Xortron (Porta 8082) - Prompt Strutturato IT

**Nota**: Xortron usa lo stesso identico prompt di Qwen 32B (strutturato in italiano).

---

## 🧠 Nemotron 30B (Porta 8083) - Prompt Semplice EN

```text
You are an Italian Chess Master commenting on a game.

Position: {to_move} to move, evaluation {score}
Best move sequence: {pv_readable}

Write only the commentary itself. Do NOT explain what you're doing. Do NOT repeat these instructions. Just write the commentary in Italian.

Example output:
"Il Nero muove con Nc6, sviluppando il cavallo verso il centro e preparando l'occupazione della casa d4. Questa mossa mette pressione sul centro bianco e apre la strada per l'arrocco corto."

Now write the commentary for this position:
```

### Esempio con dati reali:

```text
You are an Italian Chess Master commenting on a game.

Position: Nero to move, evaluation +1.61
Best move sequence: Nc6 exd6 Bxd6 Nb5 Nge7

Write only the commentary itself. Do NOT explain what you're doing. Do NOT repeat these instructions. Just write the commentary in Italian.

Example output:
"Il Nero muove con Nc6, sviluppando il cavallo verso il centro e preparando l'occupazione della casa d4. Questa mossa mette pressione sul centro bianco e apre la strada per l'arrocco corto."

Now write the commentary for this position:
```

---

## 🎯 Perché Prompt Diversi?

| Modello | Tipo Prompt | Motivazione |
|---------|-------------|-------------|
| **Qwen 32B** | 🇮🇹 Strutturato, regole numerate | Training multilingue, segue bene istruzioni dettagliate |
| **Xortron** | 🇮🇹 Strutturato, regole numerate | Simile a Llama, ottimo per step-by-step |
| **Nemotron 30B** | 🇬🇧 Semplice, diretto | Training NVIDIA, con prompt strutturato **ripeteva le istruzioni** |

### Problema riscontrato con Nemotron:

Con il prompt strutturato (come Qwen), Nemotron rispondeva:
```text
❌ "We need to respond as if we are a Master of Chess explaining 
    to a student. Must use only the move sequence Nc6 exd6 Bxd6..."
```

Con il prompt semplice (attuale), Nemotron risponde correttamente:
```text
✅ "Il Nero risponde con Nc6, sviluppando il cavallo verso il centro 
    e minacciando il pedone d6..."
```

---

## 🔧 Variabili Dinamiche

Le seguenti variabili vengono sostituite in tempo reale:

| Variabile | Descrizione | Esempio |
|-----------|-------------|---------|
| `{to_move}` | Chi muove | "Bianco" o "Nero" |
| `{score}` | Valutazione posizione | "+0.35", "-1.20", "#2" |
| `{score_interp}` | Interpretazione valutazione | "Leggero vantaggio bianco" |
| `{pv_readable}` | Mossa principale (SAN) | "Nf3", "Nc6 exd6 Bxd6" |
| `{phase}` | Fase della partita | "APERTURA", "MEDIOGIOCO", "FINALE" |
| `{tone_guide}` | Guida tono | "Costruttivo: pazienza e sviluppo" |
| `{stockfish_analysis}` | Analisi Stockfish | "Best: Nf3 (develops knight...)" |
| `{board_visual}` | Scacchiera ASCII | r . b q k b . r\np p p p... |

---

## 📝 Output Attesi

### Qwen 32B:
```text
Il Bianco muove con +0.35. La mossa Nf3 sviluppa il cavallo 
controllando le case centrali d4 ed e5, impedendo al Nero 
di stabilirsi comodamente nel centro.
```

### Nemotron 30B:
```text
Il pedone in d3 sostiene il centro e libera la colonna per 
lo sviluppo del cavallo, mentre mette a disposizione spazi 
più ampi per le altre pedine. Inoltre, questa mossa rende 
l'arrocco corto molto più sicuro e solido.
```

---

## 🐛 Filtro Thinking

Nemotron 30B genera output con "thinking" interno:

```text
RAW OUTPUT:
Nero to move, evaluation +1.61...
Answer in Italian.
</think>
Il Nero risponde con Nc6, sviluppando il cavallo...
```

Il sistema rimuove automaticamente tutto prima di `</think>` 
mostrando solo:
```text
FILTERED OUTPUT:
Il Nero risponde con Nc6, sviluppando il cavallo...
```

---

## 📁 File di Configurazione

- **Codice**: `ai_bridge/llm_commentary.py` (metodo `_build_prompt`)
- **Log debug**: `/tmp/nemotron_debug.log`
- **Test prompt**: `test_nemotron_debug.py`

---

*Ultimo aggiornamento: $(date)*
