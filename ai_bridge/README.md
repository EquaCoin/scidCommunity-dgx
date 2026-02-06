# Scid-AI Bridge 🤖♟️

Integrazione AI per Scid Community su DGX SPARK (ARM64).

## Funzionalità

- **Analisi posizioni** con Stockfish SF18 (NNUE)
- **Commenti intelligenti** generati automaticamente
- **Analisi partite complete** export da Scid
- **Integrazione LLM** (opzionale) per commenti naturali

## Requisiti

- Python 3.10+
- PyTorch (CPU/GPU)
- Stockfish compilato per ARM64
- Scid Community installato

## Installazione

```bash
# 1. Crea virtual environment
python3 -m venv /home/aintel/scid-ai-env
source /home/aintel/scid-ai-env/bin/activate

# 2. Installa dipendenze
pip install torch transformers chess pandas

# 3. Verifica installazione
cd /home/aintel/scidCommunity-dgx/ai_bridge
python3 scid_ai_bridge.py test
```

## Uso

### Da linea di comando:

```bash
# Analizza una posizione FEN
python3 scid_ai_bridge.py fen "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1" 20

# Analizza una partita PGN
python3 scid_ai_bridge.py analyze partita.pgn [output.txt]

# Test di base
python3 scid_ai_bridge.py test
```

### Da Scid:

1. Esporta la partita in formato PGN
2. Esegui: `tclsh ai_bridge/scid_ai_interface.tcl analyze_game partita.pgn`
3. Importa il file di analisi generato

## Integrazione con Scid (da aggiungere)

Aggiungere al menu Strumenti di Scid (`tcl/tools/optable.tcl`):

```tcl
$w.menu.tools add command -label "Analizza con AI" \
    -command {::optable::analyzeWithAI}
```

## Prestazioni su DGX SPARK

- **128GB RAM unificata**: puoi analizzare database enormi in memoria
- **ARM64 ottimizzato**: Stockfish SF18 compilato nativamente
- **Parallelismo**: analisi multiple simultanee

## Roadmap

- [x] Analisi Stockfish base
- [x] Export formati testuali
- [ ] Integrazione LLM (llama.cpp)
- [ ] Analisi database batch
- [ ] Pattern recognition con PyTorch
- [ ] Suggerimenti apertura basati su AI

## Note

Questo è un work in progress per il porting DGX SPARK di Scid Community.
