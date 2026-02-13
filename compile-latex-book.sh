#!/bin/bash
# compile-latex-book.sh
# Compila un file LaTeX (.tex) generato da scidCommunity in PDF
# Ottimizzato per libri di scacchi con pacchetto skak

set -e

# Colori
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# Controlla dipendenze
check_deps() {
    log_info "Controllo dipendenze..."
    
    if ! command -v pdflatex &> /dev/null; then
        log_error "pdflatex non trovato!"
        echo "Installa con: sudo apt-get install texlive-latex-base texlive-games"
        exit 1
    fi
    
    # Verifica pacchetto skak
    if ! kpsewhich skak.sty &> /dev/null; then
        log_warn "Pacchetto skak non trovato!"
        echo "Installa con: sudo apt-get install texlive-games"
        read -p "Installare ora? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            sudo apt-get update
            sudo apt-get install -y texlive-games texlive-latex-extra
        else
            exit 1
        fi
    fi
    
    log_success "Dipendenze OK"
}

# Compila LaTeX
compile_latex() {
    local input_file="$1"
    local output_file="${2:-${input_file%.tex}.pdf}"
    
    if [ ! -f "$input_file" ]; then
        log_error "File non trovato: $input_file"
        exit 1
    fi
    
    log_info "Compilazione: $input_file"
    log_info "Output: $output_file"
    
    # Cambia nella directory del file per gestire correttamente i path
    local dir=$(dirname "$input_file")
    local base=$(basename "$input_file")
    cd "$dir"
    
    # Compila (due volte per referenze incrociate)
    log_info "Prima passata..."
    pdflatex -interaction=nonstopmode "$base" 2>&1 | grep -E "^(This is|Output written|!|Error|Warning:|LaTeX Error:)" || true
    
    log_info "Seconda passata..."
    pdflatex -interaction=nonstopmode "$base" 2>&1 | grep -E "^(This is|Output written|!|Error|Warning:|LaTeX Error:)" || true
    
    # Verifica output
    local pdf_file="${base%.tex}.pdf"
    if [ -f "$pdf_file" ]; then
        log_success "PDF creato: $pdf_file"
        local size=$(du -h "$pdf_file" | cut -f1)
        log_info "Dimensione: $size"
        
        # Sposta se output diverso
        if [ "$pdf_file" != "$output_file" ]; then
            mv "$pdf_file" "$output_file"
        fi
    else
        log_error "Compilazione fallita!"
        exit 1
    fi
}

# Menu interattivo
interactive_mode() {
    echo ""
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║   COMPILATORE LATEX → PDF PER LIBRI DI SCACCHI               ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    echo ""
    
    # Trova file .tex recenti
    log_info "Ricerca file LaTeX recenti..."
    local recent_files=$(find . -name "*.tex" -type f -mtime -7 2>/dev/null | head -10)
    
    if [ -z "$recent_files" ]; then
        log_warn "Nessun file .tex trovato"
        read -p "Inserisci il percorso del file .tex: " input_file
    else
        echo ""
        echo "File recenti:"
        local i=1
        echo "$recent_files" | while read file; do
            echo "  $i) $file"
            i=$((i+1))
        done
        echo ""
        read -p "Seleziona numero (o inserisci percorso): " choice
        
        if [[ "$choice" =~ ^[0-9]+$ ]]; then
            input_file=$(echo "$recent_files" | sed -n "${choice}p")
        else
            input_file="$choice"
        fi
    fi
    
    [ -f "$input_file" ] || { log_error "File non trovato"; exit 1; }
    
    default_output="${input_file%.tex}.pdf"
    read -p "Nome PDF [$default_output]: " output_file
    output_file="${output_file:-$default_output}"
    
    compile_latex "$input_file" "$output_file"
}

# Usage
usage() {
    echo "Uso: $0 [file.tex] [output.pdf]"
    echo ""
    echo "Esempi:"
    echo "  $0                    # Modalità interattiva"
    echo "  $0 report.tex         # Compila report.tex in report.pdf"
    echo "  $0 report.tex libro.pdf # Specifica output"
    echo ""
    echo "Requisiti:"
    echo "  - texlive-latex-base"
    echo "  - texlive-games (per pacchetto skak)"
}

# Main
main() {
    check_deps
    
    if [ $# -eq 0 ]; then
        interactive_mode
    elif [ $# -eq 1 ]; then
        compile_latex "$1"
    else
        compile_latex "$1" "$2"
    fi
    
    echo ""
    log_success "Fatto! Il tuo libro PDF è pronto."
}

main "$@"
