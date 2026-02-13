#!/bin/bash
# Setup Swarm Agents per DGX SPARK
# Avvia tutti i server llama per gli agenti dello swarm

set -e

MODEL_DIR="/home/aintel/models"
LLAMA_SERVER="/home/aintel/llama.cpp/build/bin/llama-server"

echo "═══════════════════════════════════════════════════════════════════════"
echo "🐝 SWARM AGENTS - Setup Server"
echo "═══════════════════════════════════════════════════════════════════════"
echo ""

# Verifica modelli
declare -A MODELS
MODELS["8084"]="Qwen2.5-3B-Instruct-Q4_K_M.gguf:Orchestratore"
MODELS["8085"]="Nemotron-Mini-4B-Instruct-Q4_K_M.gguf:Researcher"
MODELS["8086"]="codellama-7b-instruct.Q4_K_M.gguf:Coder"
MODELS["8087"]="Qwen2.5-7B-Instruct-Q4_K_M.gguf:Writer"

echo "📋 Verifica modelli..."
for port in "${!MODELS[@]}"; do
    IFS=':' read -r model name <<< "${MODELS[$port]}"
    path="$MODEL_DIR/$model"
    if [ -f "$path" ]; then
        size=$(du -h "$path" | cut -f1)
        echo "  ✅ Porta $port ($name): $model ($size)"
    else
        echo "  ⏳ Porta $port ($name): $model - DOWNLOAD IN CORSO"
    fi
done

echo ""
echo "═══════════════════════════════════════════════════════════════════════"
echo ""

# Funzione per avviare server
start_server() {
    local port=$1
    local model=$2
    local name=$3
    local chat_template=$4
    
    local model_path="$MODEL_DIR/$model"
    
    # Verifica se già attivo
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "  Porta $port ($name): già attivo ✅"
        return 0
    fi
    
    # Verifica modello esista
    if [ ! -f "$model_path" ]; then
        echo "  Porta $port ($name): ❌ Modello non trovato ($model)"
        return 1
    fi
    
    echo "  Avvio $name sulla porta $port..."
    
    nohup "$LLAMA_SERVER" \
        -m "$model_path" \
        --port $port \
        --threads 4 \
        -ngl 9999 \
        --chat-template "$chat_template" \
        --timeout 300 \
        --ctx-size 4096 \
        > /tmp/llama-server-swarm-$port.log 2>&1 &
    
    sleep 3
    
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "    ✅ $name ATTIVO sulla porta $port"
        return 0
    else
        echo "    ❌ Errore avvio $name"
        return 1
    fi
}

echo "🚀 Avvio server Swarm Agents..."
echo ""

# Avvia ogni agente
start_server "8084" "Qwen2.5-3B-Instruct-Q4_K_M.gguf" "Orchestratore" "chatml"
start_server "8085" "Nemotron-Mini-4B-Instruct-Q4_K_M.gguf" "Researcher" "llama3"
start_server "8086" "codellama-7b-instruct.Q4_K_M.gguf" "Coder" "llama3"
# start_server "8087" "Qwen2.5-7B-Instruct-Q4_K_M.gguf" "Writer" "chatml"

echo ""
echo "═══════════════════════════════════════════════════════════════════════"
echo ""
echo "📊 Stato Swarm:"
echo ""
for port in 8084 8085 8086; do
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "  Porta $port: ✅ ATTIVO"
    else
        echo "  Porta $port: ❌ NON ATTIVO"
    fi
done

echo ""
echo "═══════════════════════════════════════════════════════════════════════"
echo ""
echo "🎯 Swarm Agents pronto quando tutti i modelli sono scaricati!"
echo ""
echo "Per avviare manualmente un agente:"
echo "  ./swarm_setup.sh"
echo ""
