# Setup Dual LLM - Qwen 7B + Xortron

Questo setup permette di usare **entrambi i modelli** simultaneamente su porte diverse.

## 🎯 Configurazione

| Modello | Porta | Dimensione | Uso |
|---------|-------|------------|-----|
| Qwen 7B | 8081 | 4.4 GB | Veloce, analisi rapide |
| Xortron | 8082 | 24 GB | Qualità massima, analisi profonde |

## 🚀 Avvio

### Opzione 1 - Entrambi i modelli

```bash
cd ~/scidCommunity-dgx/ai_bridge
./warmup_llm.sh
# Seleziona 3) Entrambi
```

Attendi 5-10 minuti per il caricamento completo.

### Opzione 2 - Manuale

```bash
# Terminale 1 - Qwen
cd ~/llama.cpp/build/bin
./llama-server -m ~/models/Qwen2.5-7B-Instruct-Q4_K_M.gguf \
    --port 8081 --threads 8 -ngl 9999 --chat-template chatml &

# Terminale 2 - Xortron  
./llama-server -m ~/models/Xortron_GGUF_Q8.gguf \
    --port 8082 --threads 8 -ngl 9999 --chat-template llama3 &
```

## 🎮 Uso in Scid

Il sistema **sceglie automaticamente** la porta in base al modello:

- Se selezioni **Qwen** → usa porta 8081
- Se selezioni **Xortron** → usa porta 8082

### Switch rapido modello

In Scid, quando richiedi il commento LLM, apparirà la finestra di selezione:
- **Qwen 7B**: Rapido (~10 sec)
- **Xortron**: Qualità superiore (~30 sec, ma più dettagliato)

## 📊 Memoria utilizzata

Con entrambi i modelli caricati:
- **RAM/VRAM totale**: ~30-32 GB
- **DGX Spark disponibile**: 128 GB
- **Margine**: ✅ Ottimo

## 🔧 Troubleshooting

### "Porta già in uso"
```bash
# Trova e ferma il processo sulla porta
sudo lsof -i :8081  # o :8082
kill -9 <PID>
```

### Verifica stato server
```bash
# Qwen
curl http://127.0.0.1:8081/health

# Xortron  
curl http://127.0.0.1:8082/health
```

### Log errori
```bash
# Qwen
tail -f /tmp/llama-qwen.log

# Xortron
tail -f /tmp/llama-xortron.log
```

## 💡 Suggerimenti

- Usa **Qwen** per analisi veloci durante lo studio
- Usa **Xortron** per posizioni critiche che richiedono analisi profonda
- Entrambi rimangono in memoria, lo switch è istantaneo!
