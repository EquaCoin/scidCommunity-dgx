#!/bin/bash
#
# Script per precaricare i modelli LLM in memoria
# Da eseguire prima di usare Scid per velocizzare l'analisi
#

echo "════════════════════════════════════════════════════════════"
echo "  🔥 Pre-caricamento Modelli LLM"
echo "════════════════════════════════════════════════════════════"
echo ""

LLAMA_DIR="/home/aintel/llama.cpp"
MODELS_DIR="$LLAMA_DIR/models"

check_model() {
    local model=$1
    local name=$2
    
    if [ -f "$MODELS_DIR/$model" ]; then
        size=$(ls -lh "$MODELS_DIR/$model" | awk '{print $5}')
        echo "  ✅ $name ($size)"
        return 0
    else
        echo "  ❌ $name - Non trovato"
        return 1
    fi
}

echo "📦 Modelli disponibili:"
check_model "Qwen2.5-7B-Instruct-Q4_K_M.gguf" "Qwen 7B"
check_model "Xortron_GGUF_Q8.gguf" "Xortron Q8"
echo ""

# Funzione per caricare modello
warmup_model() {
    local model_file=$1
    local model_name=$2
    local warmup_time=$3
    
    if [ ! -f "$MODELS_DIR/$model_file" ]; then
        return
    fi
    
    echo ""
    echo "⏳ Caricamento $model_name in corso..."
    echo "   (attendere $warmup_time secondi)"
    echo ""
    
    # Carica il modello con un prompt semplice e breve
    timeout $warmup_time "$LLAMA_DIR/build/bin/llama-cli" \
        -m "$MODELS_DIR/$model_file" \
        -p "Hi" \
        -n 5 \
        --temp 0.1 \
        2>&1 | tail -5 &
    
    PID=$!
    
    # Barra di progresso
    for i in $(seq 1 $warmup_time); do
        echo -n "."
        sleep 1
        if ! ps -p $PID > /dev/null 2>&1; then
            break
        fi
    done
    
    kill $PID 2>/dev/null
    wait $PID 2>/dev/null
    
    echo ""
    echo "✅ $model_name caricato in memoria!"
}

# Menu di selezione
echo "Scegli il modello da pre-caricare:"
echo ""
echo "1) Qwen 7B (4GB) - Veloce, 1-2 minuti"
echo "2) Xortron Q8 (24GB) - Lento, 5-10 minuti"
echo "3) Entrambi"
echo "4) Esci"
echo ""
read -p "Scelta (1-4): " choice

case $choice in
    1)
        warmup_model "Qwen2.5-7B-Instruct-Q4_K_M.gguf" "Qwen 7B" 120
        ;;
    2)
        warmup_model "Xortron_GGUF_Q8.gguf" "Xortron Q8" 600
        ;;
    3)
        warmup_model "Qwen2.5-7B-Instruct-Q4_K_M.gguf" "Qwen 7B" 120
        warmup_model "Xortron_GGUF_Q8.gguf" "Xortron Q8" 600
        ;;
    4)
        echo "Uscita."
        exit 0
        ;;
    *)
        echo "Scelta non valida"
        exit 1
        ;;
esac

echo ""
echo "════════════════════════════════════════════════════════════"
echo "  ✅ Modello pronto in memoria!"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "Ora puoi avviare Scid e usare 'Commento LLM'"
echo "La prima analisi sarà molto più veloce."
echo ""
