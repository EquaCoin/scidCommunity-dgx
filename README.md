# ScidCommunity DGX Edition ♟️

[![Version](https://img.shields.io/badge/version-5.3.0-blue.svg)](https://github.com/yourusername/scidCommunity-dgx)
[![Platform](https://img.shields.io/badge/platform-NVIDIA%20DGX%20SPARK-green.svg)](https://www.nvidia.com/en-us/deep-learning-ai/solutions/dgx-spark/)
[![Architecture](https://img.shields.io/badge/arch-ARM64%20NEON-orange.svg)]()
[![License](https://img.shields.io/badge/license-GPL--2.0-red.svg)](COPYING)

**SCID Chess Database ottimizzato per NVIDIA DGX SPARK con integrazione AI/LLM**

ScidCommunity DGX è una versione specializzata del popolare database scacchistico SCID, ottimizzata per girare su NVIDIA DGX SPARK (ARM64) con supporto nativo per analisi AI tramite Large Language Models locali.

![Chess AI](https://img.shields.io/badge/AI-Powered-ff6b6b.svg)
![LLM](https://img.shields.io/badge/LLM-Qwen%2032B%20%7C%20Nemotron%2030B%20%7C%20Xortron-4ecdc4.svg)

---

## 🎯 Caratteristiche Principali

### 🤖 Analisi AI Integrata
- **Triple LLM Setup**: Supporto per 3 modelli AI simultanei
  - **Qwen 2.5 32B** (19GB) - Bilanciato qualità/velocità ⭐ Default
  - **Nemotron-3-Nano-30B-A3B** (23GB) - NVIDIA Enterprise MoE
  - **Xortron Q8** (24GB) - Massima qualità
- Analisi posizioni con commenti naturali in italiano
- Integrazione Stockfish SF18 ottimizzato ARM64 NEON
- Analisi fino a 34 ply di profondità

### 📊 Opening Report Potenziato
- Report aperture completo con statistiche aggiornate (fino al 2030)
- Esportazione multi-formato:
  - **LaTeX** (pacchetto skak)
  - **ODT** (LibreOffice)
  - **HTML** (browser)
- Grafici e statistiche dettagliate

### 📚 Generatore Libro Gambetti
- 9 gambetti documentati con varianti principali
- Template LaTeX professionale
- Commenti personalizzabili via JSON
- PDF pronto per la pubblicazione

### ⚡ Ottimizzazioni DGX SPARK
- Compilazione nativa **ARM64 NEON**
- Ottimizzazione per 128GB RAM unificata
- Supporto GPU accelerata per LLM
- Build system automatizzato

---

## 🖥️ Requisiti di Sistema

| Componente | Requisito Minimo | Consigliato |
|------------|------------------|-------------|
| **Sistema** | ARM64 Linux (aarch64) | NVIDIA DGX SPARK |
| **OS** | Ubuntu 22.04+ | Ubuntu 24.04 LTS |
| **RAM** | 32 GB | 128 GB (DGX SPARK) |
| **GPU** | Non richiesta | NVIDIA (per LLM) |
| **Spazio** | 50 GB | 150 GB (con modelli) |

### Dipendenze
```bash
sudo apt-get install -y build-essential cmake tcl-dev tk-dev \
    python3-venv python3-pip texlive-base pandoc
```

---

## 🚀 Installazione Rapida

### 1. Clona il repository
```bash
git clone https://github.com/YOUR_USERNAME/scidCommunity-dgx.git
cd scidCommunity-dgx
```

### 2. Build (prima installazione)
```bash
./dgx-spark-port/build_dgx_spark.sh
```

### 3. Scarica modelli LLM (opzionale, per AI)
I modelli LLM devono essere scaricati separatamente in `~/models/`:

| Modello | Download | Dimensione |
|---------|----------|------------|
| Qwen 32B | [HuggingFace](https://huggingface.co/bartowski/Qwen2.5-32B-Instruct-GGUF) | 19 GB |
| Nemotron 30B | [HuggingFace](https://huggingface.co/lmstudio-community/NVIDIA-Nemotron-3-Nano-30B-A3B-GGUF) | 23 GB |
| Xortron | [HuggingFace](https://huggingface.co/) | 24 GB |

---

## 🎮 Avvio

### Metodo 1: Avvio Rapido (Consigliato)
```bash
./scidCommunity-quick.sh
```
Carica automaticamente Qwen 32B e avvia Scid.

### Metodo 2: Menu Interattivo
```bash
./scidCommunity-launcher.sh
```
Scegli quale modello LLM caricare.

### Metodo 3: Icona Desktop
Doppio click su `ScidCommunity-DGX.desktop` sul Desktop.

> **Nota Ubuntu 24.04**: Se l'icona mostra "untrusted", esegui:
> ```bash
> chmod 700 ~/Desktop && chmod u+x ~/Desktop/*.desktop
> ```

---

## ⚙️ Configurazione

### Path Personalizzati
I file di configurazione usano path assoluti specifici per la DGX. Per adattare a un altro sistema:

1. Modifica `ai_bridge/llm_commentary.py`:
   ```python
   llama_cpp_path = "/tuo/percorso/llama.cpp/build/bin"
   ```

2. Modifica gli script di avvio (`scidCommunity-*.sh`):
   ```bash
   LLAMA_CPP="/tuo/percorso/llama.cpp/build/bin"
   MODELS_DIR="/tuo/percorso/models"
   ```

### Configurazione Tripla LLM
Per usare tutti e 3 i modelli contemporaneamente:
```bash
./scidCommunity-launcher.sh
# Seleziona opzione 4 (Tutti e 3)
```

Porte utilizzate:
- **8081**: Qwen 32B
- **8082**: Xortron
- **8083**: Nemotron 30B

---

## 📖 Uso

### Analisi Partita con AI
1. Apri una partita dal database
2. Vai su **Tools → Opening Report**
3. Seleziona il modello LLM dal menu
4. Clicca **"Genera commento LLM"**

### Switch tra Modelli
Se hai caricato tutti e 3 i modelli, lo switch è **istantaneo**:
- **Qwen 32B**: Veloce, buona qualità (uso generale)
- **Nemotron 30B**: Qualità NVIDIA enterprise
- **Xortron**: Massima qualità, più lento

### Generazione Libro Gambetti
```bash
cd ai_bridge
./create_gambit_book.sh
```
Genera un PDF professionale con i gambetti documentati.

---

## 🏗️ Architettura

```
scidCommunity-dgx/
├── ai_bridge/              # Integrazione AI/LLM
│   ├── llm_commentary.py   # Generatore commenti
│   ├── scid_ai_bridge.py   # Bridge Python-Tcl
│   └── book_output/        # Output libri LaTeX
├── dgx-spark-port/         # Ottimizzazioni DGX
│   └── build_dgx_spark.sh  # Build system
├── tcl/                    # Codice Tcl/Tk
│   ├── tools/optable.tcl   # Opening Report
│   └── lang/               # Traduzioni
├── books/                  # Database aperture
├── docs/                   # Documentazione
└── scripts/                # Script utilità
```

---

## 🤝 Contributi

Questo progetto è basato su:
- **[SCID](https://sourceforge.net/projects/scid/)** - Shane Hudson, Pascal Georges, Fulvio Benini
- **Stockfish** - Motore di analisi scacchistico
- **llama.cpp** - Inference engine per LLM

### Crediti DGX Edition
- Porting ARM64 e ottimizzazioni: Marco Saba
- Integrazione LLM: Comunità Scid

---

## 📄 Licenza

Questo progetto è distribuito sotto licenza **GPL-2.0**, compatibile con il progetto originale SCID.

Vedi file [COPYING](COPYING) per i dettagli.

---

## 🆘 Supporto

- **Issues**: [GitHub Issues](https://github.com/YOUR_USERNAME/scidCommunity-dgx/issues)
- **Documentazione**: Vedi `docs/` e file `.md` nel repository
- **Guide**: `AVVIO_RAPIDO.md`, `TRIPLE_LLM_SETUP.md`, `DESKTOP_ICONS_FIX.md`

---

## ⭐ Star History

Se trovi utile questo progetto, considera di lasciare una star! ⭐

---

**Made with ♟️ and 🤖 for NVIDIA DGX SPARK**
