#!/bin/bash
### Test completo integrazione AI

echo "=============================================="
echo "  TEST INTEGRAZIONE AI - Scid Community"
echo "=============================================="
echo ""

# Verifica ambiente Python
echo "1. Verifica ambiente Python..."
if [ -f "/home/aintel/scid-ai-env/bin/python" ]; then
    echo "   ✓ Ambiente trovato"
else
    echo "   ✗ Ambiente mancante! Esegui:"
    echo "     cd /home/aintel && python3 -m venv scid-ai-env"
    exit 1
fi

# Verifica Stockfish
echo "2. Verifica Stockfish..."
if [ -f "/home/aintel/Stockfish-sf_18/src/stockfish" ]; then
    echo "   ✓ Stockfish trovato"
else
    echo "   ✗ Stockfish mancante!"
    exit 1
fi

# Verifica script Python
echo "3. Verifica AI Bridge..."
if [ -f "/home/aintel/scidCommunity-dgx/ai_bridge/scid_ai_bridge.py" ]; then
    echo "   ✓ Script trovato"
else
    echo "   ✗ Script mancante!"
    exit 1
fi

# Test analisi
echo "4. Test analisi posizione..."
source /home/aintel/scid-ai-env/bin/activate
cd /home/aintel/scidCommunity-dgx/ai_bridge

RESULT=$(python3 scid_ai_bridge.py scid "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1" 15 2>&1)

if echo "$RESULT" | grep -q "ANALISI AI"; then
    echo "   ✓ Analisi funzionante"
    echo ""
    echo "   Output di esempio:"
    echo "$RESULT" | head -10
else
    echo "   ✗ Analisi fallita!"
    echo "$RESULT"
    exit 1
fi

echo ""
echo "=============================================="
echo "  ✓ TUTTO OK! AI integrata correttamente"
echo "=============================================="
echo ""
echo "Per usare in Scid:"
echo "  1. Apri Scid"
echo "  2. Vai a Strumenti → Opening Report"
echo "  3. Clicca 'Analizza con AI'"
echo ""
