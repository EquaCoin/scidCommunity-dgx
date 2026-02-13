#!/bin/bash
# Avvio rapido: carica Qwen 32B (default) e avvia Scid automaticamente

cd "$(dirname "$0")"

LLAMA_CPP="/home/aintel/Downloads/llama.cpp/build/bin"
MODELS_DIR="/home/aintel/models"

echo "🚀 ScidCommunity DGX - Avvio Rapido"
echo ""

# Verifica se Qwen 32B è già attivo
if curl -s http://127.0.0.1:8081/health 2>/dev/null | grep -q '"status":"ok"'; then
    echo "✅ Qwen 32B già attivo"
else
    echo "🔄 Avvio Qwen 32B..."
    nohup $LLAMA_CPP/llama-server \
        -m "$MODELS_DIR/Qwen2.5-32B-Instruct-Q4_K_M.gguf" \
        --port 8081 --threads 8 -ngl 9999 --chat-template chatml --ctx-size 8192 \
        > /tmp/llama-qwen.log 2>&1 &
    
    echo -n "   ⏳ Caricamento"
    for i in {1..120}; do
        curl -s http://127.0.0.1:8081/health > /dev/null 2>&1 && break
        echo -n "."
        sleep 1
    done
    echo ""
    echo "✅ Qwen 32B pronto!"
fi

echo ""
echo "🎮 Avvio ScidCommunity..."
echo ""
./scidCommunity
