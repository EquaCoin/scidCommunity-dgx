#!/bin/bash
### create_gambit_book.sh
### Script completo per generare il libro dei gambetti
### 
### Uso:
###   ./create_gambit_book.sh [output_name]
###

set -e

# Configurazione
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT_DIR="${SCRIPT_DIR}/book_output"
BOOK_NAME="${1:-libro_gambetti}"

echo "=========================================="
echo "Generatore Libro dei Gambetti - Scid AI"
echo "=========================================="
echo ""

# 1. Genera LaTeX
echo "1. Generazione file LaTeX..."
source /home/aintel/scid-ai-env/bin/activate
python3 "${SCRIPT_DIR}/generate_gambit_book.py" --output "${BOOK_NAME}.tex"

# 2. Compila PDF (prima passata)
echo ""
echo "2. Compilazione PDF (passata 1/2)..."
cd "${OUTPUT_DIR}"
pdflatex -interaction=nonstopmode "${BOOK_NAME}.tex" > /dev/null 2>&1 || true

# 3. Compila PDF (seconda passata per indice)
echo "3. Compilazione PDF (passata 2/2)..."
pdflatex -interaction=nonstopmode "${BOOK_NAME}.tex" > /dev/null 2>&1

echo ""
echo "=========================================="
echo "✓ Libro generato con successo!"
echo "=========================================="
echo ""
echo "File: ${OUTPUT_DIR}/${BOOK_NAME}.pdf"
echo ""

# Info sul PDF
if command -v pdfinfo &> /dev/null; then
    pdfinfo "${BOOK_NAME}.pdf" | grep -E "Pages:|File size:"
fi

echo ""
echo "Prossimi passi:"
echo "1. Apri il PDF: xdg-open ${OUTPUT_DIR}/${BOOK_NAME}.pdf"
echo "2. (Opzionale) Aggiungi le statistiche reali da Scid:"
echo "   - Genera Opening Report per ogni gambetto"
echo "   - Aggiorna le tabelle nel file .tex"
echo "   - Ricompila con: pdflatex ${BOOK_NAME}.tex"
echo ""
