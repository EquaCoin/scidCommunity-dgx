#!/bin/bash
# Script per aggiungere Nemotron-3-Nano-30B-A3B-GGUF alla configurazione

set -e

MODEL_PATH="/home/aintel/models/NVIDIA-Nemotron-3-Nano-30B-A3B-Q4_K_M.gguf"
TARGET_SIZE=22000000000  # ~22 GB

echo "=========================================="
echo "  Aggiunta Nemotron-30B-A3B GGUF"
echo "=========================================="
echo ""

# 1. Verifica download completato
echo "🔍 Verifico download Nemotron-30B-A3B..."
if [ ! -f "$MODEL_PATH" ]; then
    echo "❌ Modello non trovato: $MODEL_PATH"
    exit 1
fi

MODEL_SIZE=$(stat -c%s "$MODEL_PATH" 2>/dev/null || stat -f%z "$MODEL_PATH" 2>/dev/null)
SIZE_GB=$(echo "scale=2; $MODEL_SIZE / 1024 / 1024 / 1024" | bc)

if [ "$MODEL_SIZE" -lt "$TARGET_SIZE" ]; then
    echo "❌ Download incompleto: ${SIZE_GB}GB / ~22GB richiesti"
    exit 1
fi

echo "✅ Modello Nemotron-30B-A3B verificato (${SIZE_GB}GB)"
echo ""

# 2. Aggiungi a llm_commentary.py
echo "📝 Aggiungo Nemotron-30B-A3B alla configurazione..."

python3 << 'PYEOF'
import re

file_path = "/home/aintel/scidCommunity-dgx/ai_bridge/llm_commentary.py"

with open(file_path, 'r') as f:
    content = f.read()

# Verifica se già presente
if "nemotron30b" in content:
    print("ℹ️  Nemotron-30B-A3B già configurato")
else:
    # Aggiungi a AVAILABLE_MODELS
    models_block = '''    AVAILABLE_MODELS = {
        "nemotron30b": {
            "name": "Nemotron-3-Nano-30B-A3B (NVIDIA)",
            "file": "NVIDIA-Nemotron-3-Nano-30B-A3B-Q4_K_M.gguf",
            "size": "22GB",
            "speed": "Medio",
            "quality": "Eccellente (NVIDIA Enterprise MoE)"
        },'''
    
    content = content.replace(
        '    AVAILABLE_MODELS = {',
        models_block
    )
    
    # Aggiungi porta (dopo xortron)
    content = content.replace(
        '"xortron": 8082',
        '"xortron": 8082,\n        "nemotron30b": 8083'
    )
    
    with open(file_path, 'w') as f:
        f.write(content)
    
    print("✅ Nemotron-30B-A3B aggiunto a llm_commentary.py")
    print("   Porta assegnata: 8083")

PYEOF

echo ""

# 3. Avvia server Nemotron sulla porta 8083
echo "🚀 Avvio Nemotron-30B-A3B sulla porta 8083..."

# Verifica porta libera
if lsof -Pi :8083 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "⚠️  Porta 8083 occupata, fermo processo esistente..."
    kill $(lsof -Pi :8083 -sTCP:LISTEN -t) 2>/dev/null || true
    sleep 2
fi

nohup /home/aintel/llama.cpp/build/bin/llama-server \
    -m "$MODEL_PATH" \
    --port 8083 \
    --threads 8 \
    -ngl 9999 \
    --chat-template llama3 \
    --timeout 600 \
    --ctx-size 8192 \
    > /tmp/llama-server-nemotron.log 2>&1 &

NEW_PID=$!
sleep 10

# Verifica avvio
if kill -0 $NEW_PID 2>/dev/null; then
    echo "✅ Server Nemotron-30B-A3B avviato (PID: $NEW_PID)"
    echo "   URL: http://localhost:8083"
else
    echo "❌ Errore avvio server!"
    exit 1
fi

echo ""
echo "=========================================="
echo "  ✅ Nemotron-30B-A3B PRONTO!"
echo "=========================================="
echo ""
echo "Configurazione finale tripla:"
echo "  Porta 8081: Qwen 32B              (20GB)"
echo "  Porta 8082: Xortron               (24GB)"
echo "  Porta 8083: Nemotron-30B-A3B ⭐    (22GB) NVIDIA!"
echo ""
echo "Totale: ~66GB / 128GB RAM unificata"
echo ""
echo "Per testare:"
echo "  from ai_bridge.llm_commentary import LLMCommentaryGenerator"
echo "  gen = LLMCommentaryGenerator(model_key='nemotron30b')"
