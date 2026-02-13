#!/bin/bash
# Script per aggiungere Nemotron-3-Nano-30B-A3B alla configurazione

MODEL_FILE="*nemotron*30b*"  # Pattern matching per il file
MODEL_DIRS="/home/aintel/models /home/aintel/Downloads"

echo "🔍 Ricerca Nemotron-3-Nano-30B-A3B..."
MODEL_PATH=""
for dir in $MODEL_DIRS; do
    if [ -d "$dir" ]; then
        found=$(find "$dir" -maxdepth 1 -iname "*nemotron*30b*.gguf" 2>/dev/null | head -1)
        if [ -n "$found" ]; then
            MODEL_PATH="$found"
            echo "✅ Trovato: $MODEL_PATH"
            ls -lh "$MODEL_PATH"
            break
        fi
    fi
done

if [ -z "$MODEL_PATH" ]; then
    echo "❌ Modello non trovato. Attendo il completamento del download..."
    echo "   Cercato in: $MODEL_DIRS"
    exit 1
fi

# Ottieni nome file
MODEL_BASENAME=$(basename "$MODEL_PATH")
MODEL_SIZE=$(stat -c%s "$MODEL_PATH" 2>/dev/null || stat -f%z "$MODEL_PATH" 2>/dev/null)
SIZE_GB=$(echo "scale=1; $MODEL_SIZE / 1024 / 1024 / 1024" | bc)

echo ""
echo "📊 Configurazione Nemotron-3-Nano-30B-A3B:"
echo "   File: $MODEL_BASENAME"
echo "   Dimensione: ${SIZE_GB} GB"
echo "   Percorso: $MODEL_PATH"
echo ""

# Aggiungi a llm_commentary.py
python3 << 'PYEOF'
import os

file_path = "/home/aintel/scidCommunity-dgx/ai_bridge/llm_commentary.py"

with open(file_path, 'r') as f:
    content = f.read()

# Verifica se già presente
if "nemotron30b" in content:
    print("ℹ️  Nemotron 30B già configurato")
else:
    # Trova la posizione di AVAILABLE_MODELS e aggiungi nemotron30b
    models_block = '''    AVAILABLE_MODELS = {
        "nemotron30b": {
            "name": "Nemotron-3-Nano-30B-A3B",
            "file": "''' + os.environ.get("MODEL_BASENAME", "nemotron-30b.gguf") + '''",
            "size": "~18-20GB",
            "speed": "Medio",
            "quality": "Eccellente (NVIDIA Enterprise)"
        },'''
    
    content = content.replace(
        '    AVAILABLE_MODELS = {',
        models_block
    )
    
    # Aggiungi porta
    content = content.replace(
        '"qwen32b": 8083,',
        '"nemotron30b": 8083,\n        "qwen32b": 8083,'
    )
    
    with open(file_path, 'w') as f:
        f.write(content)
    
    print("✅ Nemotron 30B aggiunto a llm_commentary.py")
    print("   Porta assegnata: 8083")

PYEOF

echo ""
echo "📝 Per utilizzare Nemotron 30B:"
echo "   from ai_bridge.llm_commentary import LLMCommentaryGenerator"
echo "   gen = LLMCommentaryGenerator(model_key='nemotron30b')"
echo ""
echo "🚀 Ora puoi avviare il server:"
echo "   llama-server -m '$MODEL_PATH' --port 8083 --threads 8 -ngl 9999"
