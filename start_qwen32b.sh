#!/bin/bash
# Script per avviare llama-server con Qwen 32B

MODEL_PATH="/home/aintel/models/Qwen2.5-32B-Instruct-Q4_K_M.gguf"
PORT=8083
LLAMA_SERVER="/home/aintel/llama.cpp/build/bin/llama-server"

# Verifica che il modello esista e sia completo (~20GB)
if [ ! -f "$MODEL_PATH" ]; then
    echo "❌ Modello non trovato: $MODEL_PATH"
    exit 1
fi

MODEL_SIZE=$(stat -c%s "$MODEL_PATH" 2>/dev/null || stat -f%z "$MODEL_PATH" 2>/dev/null)
if [ "$MODEL_SIZE" -lt 19000000000 ]; then
    echo "⚠️  Download incompleto: $(($MODEL_SIZE / 1024 / 1024 / 1024))GB / ~19GB richiesti"
    echo "   Attendi il completamento del download prima di avviare."
    exit 1
fi

echo "✅ Modello Qwen 32B trovato ($(($MODEL_SIZE / 1024 / 1024 / 1024))GB)"

# Verifica che la porta sia libera
if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "⚠️  Porta $PORT già occupata. Server già in esecuzione?"
    exit 1
fi

echo "🚀 Avvio llama-server con Qwen 32B sulla porta $PORT..."
echo "   URL: http://localhost:$PORT"
echo ""

# Avvio server con parametri ottimizzati per 32B
"$LLAMA_SERVER" \
    -m "$MODEL_PATH" \
    --port $PORT \
    --threads 8 \
    -ngl 9999 \
    --chat-template chatml \
    --timeout 600 \
    --ctx-size 8192 \
    --batch-size 512

echo ""
echo "✅ Server Qwen 32B fermato."
