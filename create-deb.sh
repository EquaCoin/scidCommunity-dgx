#!/bin/bash
#
# Crea pacchetto Debian (.deb) per Scid Community DGX
# Richiede: dpkg-deb

set -e

VERSION="5.1.2-dgx"
PACKAGE="scid-community-dgx"
ARCH="arm64"
MAINTAINER="Your Name <your.email@example.com>"
DESCRIPTION="Scid Community Chess Database - DGX SPARK Edition"

# Directory temporanea
DEB_DIR="${PACKAGE}_${VERSION}_${ARCH}"
INSTALL_PREFIX="usr/local"

echo "📦 Creazione pacchetto Debian ${PACKAGE}_${VERSION}_${ARCH}.deb"
echo ""

# Pulisci precedente
rm -rf "$DEB_DIR"
rm -f "${PACKAGE}_"*"_${ARCH}.deb"

# Crea struttura
echo "📂 Creazione struttura..."
mkdir -p "$DEB_DIR/DEBIAN"
mkdir -p "$DEB_DIR/${INSTALL_PREFIX}/share/scid-community-dgx"
mkdir -p "$DEB_DIR/${INSTALL_PREFIX}/bin"
mkdir -p "$DEB_DIR/${INSTALL_PREFIX}/share/applications"
mkdir -p "$DEB_DIR/${INSTALL_PREFIX}/share/doc/scid-community-dgx"

# Compila prima
echo "🔨 Compilazione..."
if [ ! -f "./scidCommunity" ]; then
    make build
fi

# Copia file
echo "📋 Copia file..."
cp -r tcl "$DEB_DIR/${INSTALL_PREFIX}/share/scid-community-dgx/"
cp -r ai_bridge "$DEB_DIR/${INSTALL_PREFIX}/share/scid-community-dgx/"
cp -r dgx-spark-port "$DEB_DIR/${INSTALL_PREFIX}/share/scid-community-dgx/"
cp scidCommunity "$DEB_DIR/${INSTALL_PREFIX}/bin/scid-community-dgx"
cp README.md CHANGELOG.md "$DEB_DIR/${INSTALL_PREFIX}/share/doc/scid-community-dgx/"

# Crea launcher
cat > "$DEB_DIR/${INSTALL_PREFIX}/bin/scid-community-dgx" << 'EOF'
#!/bin/bash
cd /usr/local/share/scid-community-dgx
exec ./scidCommunity "$@"
EOF
chmod +x "$DEB_DIR/${INSTALL_PREFIX}/bin/scid-community-dgx"

# Desktop entry
cat > "$DEB_DIR/${INSTALL_PREFIX}/share/applications/scid-community-dgx.desktop" << EOF
[Desktop Entry]
Name=Scid Community DGX
Comment=Chess Database with AI Analysis
Exec=/usr/local/bin/scid-community-dgx
Icon=/usr/local/share/scid-community-dgx/pixmaps/scid.png
Type=Application
Categories=Game;BoardGame;
Terminal=false
EOF

# File control
cat > "$DEB_DIR/DEBIAN/control" << EOF
Package: ${PACKAGE}
Version: ${VERSION}
Section: games
Priority: optional
Architecture: ${ARCH}
Depends: tcl, tk, python3, python3-venv
Recommends: texlive-base, pandoc
Maintainer: ${MAINTAINER}
Description: ${DESCRIPTION}
 Scid Community Chess Database optimized for NVIDIA DGX SPARK.
 Features:
  - AI analysis with Stockfish SF18 integration
  - Opening Report with LaTeX/ODT export
  - Gambit book generator
  - ARM64 NEON optimizations
EOF

# Script post-install
cat > "$DEB_DIR/DEBIAN/postinst" << 'EOF'
#!/bin/bash
set -e

echo "🎉 Scid Community DGX installato!"
echo ""
echo "Per avviare: scid-community-dgx"
echo ""
echo "Per installare l'AI Bridge:"
echo "  sudo /usr/local/share/scid-community-dgx/install.sh --with-ai"
echo ""

exit 0
EOF
chmod 755 "$DEB_DIR/DEBIAN/postinst"

# Script pre-rimozione
cat > "$DEB_DIR/DEBIAN/prerm" << 'EOF'
#!/bin/bash
set -e
# Cleanup se necessario
exit 0
EOF
chmod 755 "$DEB_DIR/DEBIAN/prerm"

# Costruisci pacchetto
echo "🔧 Costruzione pacchetto..."
dpkg-deb --build "$DEB_DIR"

# Pulisci
rm -rf "$DEB_DIR"

echo ""
echo "✅ Pacchetto creato: ${PACKAGE}_${VERSION}_${ARCH}.deb"
echo ""
echo "Per installare:"
echo "  sudo dpkg -i ${PACKAGE}_${VERSION}_${ARCH}.deb"
echo "  sudo apt-get install -f  # Per dipendenze mancanti"
echo ""
