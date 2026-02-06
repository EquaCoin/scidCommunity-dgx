# Scid Community - DGX SPARK Edition 🚀♟️

![Version](https://img.shields.io/badge/version-5.1.2--DGX-blue)
![Platform](https://img.shields.io/badge/platform-ARM64-green)
![Python](https://img.shields.io/badge/python-3.12+-yellow)

Una versione ottimizzata di **Scid Community** per **NVIDIA DGX SPARK** (ARM64) con analisi AI integrata, esportazione professionale e generazione automatica di libri sugli scacchi.

![DGX SPARK](https://img.shields.io/badge/DGX-SPARK-76B900?style=for-the-badge&logo=nvidia)

---

## ✨ Caratteristiche Principali

### 🤖 Analisi AI Integrata
- **Stockfish SF18** compilato nativamente per ARM64 con ottimizzazioni NEON
- Analisi posizionale a **34 plies** di profondità
- **Caratteristiche dettagliate**:
  - Fase del gioco (apertura/medio/finale)
  - Struttura pedonale (isolati, doppiati, catene)
  - Controllo del centro
  - Colonne aperte e semiaperte
  - Sicurezza del Re
  - Vantaggio di spazio
- **Strategie specifiche** generate automaticamente per la posizione
- Integrazione diretta in Scid con pulsante "Analizza con AI"

### 📊 Opening Report Potenziato
- Fix calcolo popolarità con intervalli anni **2020-2030**
- Esportazione **LaTeX** (pacchetto `skak` per diagrammi professionali)
- Esportazione **ODT** per LibreOffice/Word
- Esportazione **HTML** con anteprima browser
- Menu multilingua aggiornato (22 lingue)

### 📚 Generatore Libro Gambetti
- **9 gambetti** documentati (King's, Evans, Queen's, Albin, Latvian, Budapest, Benko, Englund, Wilkes-Barre)
- Template LaTeX professionale pronto per pubblicazione
- Commenti personalizzabili via JSON
- Statistiche integrabili da database Scid

### ⚡ Ottimizzazioni DGX SPARK
- Compilazione **ARM64 NEON** ottimizzata
- Sfruttamento **128GB RAM unificata**
- Python AI environment isolato
- Performance motore scacchistico aumentata

---

## 📋 Requisiti

### Hardware
- **NVIDIA DGX SPARK** (consigliato) o sistema ARM64 equivalente
- **RAM**: Minimo 8GB, consigliato 32GB+, ottimale 128GB
- **Spazio**: ~5GB per installazione completa

### Software
- **OS**: Ubuntu 22.04 LTS ARM64 (o superiore)
- **Tcl/Tk**: 8.6+
- **Python**: 3.10+
- **LaTeX**: texlive-base (per esportazione)
- **Pandoc**: (per esportazione ODT)

---

## 🚀 Installazione Rapida

### 1. Prerequisiti
```bash
sudo apt-get update
sudo apt-get install -y build-essential cmake tcl-dev tk-dev \
    python3-venv python3-pip texlive-base pandoc git
```

### 2. Clone e Build
```bash
git clone https://github.com/tuo-username/scidCommunity-dgx.git
cd scidCommunity-dgx
./dgx-spark-port/build_dgx_spark.sh
```

### 3. Setup AI Environment
```bash
python3 -m venv ~/scid-ai-env
source ~/scid-ai-env/bin/activate
pip install torch chess pandas
```

### 4. Test
```bash
./scidCommunity
```

---

## 🎮 Utilizzo

### Analisi AI
1. Apri Scid e carica una partita
2. Vai a **Strumenti → Opening Report**
3. Clicca **"Analizza con AI"**
4. Visualizza valutazione, linea principale e strategie specifiche

### Esportazione Report
1. Genera Opening Report
2. Menu **File** → Esporta:
   - **LaTeX**: Per libri professionali
   - **ODT**: Per editing LibreOffice
   - **HTML**: Per web/browser

### Generatore Libro Gambetti
```bash
cd ai_bridge
./create_gambit_book.sh mio_libro
cd book_output
# Visualizza: mio_libro.pdf
```

---

## 📁 Struttura Progetto

```
scidCommunity-dgx/
├── ai_bridge/              # Sistema AI completo
│   ├── scid_ai_bridge.py   # Core analisi Stockfish
│   ├── generate_gambit_book.py
│   ├── comment_template.json
│   ├── book_output/        # PDF libri generati
│   └── ...
├── dgx-spark-port/         # Script build DGX
│   └── build_dgx_spark.sh
├── tcl/tools/              # Modifiche Scid
│   └── optable.tcl         # Opening Report potenziato
├── tcl/lang/               # Traduzioni aggiornate
└── README.md
```

---

## 🔧 Troubleshooting

### "Ambiente Python non trovato"
```bash
python3 -m venv ~/scid-ai-env
source ~/scid-ai-env/bin/activate
pip install torch chess pandas
```

### "Stockfish non trovato"
```bash
cd ~/Stockfish-sf_18
make -j4
```

### Errori compilazione
```bash
# Verifica dipendenze
sudo apt-get install -y tcl-dev tk-dev
# Ricompila
make clean
./dgx-spark-port/build_dgx_spark.sh
```

---

## 📚 Documentazione

- [AI Integration Guide](ai_bridge/AI_INTEGRATION_README.md)
- [Gambit Book Generator](ai_bridge/BOOK_README.md)
- [Changelog](CHANGELOG.md)

---

## 🤝 Contributi

Contributi benvenuti! 

1. Fork del repository
2. Crea branch feature (`git checkout -b feature/nuova-feature`)
3. Commit modifiche (`git commit -am 'Aggiunta nuova feature'`)
4. Push branch (`git push origin feature/nuova-feature`)
5. Apri Pull Request

---

## 📜 Licenza

Questo progetto è un fork di Scid Community. 

- Codice originale Scid: GPL v2
- Modifiche DGX SPARK: GPL v2

Vedi file LICENSE per dettagli.

---

## 🙏 Crediti

- **Scid Community** - Il fantastico database scacchistico originale
- **Stockfish** - Il motore scacchistico open source #1
- **NVIDIA DGX SPARK** - Hardware che rende possibile l'AI locale
- **Python Chess** - Libreria per parsing scacchistico

---

## 📞 Supporto

- Issues: [GitHub Issues](https://github.com/tuo-username/scidCommunity-dgx/issues)
- Discussions: [GitHub Discussions](https://github.com/tuo-username/scidCommunity-dgx/discussions)
- Email: tuo.email@example.com

---

**Fatto con ❤️ per la comunità scacchistica su DGX SPARK** 🚀♟️
