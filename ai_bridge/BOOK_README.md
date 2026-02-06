# 📚 Il Grande Libro dei Gambetti - Sistema Completo

Sistema automatizzato per generare libri professionali sui gambetti scacchistici usando Scid + AI.

## 🎯 Caratteristiche

- **9 Gambetti principali** con analisi complete
- **Template LaTeX professionale** pronto per la pubblicazione
- **Commenti personalizzati** per ogni variante
- **Box colorati** per idee chiave, trappole e warning
- **Integrazione Scid** per statistiche reali dal database
- **25+ pagine** di contenuto scacchistico

## 📖 I Gambetti Inclusi

1. **Gambetto di Re** (C30-C39) - Il più romantico
2. **Gambetto Evans** (C51-C52) - Arma formidabile
3. **Gambetto di Donna** (D06-D69) - Il più solido
4. **Controgambetto Albin** (D08-D09) - Trappole mortali
5. **Gambetto Lettone** (C40) - Aggressivo ma rischioso
6. **Gambetto Budapest** (A51-A52) - Sorpresa letale
7. **Gambetto Benko** (A57-A59) - Moderno e solido
8. **Gambetto Englund** (A40) - Dubbio ma trappoloso
9. **Gambetto Wilkes-Barre** (C57) - Arma nucleare!

## 🚀 Uso Rapido

### Genera il libro base:
```bash
cd /home/aintel/scidCommunity-dgx/ai_bridge
./create_gambit_book.sh mio_libro
```

### Oppure passo-passo:
```bash
# 1. Genera LaTeX
source /home/aintel/scid-ai-env/bin/activate
python3 generate_gambit_book.py --output libro.tex

# 2. Compila PDF
cd book_output
pdflatex libro.tex
pdflatex libro.tex  # Seconda passata per indice
```

## 📊 Personalizzazione

### Aggiungere statistiche da Scid:

1. **Apri Scid** e carica il tuo database
2. **Per ogni gambetto**:
   - Imposta la posizione iniziale (es: 1.e4 e5 2.f4 per King's Gambit)
   - Vai su **Strumenti → Opening Report**
   - Annota le statistiche dalla sezione "Popularity by Year"
3. **Modifica** il file `.tex` generato
4. **Aggiorna le tabelle** nelle sezioni "Analisi dal database"
5. **Ricompila** con `pdflatex`

### Aggiungere commenti personali:

Modifica il file `comment_template.json`:
```json
{
  "comment_templates": {
    "kings_gambit": {
      "intro": "Il TUO commento qui...",
      "accepted": {
        "comment": "Le TUE idee qui..."
      }
    }
  }
}
```

## 📁 Struttura File

```
ai_bridge/
├── gambit_book_generator.py      # Generatore base
├── generate_gambit_book.py        # Script principale
├── comment_template.json          # Commenti personalizzabili
├── create_gambit_book.sh          # Script automatizzato
├── scid_ai_bridge.py             # Bridge AI (Stockfish)
├── book_output/                   # Output generato
│   ├── libro_gambetti.tex        # File LaTeX
│   └── libro_gambetti.pdf        # PDF finale
└── BOOK_README.md                # Questo file
```

## 🎨 Layout del Libro

Ogni capitolo include:
- **Presentazione** - Descrizione del gambetto
- **Varianti principali** - Con mosse e commenti
- **Idee chiave** - Box blu con strategie
- **Trappole** - Box rosso con insidie
- **Warning** - Box arancione con avvertenze
- **Analisi database** - Tabelle statistiche (placeholder)
- **Note storiche** - Curiosità e partite famose

## 🔧 Requisiti

- Python 3.10+
- TeX Live (base)
- PyTorch (per analisi AI opzionale)
- Stockfish (per analisi motori)

## 📚 Versione con Diagrammi

Se installi `texlive-games`:
```bash
sudo apt-get install texlive-games
```

Puoi usare la versione completa con diagrammi scacchistici (`libro_gambetti.tex`).

Altrimenti, usa la versione semplificata (`libro_gambetti_simple.tex`) che funziona con qualsiasi installazione TeX.

## 🎓 Suggerimenti di Studio

1. **Leggi un capitolo** per volta
2. **Gioca le linee** su una scacchiera reale
3. **Usa Scid** per vedere partite reali dal database
4. **Analizza con Stockfish** le posizioni critiche
5. **Prova nelle partite blitz** prima di usarli in torneo

## 📝 Licenza

Generato con Scid Community + AI
Analisi eseguita su NVIDIA DGX SPARK

---

**Buon divertimento con i gambetti!** 🎉♟️
