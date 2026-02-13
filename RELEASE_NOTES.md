# Release Notes v5.2.3

## 🎉 ScidCommunity DGX - AI Powered Chess Database

Data: Febbraio 2025

---

## ✨ Nuove Funzionalità

### 🤖 Integrazione AI Completa
- **Commento LLM in tempo reale** con modelli locali
- Supporto **Qwen 2.5 7B** (veloce, 4.4GB)
- Supporto **Xortron Q8** (qualità massima, 24GB)
- **Analisi Stockfish SF18** integrata (ARM64 NEON ottimizzato)

### 🎨 Interfaccia Ottimizzata
- **Toolbar ridimensionata** per schermi 4K
- **Bottone "IA"** verde con testo (primo a sinistra)
- **Finestra commento** con FEN visibile per debug
- **Scorciatoia** Ctrl+Shift+L per accesso rapido

### 📝 Prompt Engineering
- **Prompt dinamico**: 2-5 frasi adattate alla complessità
- Analisi Stockfish inclusa nel contesto LLM
- Riconoscimento fase di gioco (apertura/medio/finale)
- Avvisi matto evidenziati

---

## 🔧 Miglioramenti Tecnici

| Componente | Modifica |
|------------|----------|
| `llm_commentary.py` | Prompt flessibile, deduplica frasi |
| `scid_ai_bridge.py` | Integrazione analisi Stockfish |
| `optable.tcl` | Finestra commento con dimensioni dinamiche |
| `main.tcl` | Toolbar ingrandita 3x, bottone IA |
| `menus.tcl` | Menu Tools → Commento AI |
| `warmup_llm.sh` | Script precaricamento modello |

---

## 📊 Performance

- **Primo avvio**: 2-3 minuti (caricamento modello)
- **Successivi**: ~10 secondi (con precaricamento)
- **Memoria GPU**: ~6GB per Qwen 7B, ~26GB per Xortron

---

## 🐛 Bug Risolti

- Output duplicati dal LLM (filtro deduplica)
- FEN non corrispondente (aggiunta visualizzazione)
- Bottoni troppo piccoli in 4K (padding aumentato)
- Timeout per modelli grandi (esteso a 20min)

---

## 🚀 Prossima Release (v5.3)

Feature pianificate:
- **Multi-PV**: Varianti alternative analizzate
- **Analisi rischi**: "Cosa succede se ignori la mossa?"
- **Livelli personalizzati**: Beginner/Intermediate/Advanced
- **Spiegazioni contestuali**: Tattiche vs Strategia

---

## 📦 Installazione

Vedi README.md per istruzioni complete.

## 🙏 Ringraziamenti

Grazie alla community open source per:
- llama.cpp
- Stockfish
- python-chess
- Qwen (Alibaba Cloud)

---

**ScidCommunity DGX v5.2.3** 
*Chess analysis powered by AI*
