# Avvio Rapido ScidCommunity DGX

## 🚀 Tre Modalità di Avvio

### ⚡ 1. Avvio Rapido (Consigliato per iniziare)

**Un solo comando** che carica automaticamente Qwen 32B (default) e avvia Scid:

```bash
cd ~/scidCommunity-dgx
./scidCommunity-quick.sh
```

✅ **Vantaggi**: Zero configurazione, pronto in 1-2 minuti  
❌ **Limitazione**: Carica solo Qwen 32B (non tutti e 3)

---

### 🎮 2. Avvio Interattivo (Consigliato per flessibilità)

Scegli quale modello caricare tra le opzioni disponibili:

```bash
cd ~/scidCommunity-dgx
./scidCommunity-launcher.sh
```

**Menu che apparirà:**
```
📋 Modelli disponibili:

   1) Qwen 32B (19GB) ⭐ - Default bilanciato
   2) Xortron (24GB) - Qualità massima
   3) Nemotron 30B (23GB) - NVIDIA Enterprise
   4) Tutti e 3 (66GB) - Switch istantaneo
   5) Solo Scid (senza LLM)
```

✅ **Vantaggi**: Scelta del modello, tutto automatico  
❌ **Richiede**: Un'interazione in più all'avvio

---

### 🔧 3. Controllo Manuale (Per utenti avanzati)

Gestione separata di LLM e Scid:

**Step 1 - Avvia LLM:**
```bash
cd ~/scidCommunity-dgx/ai_bridge
./warmup_llm.sh
```

**Step 2 - Avvia Scid** (in un altro terminale):
```bash
cd ~/scidCommunity-dgx
./scidCommunity
```

✅ **Vantaggi**: Controllo totale, debug facile  
❌ **Richiede**: Due terminali aperti

---

## 🧠 Modelli Disponibili

| Modello | Porta | Dimensione | Velocità | Uso |
|---------|-------|------------|----------|-----|
| **Qwen 32B** ⭐ | 8081 | 19 GB | ~20 sec | **Default** - Bilanciato |
| **Xortron** | 8082 | 24 GB | ~45 sec | Qualità max |
| **Nemotron 30B** | 8083 | 23 GB | ~25 sec | NVIDIA Enterprise |

---

## 🔄 Dopo un Riavvio della DGX

I server LLM si fermano allo spegnimento. Riparti con uno dei comandi sopra.

Per **verificare** se i server sono già attivi:
```bash
curl http://127.0.0.1:8081/health  # Qwen 32B
curl http://127.0.0.1:8082/health  # Xortron
curl http://127.0.0.1:8083/health  # Nemotron
```

---

## 🎮 Uso in Scid

Una volta avviato ScidCommunity:

1. **Apri una partita** dal database
2. **Vai a**: Tools → Opening Report
3. **Seleziona modello**: Dal menu a discesa
   - `qwen32b` - **Default** - Bilanciato ⭐
   - `xortron` - Qualità massima
   - `nemotron30b` - NVIDIA Enterprise
4. **Clicca**: "Genera commento LLM"

**Lo switch tra modelli è istantaneo** se hai caricato tutti e 3 con l'opzione 4!

---

## 📊 Consumo Risorse

| Configurazione | RAM Usata | Comando |
|----------------|-----------|---------|
| Solo Qwen 32B | ~20 GB | `./scidCommunity-quick.sh` |
| Solo Xortron | ~26 GB | `./scidCommunity-launcher.sh` → 2 |
| Solo Nemotron | ~25 GB | `./scidCommunity-launcher.sh` → 3 |
| Tutti e 3 | ~71 GB | `./scidCommunity-launcher.sh` → 4 |

**DGX Spark disponibile**: 128 GB totali

---

## 🔧 Troubleshooting

### "Porta già in uso"
```bash
# Ferma tutti i server
pkill -f llama-server
# Poi riprova l'avvio
```

### Memoria insufficiente
```bash
# Usa solo Qwen 32B (il più leggero)
./scidCommunity-quick.sh
```

### Verifica log errori
```bash
# Log Qwen 32B
tail -f /tmp/llama-qwen.log

# Log Xortron
tail -f /tmp/llama-xortron.log

# Log Nemotron
tail -f /tmp/llama-nemotron.log
```

---

## 💡 Consigli

| Scenario | Comando Consigliato |
|----------|---------------------|
| **Uso quotidiano** | `./scidCommunity-quick.sh` |
| **Studio approfondito** | `./scidCommunity-launcher.sh` → 4 (tutti e 3) |
| **Analisi torneo** | `./scidCommunity-launcher.sh` → 3 (Nemotron) |
| **Annotazione libri** | `./scidCommunity-launcher.sh` → 2 (Xortron) |

---

## 🔧 Problema icone desktop su Ubuntu 24.04

Se le icone sul Desktop mostrano "untrusted" e non hanno l'opzione "Allow Launching":

```bash
chmod 700 ~/Desktop
chmod u+x ~/Desktop/*.desktop
```

Vedi: `DESKTOP_ICONS_FIX.md` per i dettagli.

---

**Documentazione completa**: vedi `TRIPLE_LLM_SETUP.md`
