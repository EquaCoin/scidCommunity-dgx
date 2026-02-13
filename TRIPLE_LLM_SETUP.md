# Setup Triple LLM - Qwen 32B + Xortron + Nemotron 30B

Configurazione completa con **tutti e 3 i modelli LLM** simultaneamente su porte diverse.

## 🎯 Configurazione

| Modello | Porta | Dimensione | Velocità | Qualità | Uso Ideale |
|---------|-------|------------|----------|---------|------------|
| **Qwen 32B** ⭐ | 8081 | 19 GB | Media (~20s) | Eccellente | **Default** - Bilanciato |
| **Xortron** | 8082 | 24 GB | Lenta (~45s) | Eccellente | Qualità massima |
| **Nemotron 30B** | 8083 | 23 GB | Media (~25s) | Eccellente (NVIDIA MoE) | Enterprise |

**Totale RAM/VRAM utilizzata**: ~66 GB / 128 GB disponibili

## 🚀 Avvio

### Automatico (consigliato)

```bash
cd ~/scidCommunity-dgx/ai_bridge
./warmup_llm.sh
```

Seleziona l'opzione desiderata:
- `1` - **Qwen 32B** (consigliato - bilanciato) ⭐
- `2` - Xortron (qualità max)
- `3` - Nemotron 30B (NVIDIA)
- `4` - **Tutti e 3** (consigliato per switch istantaneo)
- `5` - Ferma tutti i server

### Manuale

```bash
# Terminale 1 - Qwen 32B (default)
/home/aintel/Downloads/llama.cpp/build/bin/llama-server \
    -m /home/aintel/models/Qwen2.5-32B-Instruct-Q4_K_M.gguf \
    --port 8081 --threads 8 -ngl 9999 --chat-template chatml --ctx-size 8192 &

# Terminale 2 - Xortron  
/home/aintel/Downloads/llama.cpp/build/bin/llama-server \
    -m /home/aintel/models/Xortron_GGUF_Q8.gguf \
    --port 8082 --threads 8 -ngl 9999 --chat-template llama3 --ctx-size 8192 &

# Terminale 3 - Nemotron 30B
/home/aintel/Downloads/llama.cpp/build/bin/llama-server \
    -m /home/aintel/models/NVIDIA-Nemotron-3-Nano-30B-A3B-Q4_K_M.gguf \
    --port 8083 --threads 8 -ngl 9999 --chat-template llama3 --ctx-size 8192 &
```

## 🎮 Uso in Scid

Il sistema **sceglie automaticamente** la porta in base al modello selezionato:

| Selezione in Scid | Porta | Modello |
|-------------------|-------|---------|
| **Qwen 32B** (default) | 8081 | Bilanciato qualità/velocità ⭐ |
| **Xortron** | 8082 | Qualità massima |
| **Nemotron 30B** | 8083 | NVIDIA Enterprise |

### Switch rapido

In Scid, quando richiedi il commento LLM:
1. Seleziona il modello dal menu a discesa
2. Lo switch è **istantaneo** (i modelli sono già in memoria!)

### Quale modello scegliere?

| Scenario | Modello Consigliato | Perché |
|----------|---------------------|--------|
| **Uso generale** | **Qwen 32B** | Best bang for the buck |
| Studio rapido partite | **Qwen 32B** | Buona qualità, buona velocità |
| Posizione critica/complessa | Nemotron 30B | Analisi profonda NVIDIA |
| Analisi torneo/professionale | Nemotron 30B | Qualità enterprise |
| Annotazione libri/articoli | Xortron | Massima qualità |

## 📊 Stato Sistema

### Verifica server attivi

```bash
# Tutti i server
curl http://127.0.0.1:8081/health  # Qwen 32B
curl http://127.0.0.1:8082/health  # Xortron
curl http://127.0.0.1:8083/health  # Nemotron
```

### Log in tempo reale

```bash
# Qwen 32B
tail -f /tmp/llama-qwen.log

# Xortron
tail -f /tmp/llama-xortron.log

# Nemotron
tail -f /tmp/llama-nemotron.log
```

## 🔧 Troubleshooting

### "Porta già in uso"

```bash
# Trova e ferma il processo sulla porta
sudo lsof -i :8081  # o :8082, :8083
kill -9 <PID>
```

### OOM (Out of Memory)

Se la DGX ha problemi di memoria:
```bash
# Usa solo Qwen 32B (bilanciato)
./warmup_llm.sh  # Seleziona 1
```

### Riavvio completo

```bash
# Ferma tutto
pkill -f llama-server
sleep 2

# Riavvia
./warmup_llm.sh  # Seleziona 4 per tutti e 3
```

## 💡 Suggerimenti

- **Uso quotidiano**: Qwen 32B è il default - ottimo bilanciamento
- **Partite importanti**: Passa a Nemotron 30B per qualità NVIDIA
- **Analisi pubblicazione**: Xortron per la massima qualità
- **Tutti in memoria**: Lo switch tra modelli è istantaneo!

---

**Configurazione attiva**: ~66GB/128GB RAM unificata DGX Spark
