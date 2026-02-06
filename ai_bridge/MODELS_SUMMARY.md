# 📦 Modelli LLM Configurati

## ✅ Stato Modelli

| Modello | Dimensione | Stato | Uso |
|---------|-----------|-------|-----|
| **Qwen 2.5 7B** | 4.4 GB | ✅ Pronto | Default - Veloce |
| **Qwen 2.5 3B** | 0.3 GB | ⏳ Download | Fallback - Molto veloce |
| **Xortron Q8** | 23.3 GB | ✅ Pronto | Qualità max - Lento |

## 🎯 Utilizzo

### Da Scid:
1. Apri **Opening Report**
2. Clicca **"🧠 Commento LLM"**
3. Scegli:
   - **Qwen 7B** - Analisi veloce (consigliato)
   - **Xortron** - Qualità superiore (più lento)

### Da Linea di Comando:
```bash
# Lista modelli
python3 scid_ai_bridge.py models

# Analisi con Qwen (default)
python3 scid_ai_bridge.py commentary "rnbq..." 20

# Analisi con Xortron
python3 scid_ai_bridge.py commentary "rnbq..." 20 xortron
```

## 📊 Confronto

| Caratteristica | Qwen 7B | Xortron Q8 |
|----------------|---------|------------|
| Dimensione | 4.4 GB | 24 GB |
| RAM richiesta | ~6 GB | ~28 GB |
| Velocità | ⭐⭐⭐⭐ | ⭐⭐ |
| Qualità | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Primo avvio | ~30s | ~2-3min |

## 💡 Raccomandazioni

### Per uso quotidiano:
→ **Qwen 7B** - Bilanciato velocità/qualità

### Per analisi approfondite:
→ **Xortron** - Qualità eccellente (richiede pazienza)

### Per sistema con poca RAM:
→ **Qwen 3B** - Leggero e veloce (quando download completo)

## ⚠️ Note

- **Primo avvio**: Ogni modello impiega tempo per caricarsi in RAM
- **Xortron 24GB**: Richiede ~30GB RAM libera (DGX ne ha 128GB ✅)
- **Fallback**: Se LLM non disponibile, usa analisi Stockfish pura

## 📁 Percorsi

```
~/llama.cpp/models/
├── Qwen2.5-7B-Instruct-Q4_K_M.gguf  (4.4 GB)
├── Qwen2.5-3B-Instruct-Q4_K_M.gguf  (2 GB - in download)
└── Xortron_GGUF_Q8.gguf              (24 GB)
```

---

**Sistema pronto per l'uso!** 🚀🧠
