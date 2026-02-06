#!/bin/bash
#
# Script di installazione automatica Scid Community DGX SPARK Edition
# 
# Uso: ./install.sh [opzioni]
#   --with-ai       Installa anche l'ambiente AI (richiede ~2GB)
#   --with-books    Genera i libri dei gambetti
#   --help          Mostra aiuto
#

set -e

# Colori
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configurazione
INSTALL_DIR="${HOME}/scidCommunity-dgx"
PYTHON_ENV="${HOME}/scid-ai-env"
WITH_AI=false
WITH_BOOKS=false

# Parse argomenti
while [[ $# -gt 0 ]]; do
    case $1 in
        --with-ai)
            WITH_AI=true
            shift
            ;;
        --with-books)
            WITH_BOOKS=true
            shift
            ;;
        --help)
            echo "Uso: ./install.sh [opzioni]"
            echo ""
            echo "Opzioni:"
            echo "  --with-ai       Installa anche l'ambiente AI (~2GB spazio)"
            echo "  --with-books    Genera i libri dei gambetti (richiede LaTeX)"
            echo "  --help          Mostra questo aiuto"
            echo ""
            echo "Esempi:"
            echo "  ./install.sh                    # Installazione base"
            echo "  ./install.sh --with-ai          # Con supporto AI"
            echo "  ./install.sh --with-ai --with-books  # Completa"
            exit 0
            ;;
        *)
            echo "Opzione sconosciuta: $1"
            echo "Usa --help per vedere le opzioni disponibili"
            exit 1
            ;;
    esac
done

# Banner
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║   Scid Community DGX SPARK Edition - Installer           ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Verifica sistema
echo -e "${BLUE}🔍 Verifica sistema...${NC}"

if [[ "$(uname -m)" != "aarch64" ]]; then
    echo -e "${YELLOW}⚠️  Attenzione: Questo pacchetto è ottimizzato per ARM64 (aarch64)${NC}"
    echo "Il tuo sistema è: $(uname -m)"
    read -p "Continuare comunque? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Verifica dipendenze
echo -e "${BLUE}📦 Verifica dipendenze...${NC}"

MISSING_DEPS=""

check_cmd() {
    if ! command -v $1 &> /dev/null; then
        MISSING_DEPS="$MISSING_DEPS $2"
        return 1
    fi
    return 0
}

check_cmd g++ "build-essential"
check_cmd make "make"
check_cmd cmake "cmake"
check_cmd tclsh "tcl-dev"
check_cmd python3 "python3"

if [ -n "$MISSING_DEPS" ]; then
    echo -e "${RED}❌ Dipendenze mancanti:$MISSING_DEPS${NC}"
    echo ""
    echo "Installale con:"
    echo "  sudo apt-get update"
    echo "  sudo apt-get install -y build-essential cmake tcl-dev tk-dev python3-venv"
    echo ""
    exit 1
fi

echo -e "${GREEN}✅ Tutte le dipendenze sono presenti${NC}"

# Crea directory installazione
echo -e "${BLUE}📂 Preparazione directory...${NC}"
mkdir -p "$INSTALL_DIR"
cp -r . "$INSTALL_DIR/"
cd "$INSTALL_DIR"

# Build
echo ""
echo -e "${BLUE}🔨 Compilazione Scid Community...${NC}"
echo "Questo potrebbe richiedere alcuni minuti..."
echo ""

if [ -f "dgx-spark-port/build_dgx_spark.sh" ]; then
    chmod +x dgx-spark-port/build_dgx_spark.sh
    ./dgx-spark-port/build_dgx_spark.sh
else
    echo -e "${YELLOW}⚠️  Script build non trovato, uso make generico...${NC}"
    make clean || true
    ./configure || true
    make -j$(nproc)
fi

if [ ! -f "./scidCommunity" ]; then
    echo -e "${RED}❌ Errore: Compilazione fallita${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Compilazione completata${NC}"

