
---

## 🧠 Modelli LLM Supportati

Il sistema supporta **tre modelli LLM** per commenti scacchistici:

### 1. Qwen 2.5 7B (Default - Consigliato)
- **Dimensione:** 4.4 GB
- **Velocità:** Veloce (~30s primo avvio)
- **Qualità:** Buona
- **Uso:** Analisi quotidiana

### 2. Xortron Q8 (Qualità Superiore)
- **Dimensione:** 24 GB  
- **Velocità:** Lento (~2-3min primo avvio)
- **Qualità:** Eccellente
- **Uso:** Analisi approfondite

### 3. Qwen 2.5 3B (Leggero)
- **Dimensione:** 2 GB
- **Velocità:** Molto veloce
- **Qualità:** Discreta
- **Uso:** Sistemi con RAM limitata

### Selezione Modello in Scid

Quando clicchi **"🧠 Commento LLM"** in Opening Report:
1. Scegli **Qwen 7B** per analisi veloce
2. Scegli **Xortron** per qualità massima

### Download Modelli

I modelli devono essere scaricati manualmente:

```bash
# Qwen 7B (consigliato)
cd ~/llama.cpp/models
wget https://huggingface.co/bartowski/Qwen2.5-7B-Instruct-GGUF/resolve/main/Qwen2.5-7B-Instruct-Q4_K_M.gguf

# Xortron (opzionale, qualità superiore)
# Copia da ~/Downloads/Xortron_GGUF_Q8.gguf se disponibile
```

### Verifica Installazione

```bash
cd ~/scidCommunity-dgx/ai_bridge
python3 scid_ai_bridge.py models
```

