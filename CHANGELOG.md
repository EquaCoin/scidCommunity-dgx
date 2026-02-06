# Changelog - Scid Community DGX SPARK Edition

Tutte le modifiche significative a questo progetto saranno documentate in questo file.

Il formato è basato su [Keep a Changelog](https://keepachangelog.com/it/IT/1.0.0/),
e questo progetto aderisce a [Semantic Versioning](https://semver.org/lang/it/).

## [5.1.2-DGX] - 2026-02-06

### Aggiunto

#### 🤖 Analisi AI Integrata
- **AI Bridge System** completo con Python
- Integrazione **Stockfish SF18** compilato ARM64 NEON
- Analisi posizioni a **34 plies** di profondità
- Pulsante "Analizza con AI" in Opening Report
- Analisi automatica caratteristiche posizione:
  - Fase del gioco (apertura/medio/finale)
  - Struttura pedonale (isolati, doppiati, catene)
  - Controllo del centro
  - Colonne aperte e semiaperte
  - Sicurezza del Re
  - Vantaggio di spazio
- **Strategie specifiche** generate automaticamente

#### 📊 Opening Report Potenziato
- Fix inizializzazione variabili (`MaxGames`, `ExtraMoves`)
- Fix menu indices per LaTeX e ODT
- Fix calcolo popolarità (da `tree` a `dbfilter`)
- Intervalli anni aggiornati: 1800-1899, 1900-1949, 1950-1999, 2000-2009, 2010-2019, 2020-2024, 2025-2030
- **Esportazione LaTeX** con pacchetto `skak`
- **Esportazione ODT** via pandoc
- **Esportazione HTML** con fix browser (temp in /tmp/)
- Fix encoding UTF-8 per caratteri speciali

#### 📚 Generatore Libro Gambetti
- Sistema completo generazione libri LaTeX
- **9 gambetti documentati**:
  - Gambetto di Re (C30-C39)
  - Gambetto Evans (C51-C52)
  - Gambetto di Donna (D06-D69)
  - Controgambetto Albin (D08-D09)
  - Gambetto Lettone (C40)
  - Gambetto Budapest (A51-A52)
  - Gambetto Benko (A57-A59)
  - Gambetto Englund (A40)
  - Gambetto Wilkes-Barre (C57)
- Template commenti personalizzabili (JSON)
- Script generazione automatica PDF

#### ⚡ Ottimizzazioni DGX SPARK
- Compilazione **ARM64 NEON** ottimizzata
- Build system configurato (`build_dgx_spark.sh`)
- Supporto 128GB RAM unificata
- Python environment isolato (`scid-ai-env`)

#### 🌍 Internazionalizzazione
- Aggiornamento 22 file lingua per nuove voci menu
- Aggiunte traduzioni LaTeX e ODT (inglese, italiano, altre)

### Modificato

- `tcl/tools/optable.tcl`: Opening Report completo
- `tcl/lang/*.tcl`: Menu e traduzioni aggiornate
- Sistema build per DGX SPARK ARM64

### Rimosso

- N/A (progetto aggiuntivo)

### Fixed

- Crash Opening Report per variabili non inizializzate
- Errore sintassi Tcl (parentesi graffe)
- Menu indices errati per LaTeX/ODT
- Calcolo popolarità con filtro sbagliato
- Path temporanei HTML non accessibili ai browser
- Encoding UTF-8 in esportazioni

### Sicurezza

- Path assoluti configurabili (non hardcoded credenziali)
- Ambiente Python isolato
- File temporanei in /tmp con cleanup

---

## [5.1.2] - 2023-XX-XX (Originale)

Vedi repository originale Scid Community per changelog versioni precedenti.

---

## Roadmap

### [5.1.3-DGX] - Pianificato
- [ ] Integrazione LLM per commenti naturali
- [ ] Analisi multi-variante
- [ ] Database neurale aperture
- [ ] Esportazione EPUB

### [5.2.0-DGX] - Futuro
- [ ] Interfaccia web per AI analysis
- [ ] Training modelli personalizzati
- [ ] Cloud sync partite

---

**Note di rilascio:**
- Versione DGX SPARK ottimizzata per hardware ARM64
- Richiede sistema operativo Ubuntu 22.04+ ARM64
- Performance dipendenti da hardware specifico
