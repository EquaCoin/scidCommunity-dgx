# Makefile for Scid Community DGX SPARK Edition

.PHONY: all build install clean ai books test help

# Default target
all: build

help:
	@echo "Scid Community DGX - Comandi disponibili:"
	@echo ""
	@echo "  make build      - Compila Scid Community"
	@echo "  make install    - Installa nel sistema (utente)"
	@echo "  make ai         - Installa AI Bridge (richiede ~2GB)"
	@echo "  make books      - Genera libri gambetti"
	@echo "  make test       - Esegui test"
	@echo "  make clean      - Pulisci file compilazione"
	@echo "  make uninstall  - Rimuovi installazione"
	@echo ""
	@echo "Combina: make build ai books"

build:
	@echo "🔨 Compilazione Scid Community..."
	chmod +x dgx-spark-port/build_dgx_spark.sh
	./dgx-spark-port/build_dgx_spark.sh
	@echo "✅ Build completata!"

install:
	@echo "📦 Installazione..."
	chmod +x install.sh
	./install.sh
	@echo "✅ Installazione completata!"

ai:
	@echo "🤖 Installazione AI Bridge..."
	./install.sh --with-ai
	@echo "✅ AI Bridge installato!"

books:
	@echo "📚 Generazione libri..."
	./install.sh --with-books
	@echo "✅ Libri generati!"

test:
	@echo "🧪 Esecuzione test..."
	@echo "Test AI Bridge..."
	cd ai_bridge && chmod +x test_ai_integration.sh && ./test_ai_integration.sh
	@echo "✅ Test completati!"

clean:
	@echo "🧹 Pulizia..."
	make -C src clean 2>/dev/null || true
	rm -f *.o *.a
	rm -rf build/
	rm -rf ai_bridge/__pycache__
	rm -f ai_bridge/*.pyc
	@echo "✅ Pulizia completata!"

uninstall:
	@echo "❌ Rimozione..."
	@echo "Rimozione installazione da $(HOME)/scidCommunity-dgx..."
	rm -rf $(HOME)/scidCommunity-dgx
	rm -f $(HOME)/scidCommunity-dgx.sh
	rm -f $(HOME)/.local/share/applications/scidCommunity-dgx.desktop
	@echo "⚠️  Per rimuovere anche l'ambiente Python: rm -rf $(HOME)/scid-ai-env"
	@echo "✅ Rimozione completata!"
