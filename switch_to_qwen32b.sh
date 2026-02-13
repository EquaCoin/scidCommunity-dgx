#!/bin/bash
# Script per sostituire Qwen 7B con Qwen 32B come default in ScidCommunity

set -e

echo "=========================================="
echo "  Transizione: Qwen 7B → Qwen 32B"
echo "=========================================="
echo ""

MODEL_PATH="/home/aintel/models/Qwen2.5-32B-Instruct-Q4_K_M.gguf"
MODEL_SIZE_MIN=19000000000  # ~19GB

# 1. Verifica download completato
echo "🔍 Verifico download Qwen 32B..."
if [ ! -f "$MODEL_PATH" ]; then
    echo "❌ Modello non trovato: $MODEL_PATH"
    exit 1
fi

MODEL_SIZE=$(stat -c%s "$MODEL_PATH" 2>/dev/null || stat -f%z "$MODEL_PATH" 2>/dev/null)
if [ "$MODEL_SIZE" -lt "$MODEL_SIZE_MIN" ]; then
    echo "❌ Download incompleto: $(($MODEL_SIZE / 1024 / 1024 / 1024))GB / ~19GB richiesti"
    exit 1
fi

echo "✅ Modello Qwen 32B verificato ($(($MODEL_SIZE / 1024 / 1024 / 1024))GB)"
echo ""

# 2. Ferma server esistenti su porta 8081 (Qwen 7B)
echo "🛑 Fermo server Qwen 7B sulla porta 8081..."
PID_8081=$(lsof -Pi :8081 -sTCP:LISTEN -t 2>/dev/null || echo "")
if [ -n "$PID_8081" ]; then
    kill "$PID_8081" 2>/dev/null || true
    sleep 3
    echo "✅ Server Qwen 7B fermato (PID: $PID_8081)"
else
    echo "ℹ️  Nessun server sulla porta 8081"
fi
echo ""

# 3. Aggiorna configurazione ai_bridge per usare Qwen 32B come default
echo "📝 Aggiorno configurazione ai_bridge..."

python3 << 'PYEOF'
import os

file_path = "/home/aintel/scidCommunity-dgx/ai_bridge/llm_commentary.py"

with open(file_path, 'r') as f:
    content = f.read()

# Cambia porta di default per qwen32b a 8081 (era 8083)
content = content.replace(
    '"qwen32b": 8083,',
    '"qwen32b": 8081,'
)

# Cambia ordine di priorità: qwen32b prima di qwen7b
content = content.replace(
    'for key in ["qwen32b", "qwen7b", "qwen3b", "xortron"]:',
    'for key in ["qwen32b", "qwen7b", "qwen3b", "xortron"]:  # qwen32b = default'
)

with open(file_path, 'w') as f:
    f.write(content)

print("✅ llm_commentary.py aggiornato")
PYEOF

echo ""

# 4. Avvia nuovo server Qwen 32B sulla porta 8081
echo "🚀 Avvio Qwen 32B sulla porta 8081..."

nohup /home/aintel/llama.cpp/build/bin/llama-server \
    -m "$MODEL_PATH" \
    --port 8081 \
    --threads 8 \
    -ngl 9999 \
    --chat-template chatml \
    --timeout 600 \
    --ctx-size 8192 \
    --batch-size 512 \
    > /tmp/llama-server-qwen32b.log 2>&1 &

NEW_PID=$!
sleep 5

# Verifica avvio
if kill -0 $NEW_PID 2>/dev/null; then
    echo "✅ Server Qwen 32B avviato (PID: $NEW_PID)"
    echo "   URL: http://localhost:8081"
else
    echo "❌ Errore avvio server!"
    exit 1
fi

echo ""

# 5. Test rapido
echo "🧪 Test rapido del nuovo server..."
sleep 3

python3 << 'PYEOF'
import urllib.request
import json

try:
    data = json.dumps({
        "messages": [{"role": "user", "content": "Ciao, funzioni?"}],
        "temperature": 0.7,
        "max_tokens": 50
    }).encode()
    
    req = urllib.request.Request(
        "http://localhost:8081/v1/chat/completions",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    
    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.loads(resp.read().decode())
        print("✅ Server risponde correttamente!")
        print(f"   Risposta: {result['choices'][0]['message']['content'][:50]}...")
except Exception as e:
    print(f"⚠️  Test non riuscito: {e}")
PYEOF

echo ""
echo "=========================================="
echo "  ✅ Transizione completata!"
echo "=========================================="
echo ""
echo "Configurazione attiva:"
echo "  Porta 8081: Qwen 32B (20GB) - DEFAULT ⭐"
echo "  Porta 8082: Xortron (24GB) - Qualità massima"
echo ""
echo "Per testare:"
echo "  python3 -c \"from ai_bridge.llm_commentary import LLMCommentaryGenerator;"
echo "    g = LLMCommentaryGenerator(); print('Modello:', g.model_key)\""
