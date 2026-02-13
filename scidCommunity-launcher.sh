#!/bin/bash
# Launcher unificato per ScidCommunity + LLM

cd "$(dirname "$0")"

LLAMA_CPP="/home/aintel/Downloads/llama.cpp/build/bin"
MODELS_DIR="/home/aintel/models"

echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║         🎮 SCIDCOMMUNITY DGX - LAUNCHER                          ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""

# Verifica quali server sono già attivi
qwen_running=$(curl -s http://127.0.0.1:8081/health 2>/dev/null | grep -c '"status":"ok"')
xort_running=$(curl -s http://127.0.0.1:8082/health 2>/dev/null | grep -c '"status":"ok"')
nemo_running=$(curl -s http://127.0.0.1:8083/health 2>/dev/null | grep -c '"status":"ok"')

if [ $qwen_running -eq 1 ] || [ $xort_running -eq 1 ] || [ $nemo_running -eq 1 ]; then
    echo "✅ Server LLM già attivi:"
    [ $qwen_running -eq 1 ] && echo "   • Qwen 32B (porta 8081)"
    [ $xort_running -eq 1 ] && echo "   • Xortron (porta 8082)"
    [ $nemo_running -eq 1 ] && echo "   • Nemotron 30B (porta 8083)"
    echo ""
    read -p "🎮 Avviare ScidCommunity? (s/n): " start_scid
    if [ "$start_scid" = "s" ] || [ "$start_scid" = "S" ]; then
        echo ""
        echo "🚀 Avvio ScidCommunity..."
        ./scidCommunity
        exit 0
    fi
fi

echo "📋 Modelli disponibili:"
echo ""
echo "   1) Qwen 32B (19GB) ⭐ - Default bilanciato"
echo "   2) Xortron (24GB) - Qualità massima"
echo "   3) Nemotron 30B (23GB) - NVIDIA Enterprise"
echo "   4) Tutti e 3 (66GB) - Switch istantaneo"
echo "   5) Solo Scid (senza LLM)"
echo ""
read -p "Scelta [1-5]: " choice

case $choice in
    1)
        echo ""
        echo "🔄 Avvio Qwen 32B..."
        nohup $LLAMA_CPP/llama-server \
            -m "$MODELS_DIR/Qwen2.5-32B-Instruct-Q4_K_M.gguf" \
            --port 8081 --threads 8 -ngl 9999 --chat-template chatml --ctx-size 8192 \
            > /tmp/llama-qwen.log 2>&1 &
        echo "   ⏳ Attesa caricamento (1-2 min)..."
        for i in {1..120}; do
            curl -s http://127.0.0.1:8081/health > /dev/null 2>&1 && break
            sleep 1
        done
        ;;
    2)
        echo ""
        echo "🔄 Avvio Xortron..."
        nohup $LLAMA_CPP/llama-server \
            -m "$MODELS_DIR/Xortron_GGUF_Q8.gguf" \
            --port 8082 --threads 8 -ngl 9999 --chat-template llama3 --ctx-size 8192 \
            > /tmp/llama-xortron.log 2>&1 &
        echo "   ⏳ Attesa caricamento (2-3 min)..."
        for i in {1..180}; do
            curl -s http://127.0.0.1:8082/health > /dev/null 2>&1 && break
            sleep 1
        done
        ;;
    3)
        echo ""
        echo "🔄 Avvio Nemotron 30B..."
        nohup $LLAMA_CPP/llama-server \
            -m "$MODELS_DIR/NVIDIA-Nemotron-3-Nano-30B-A3B-Q4_K_M.gguf" \
            --port 8083 --threads 8 -ngl 9999 --chat-template llama3 --ctx-size 8192 \
            > /tmp/llama-nemotron.log 2>&1 &
        echo "   ⏳ Attesa caricamento (2-3 min)..."
        for i in {1..180}; do
            curl -s http://127.0.0.1:8083/health > /dev/null 2>&1 && break
            sleep 1
        done
        ;;
    4)
        echo ""
        echo "🔄 Avvio tutti e 3 i modelli..."
        nohup $LLAMA_CPP/llama-server -m "$MODELS_DIR/Qwen2.5-32B-Instruct-Q4_K_M.gguf" \
            --port 8081 --threads 8 -ngl 9999 --chat-template chatml --ctx-size 8192 \
            > /tmp/llama-qwen.log 2>&1 &
        nohup $LLAMA_CPP/llama-server -m "$MODELS_DIR/Xortron_GGUF_Q8.gguf" \
            --port 8082 --threads 8 -ngl 9999 --chat-template llama3 --ctx-size 8192 \
            > /tmp/llama-xortron.log 2>&1 &
        nohup $LLAMA_CPP/llama-server -m "$MODELS_DIR/NVIDIA-Nemotron-3-Nano-30B-A3B-Q4_K_M.gguf" \
            --port 8083 --threads 8 -ngl 9999 --chat-template llama3 --ctx-size 8192 \
            > /tmp/llama-nemotron.log 2>&1 &
        echo "   ⏳ Attesa caricamento (4-6 min)..."
        q=0; x=0; n=0
        for i in {1..360}; do
            [ $q -eq 0 ] && curl -s http://127.0.0.1:8081/health > /dev/null 2>&1 && q=1 && echo "   ✅ Qwen 32B pronto"
            [ $x -eq 0 ] && curl -s http://127.0.0.1:8082/health > /dev/null 2>&1 && x=1 && echo "   ✅ Xortron pronto"
            [ $n -eq 0 ] && curl -s http://127.0.0.1:8083/health > /dev/null 2>&1 && n=1 && echo "   ✅ Nemotron 30B pronto"
            [ $q -eq 1 ] && [ $x -eq 1 ] && [ $n -eq 1 ] && break
            sleep 1
        done
        ;;
    5)
        echo ""
        echo "⚠️  Avvio Scid senza LLM (analisi AI non disponibile)"
        sleep 2
        ./scidCommunity
        exit 0
        ;;
    *)
        echo "Scelta non valida"
        exit 1
        ;;
esac

echo ""
echo "✅ Server LLM pronto!"
echo ""
echo "🚀 Avvio ScidCommunity..."
echo ""

# Avvia Scid
./scidCommunity

# Dopo la chiusura di Scid
# echo ""
# read -p "🛑 Fermare i server LLM? (s/n): " stop_servers
# if [ "$stop_servers" = "s" ] || [ "$stop_servers" = "S" ]; then
#     pkill -f llama-server
#     echo "✅ Server fermati"
# fi
