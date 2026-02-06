# 🧠 Download Modelli LLM per Scid

Questo documento spiega come scaricare e configurare i modelli LLM per i commenti scacchistici.

## ⚠️ Requisito Importante

Il file `ggml-vocab-qwen2.gguf` che hai già è **solo il vocabolario**, non il modello completo.

Serve un **modello Qwen GGUF completo** (~4-8GB).

---

## 🚀 Download Rapido

### Opzione 1: Qwen 2.5 Instruct (Consigliato)

Modello bilanciato tra qualità e velocità:

```bash
# Crea directory modelli
mkdir -p ~/llama.cpp/models

# Download Qwen 2.5 7B Instruct (Q4_K_M = bilanciato)
cd ~/llama.cpp/models
wget https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF/resolve/main/qwen2.5-7b-instruct-q4_k_m.gguf

# Oppure usa curl
curl -L -o qwen2.5-7b-instruct-q4_k_m.gguf \
  https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF/resolve/main/qwen2.5-7b-instruct-q4_k_m.gguf
```

**Specifiche:**
- Dimensione: ~4.5GB
- Qualità: Buona
- Velocità: Media
- RAM richiesta: ~6GB

### Opzione 2: Qwen 2.5 3B (Più Veloce)

Per sistemi con meno RAM:

```bash
cd ~/llama.cpp/models
wget https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/resolve/main/qwen2.5-3b-instruct-q4_k_m.gguf
```

**Specifiche:**
- Dimensione: ~2GB
- Qualità: Discreta
- Velocità: Veloce
- RAM richiesta: ~3GB

### Opzione 3: Qwen 2.5 14B (Migliore Qualità)

Per DGX SPARK con 128GB RAM:

```bash
cd ~/llama.cpp/models
wget https://huggingface.co/Qwen/Qwen2.5-14B-Instruct-GGUF/resolve/main/qwen2.5-14b-instruct-q4_k_m.gguf
```

**Specifiche:**
- Dimensione: ~9GB
- Qualità: Eccellente
- Velocità: Più lenta
- RAM richiesta: ~12GB

---

## 🔧 Configurazione

### 1. Verifica Download

```bash
ls -lh ~/llama.cpp/models/*.gguf
```

Dovresti vedere:
```
qwen2.5-7b-instruct-q4_k_m.gguf  4.5G
```

### 2. Test Modello

```bash
cd ~/llama.cpp
./build/bin/llama-cli \
  -m models/qwen2.5-7b-instruct-q4_k_m.gguf \
  -p "Sei un maestro di scacchi. Commenta: 1.e4 e5 2.Nf3" \
  -n 100
```

### 3. Integrazione Automatica

Il codice Python cerca automaticamente i modelli in:
1. `~/llama.cpp/models/*.gguf`
2. `~/models/*.gguf`
3. `~/.local/share/models/*.gguf`

---

## 📊 Confronto Modelli

| Modello | Dimensione | Qualità | Velocità* | RAM |
|---------|-----------|---------|-----------|-----|
| Qwen 2.5 3B | 2GB | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 3GB |
| Qwen 2.5 7B | 4.5GB | ⭐⭐⭐⭐ | ⭐⭐⭐ | 6GB |
| Qwen 2.5 14B | 9GB | ⭐⭐⭐⭐⭐ | ⭐⭐ | 12GB |

*Su DGX SPARK ARM64

---

## 🎯 Risoluzione Problemi

### "Modello non trovato"
```bash
# Verifica path
ls ~/llama.cpp/models/

# Se vuoto, scarica come indicato sopra
```

### "CUDA out of memory"
```bash
# Usa modello più piccolo (3B invece di 7B)
# Oppure usa CPU:
./llama-cli -ngl 0 ...  # -ngl 0 = no GPU layers
```

### "Download interrotto"
```bash
# Riprendi download con wget -c
wget -c https://huggingface.co/.../modello.gguf
```

---

## 🌍 Alternative a Qwen

Se Qwen non funziona, puoi usare:

### Llama 3.1 (Meta)
```bash
wget https://huggingface.co/meta-llama/Meta-Llama-3.1-8B-Instruct-GGUF/resolve/main/llama-3.1-8b-instruct-q4_k_m.gguf
```

### Mistral 7B
```bash
wget https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF/resolve/main/mistral-7b-instruct-v0.2.Q4_K_M.gguf
```

### Phi-3 (Microsoft, molto veloce)
```bash
wget https://huggingface.co/microsoft/Phi-3-mini-4k-instruct-gguf/resolve/main/Phi-3-mini-4k-instruct-q4.gguf
```

---

## ✅ Verifica Installazione

Test completo:

```bash
cd ~/scidCommunity-dgx/ai_bridge
source ~/scid-ai-env/bin/activate
python3 scid_ai_bridge.py commentary "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1"
```

Dovresti vedere:
```
💬 COMMENTO DEL MAESTRO (Generato da Qwen):
  Il Bianco ha giocato 1.e4, occupando il centro e aprendo...
```

---

**Nota:** Il primo avvio può richiedere tempo per caricare il modello in memoria.