# Installa AI Bridge
echo ""
if [ "$WITH_AI" = true ]; then
    echo -e "${BLUE}🤖 Installazione AI Bridge...${NC}"
    
    if [ -d "$PYTHON_ENV" ]; then
        echo -e "${YELLOW}⚠️  Ambiente Python già esistente in $PYTHON_ENV${NC}"
        read -p "Ricrearlo? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            rm -rf "$PYTHON_ENV"
        fi
    fi
    
    if [ ! -d "$PYTHON_ENV" ]; then
        echo "Creazione ambiente Python..."
        python3 -m venv "$PYTHON_ENV"
        source "$PYTHON_ENV/bin/activate"
        
        echo "Installazione pacchetti Python..."
        pip install --upgrade pip
        pip install torch chess pandas
        
        echo -e "${GREEN}✅ AI Bridge installato${NC}"
    else
        echo -e "${GREEN}✅ AI Bridge già presente${NC}"
    fi
    
    # Verifica Stockfish
    if [ ! -f "$HOME/Stockfish-sf_18/src/stockfish" ]; then
        echo -e "${YELLOW}⚠️  Stockfish non trovato in $HOME/Stockfish-sf_18/${NC}"
        echo "Per usare l'AI, compila Stockfish:"
        echo "  cd ~"
        echo "  git clone https://github.com/official-stockfish/Stockfish.git Stockfish-sf_18"
        echo "  cd Stockfish-sf_18/src"
        echo "  make -j$(nproc) build ARCH=armv8"
    fi
else
    echo -e "${BLUE}🤖 AI Bridge saltato (usa --with-ai per installarlo)${NC}"
fi

# Genera libri
echo ""
if [ "$WITH_BOOKS" = true ]; then
    echo -e "${BLUE}📚 Generazione libri gambetti...${NC}"
    
    if command -v pdflatex &> /dev/null; then
        cd ai_bridge
        source "$PYTHON_ENV/bin/activate" 2>/dev/null || true
        ./create_gambit_book.sh
        cd ..
        echo -e "${GREEN}✅ Libri generati in ai_bridge/book_output/${NC}"
    else
        echo -e "${YELLOW}⚠️  LaTeX non installato, impossibile generare libri${NC}"
        echo "Installa con: sudo apt-get install texlive-base"
    fi
else
    echo -e "${BLUE}📚 Generazione libri saltata (usa --with-books per generarli)${NC}"
fi

# Crea launcher
echo ""
echo -e "${BLUE}🚀 Creazione launcher...${NC}"

cat > "$HOME/scidCommunity-dgx.sh" << 'EOF'
#!/bin/bash
cd ~/scidCommunity-dgx
./scidCommunity "$@"
EOF

chmod +x "$HOME/scidCommunity-dgx.sh"

# Crea desktop entry
cat > "$HOME/.local/share/applications/scidCommunity-dgx.desktop" << EOF
[Desktop Entry]
Name=Scid Community DGX
Comment=Chess database with AI analysis
Exec=$HOME/scidCommunity-dgx.sh
Icon=$INSTALL_DIR/pixmaps/scid.png
Type=Application
Categories=Game;BoardGame;
Terminal=false
EOF

echo -e "${GREEN}✅ Launcher creato${NC}"

# Sommario
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║   ✅ INSTALLAZIONE COMPLETATA!                             ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo -e "${GREEN}📍 Installato in: $INSTALL_DIR${NC}"
echo ""
echo "Per avviare Scid:"
echo "  $HOME/scidCommunity-dgx.sh"
echo "  oppure"
echo "  cd $INSTALL_DIR && ./scidCommunity"
echo ""

if [ "$WITH_AI" = true ]; then
    echo -e "${BLUE}🤖 AI Bridge:${NC}"
    echo "  - Apri Scid → Strumenti → Opening Report"
    echo "  - Clicca 'Analizza con AI'"
    echo ""
fi

if [ "$WITH_BOOKS" = true ]; then
    echo -e "${BLUE}📚 Libri gambetti:${NC}"
    echo "  - Disponibili in: $INSTALL_DIR/ai_bridge/book_output/"
    echo ""
fi

echo "Documentazione:"
echo "  - README: $INSTALL_DIR/README.md"
echo "  - AI Guide: $INSTALL_DIR/ai_bridge/AI_INTEGRATION_README.md"
echo ""
echo -e "${GREEN}Buon divertimento con Scid Community DGX! 🚀♟️${NC}"
echo ""
