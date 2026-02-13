#!/bin/bash
# Script per precaricare i modelli LLM in memoria

echo "========================================="
echo "  Pre-caricamento modelli LLM per Scid"
echo "========================================="
echo ""

LLAMA_CPP="/home/aintel/Downloads/llama.cpp/build/bin"
MODELS_DIR="/home/aintel/models"
NEMOTRON_PATH="/home/aintel/models/NVIDIA-Nemotron-3-Nano-30B-A3B-Q4_K_M.gguf"

echo "Modelli disponibili:"
echo "1) Qwen 32B (19GB) - Porta 8081 - Qualità/Velocità bilanciata ⭐"
echo "2) Xortron (24GB)  - Porta 8082 - Qualità max"
echo "3) Nemotron 30B (23GB) - Porta 8083 - NVIDIA Enterprise"
echo "4) Tutti e 3 (consigliato per switch rapido)"
echo "5) Ferma server"
echo "6) Uscita"
echo ""
read -p "Scelta [1-6]: " choice

case $choice in
    1)
        echo ""
        echo "🔄 Avvio Qwen 32B su porta 8081..."
        pkill -f "llama-server.*port 8081" 2>/dev/null
        sleep 2
        echo "   Caricamento modello 19GB (può richiedere 1-2 minuti)..."
        $LLAMA_CPP/llama-server -m "$MODELS_DIR/Qwen2.5-32B-Instruct-Q4_K_M.gguf" \
            --port 8081 --threads 8 -ngl 9999 --chat-template chatml --timeout 300 --ctx-size 8192 > /tmp/llama-qwen.log 2>&1 &
        echo "   Attesa caricamento..."
        for i in {1..300}; do
            curl -s http://127.0.0.1:8081/health > /dev/null 2>&1 && echo "" && echo "=========================================" && echo "✅ Qwen 32B pronto!" && echo "=========================================" && exit 0
            sleep 1
            [ $((i % 30)) -eq 0 ] && echo "   ...caricamento $i s"
        done
        echo "❌ Timeout"
        ;;
    2)
        echo ""
        echo "🔄 Avvio Xortron su porta 8082..."
        pkill -f "llama-server.*port 8082" 2>/dev/null
        sleep 2
        echo "   Caricamento modello 24GB (può richiedere 2-3 minuti)..."
        $LLAMA_CPP/llama-server -m "$MODELS_DIR/Xortron_GGUF_Q8.gguf" \
            --port 8082 --threads 8 -ngl 9999 --chat-template llama3 --timeout 600 --ctx-size 8192 > /tmp/llama-xortron.log 2>&1 &
        echo "   Attesa caricamento..."
        for i in {1..600}; do
            curl -s http://127.0.0.1:8082/health > /dev/null 2>&1 && echo "" && echo "=========================================" && echo "✅ Xortron pronto!" && echo "=========================================" && exit 0
            sleep 1
            [ $((i % 30)) -eq 0 ] && echo "   ...caricamento $i s"
        done
        echo "❌ Timeout"
        ;;
    3)
        echo ""
        echo "🔄 Avvio Nemotron 30B su porta 8083..."
        pkill -f "llama-server.*port 8083" 2>/dev/null
        sleep 2
        echo "   Caricamento modello 23GB (può richiedere 2-3 minuti)..."
        $LLAMA_CPP/llama-server -m "$NEMOTRON_PATH" \
            --port 8083 --threads 8 -ngl 9999 --chat-template llama3 --timeout 600 --ctx-size 8192 > /tmp/llama-nemotron.log 2>&1 &
        echo "   Attesa caricamento..."
        for i in {1..600}; do
            curl -s http://127.0.0.1:8083/health > /dev/null 2>&1 && echo "" && echo "=========================================" && echo "✅ Nemotron 30B pronto!" && echo "=========================================" && exit 0
            sleep 1
            [ $((i % 60)) -eq 0 ] && echo "   ...caricamento $((i/60)) min"
        done
        echo "❌ Timeout"
        ;;
    4)
        echo ""
        echo "🔄 Avvio tutti e 3 i modelli..."
        # Ferma esistenti
        pkill -f llama-server 2>/dev/null
        sleep 2
        
        # Avvia Qwen 32B
        echo "   Avvio Qwen 32B (porta 8081) - 19GB..."
        $LLAMA_CPP/llama-server -m "$MODELS_DIR/Qwen2.5-32B-Instruct-Q4_K_M.gguf" \
            --port 8081 --threads 8 -ngl 9999 --chat-template chatml --timeout 300 --ctx-size 8192 > /tmp/llama-qwen.log 2>&1 &
        
        # Avvia Xortron
        echo "   Avvio Xortron (porta 8082) - 24GB..."
        $LLAMA_CPP/llama-server -m "$MODELS_DIR/Xortron_GGUF_Q8.gguf" \
            --port 8082 --threads 8 -ngl 9999 --chat-template llama3 --timeout 600 --ctx-size 8192 > /tmp/llama-xortron.log 2>&1 &
        
        # Avvia Nemotron
        echo "   Avvio Nemotron 30B (porta 8083) - 23GB..."
        $LLAMA_CPP/llama-server -m "$NEMOTRON_PATH" \
            --port 8083 --threads 8 -ngl 9999 --chat-template llama3 --timeout 600 --ctx-size 8192 > /tmp/llama-nemotron.log 2>&1 &
        
        echo ""
        echo "   Attesa caricamento (5-8 minuti totali)..."
        qwen_ready=0
        xortron_ready=0
        nemotron_ready=0
        for i in {1..900}; do
            [ $qwen_ready -eq 0 ] && curl -s http://127.0.0.1:8081/health > /dev/null 2>&1 && qwen_ready=1 && echo "   ✅ Qwen 32B pronto!"
            [ $xortron_ready -eq 0 ] && curl -s http://127.0.0.1:8082/health > /dev/null 2>&1 && xortron_ready=1 && echo "   ✅ Xortron pronto!"
            [ $nemotron_ready -eq 0 ] && curl -s http://127.0.0.1:8083/health > /dev/null 2>&1 && nemotron_ready=1 && echo "   ✅ Nemotron 30B pronto!"
            [ $qwen_ready -eq 1 ] && [ $xortron_ready -eq 1 ] && [ $nemotron_ready -eq 1 ] && echo "" && echo "=========================================" && echo "  ✅ TUTTI I MODELLI PRONTI!" && echo "=========================================" && exit 0
            sleep 1
            [ $((i % 60)) -eq 0 ] && echo "   ...caricamento $((i/60)) min"
        done
        echo "❌ Timeout"
        ;;
    5)
        echo "🛑 Arresto server..."
        pkill -f llama-server
        echo "✅ Server fermati"
        ;;
    6)
        echo "Uscita"
        exit 0
        ;;
    *)
        echo "Scelta non valida"
        exit 1
        ;;
esac
