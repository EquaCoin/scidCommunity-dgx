# Integrazione LLM (Qwen/Xortron) in Scid

Questa versione di ScidCommunity DGX include l'integrazione con modelli LLM locali
per la generazione di commenti scacchistici in italiano.

## Modelli supportati

| Modello | Dimensione | Velocità | Qualità | Stato |
|---------|------------|----------|---------|-------|
| Qwen 2.5 7B | 4.4 GB | Veloce | Buona | ✅ Disponibile |
| Qwen 2.5 3B | 2.0 GB | Molto veloce | Discreta | ✅ Disponibile |
| Xortron Q8 | 24 GB | Lento | Eccellente | ✅ Disponibile |

## Utilizzo

### 1. Precaricamento (Consigliato)

Per evitare attese al primo utilizzo, precaricare il modello:

```bash
cd /home/aintel/scidCommunity-dgx/ai_bridge
./warmup_llm.sh
```

Selezionare il modello desiderato (1=Qwen 7B, 2=Xortron).
Il server rimarrà attivo in background.

### 2. Utilizzo in Scid

1. Aprire una partita in Scid
2. Andare in **Strumenti → Opening Report**
3. Cliccare su **"🧠 Commento LLM"**
4. Selezionare il modello
5. Attendere la generazione del commento

### 3. Arresto del server

```bash
./warmup_llm.sh  # Selezionare opzione 3
```

Oppure:
```bash
pkill -f llama-server
```

## Requisiti

- NVIDIA DGX SPARK (o equivalente con GPU CUDA)
- llama.cpp compilato con supporto CUDA
- Modelli GGUF in `/home/aintel/llama.cpp/models/`

## Architettura

```
Scid (Tcl) → scid_ai_bridge.py → llm_commentary.py → llama-server → Modello LLM
```

Il server llama-server rimane in memoria dopo il primo caricamento,
rendendo le successive analisi quasi istantanee.

## Test rapido

```bash
cd /home/aintel/scidCommunity-dgx/ai_bridge
python3 scid_ai_bridge.py commentary "<FEN>" 20 qwen7b
```

## Risoluzione problemi

**Il server non si avvia:**
- Verificare che llama-server esista: `ls /home/aintel/llama.cpp/build/bin/llama-server`
- Verificare che il modello esista: `ls /home/aintel/llama.cpp/models/*.gguf`

**Timeout nella generazione:**
- Eseguire `./warmup_llm.sh` prima di usare Scid
- Il primo caricamento può richiedere 2-3 minuti

**Errore di connessione:**
- Verificare che il server sia attivo: `curl http://127.0.0.1:8081/health`
- Riavviare il server con `./warmup_llm.sh`
