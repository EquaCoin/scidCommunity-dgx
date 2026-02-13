#!/bin/bash
# convert-report-to-odt.sh
# Converte il report Markdown di scidCommunity in ODT per LibreOffice/Word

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
    
    if ! command -v pandoc &> /dev/null; then
        log_error "pandoc non trovato!"
        echo "Installa con: sudo apt-get install pandoc"
        exit 1
    fi
    log_success "pandoc trovato"
}

# Converti MD in ODT
convert_to_odt() {
    local input_file="$1"
    local output_file="$2"
    
    log_info "Conversione: $input_file"
    log_info "Output: $output_file"
    
    # Opzioni pandoc per ODT
    # --reference-doc può usare un template personalizzato
    pandoc "$input_file" -o "$output_file" \
        -f markdown \
        -t odt \
        --toc \
        --toc-depth=2 \
        -V fontsize=11pt 2>&1 || {
        log_error "Conversione fallita!"
        exit 1
    }
    
    log_success "ODT creato: $output_file"
    
    if [ -f "$output_file" ]; then
        local size=$(du -h "$output_file" | cut -f1)
        log_info "Dimensione: $size"
    fi
}

# Menu interattivo
interactive_mode() {
    echo ""
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║   CONVERTITORE MARKDOWN → ODT (LibreOffice/Word)             ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    echo ""
    
    log_info "Ricerca file Markdown recenti..."
    local recent_files=$(find . -name "*.md" -type f -mtime -7 2>/dev/null | head -10)
    
    if [ -z "$recent_files" ]; then
        log_warn "Nessun file .md trovato"
        read -p "Inserisci il percorso del file .md: " input_file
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
    
    default_output="${input_file%.md}.odt"
    read -p "Nome ODT [$default_output]: " output_file
    output_file="${output_file:-$default_output}"
    
    convert_to_odt "$input_file" "$output_file"
}

# Usage
usage() {
    echo "Uso: $0 [input.md] [output.odt]"
    echo ""
    echo "Esempi:"
    echo "  $0                    # Modalità interattiva"
    echo "  $0 report.md          # Converte in report.odt"
    echo "  $0 report.md libro.odt # Specifica output"
}

# Main
main() {
    check_deps
    
    if [ $# -eq 0 ]; then
        interactive_mode
    elif [ $# -eq 1 ]; then
        convert_to_odt "$1" "${1%.md}.odt"
    else
        convert_to_odt "$1" "$2"
    fi
    
    echo ""
    log_success "Fatto! Apri il file con LibreOffice Writer o Microsoft Word."
}

main "$@"
