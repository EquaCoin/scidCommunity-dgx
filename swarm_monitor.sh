#!/bin/bash
# Monitoraggio automatico download Swarm Agents
# Avvia i server quando i modelli sono pronti

MODEL_DIR="/home/aintel/models"
LOG_FILE="/tmp/swarm_monitor.log"

echo "[$(date)] Avvio monitoraggio Swarm Agents..." >> "$LOG_FILE"

# Definisci soglie (in bytes) per ogni modello
# Qwen 3B: ~1.8GB, Nemotron 4B: ~2.3GB, CodeLlama 7B: ~4.1GB
declare -A THRESHOLDS
THRESHOLDS["Qwen2.5-3B-Instruct-Q4_K_M.gguf"]=1800000000
THRESHOLDS["Nemotron-Mini-4B-Instruct-Q4_K_M.gguf"]=2300000000
THRESHOLDS["codellama-7b-instruct.Q4_K_M.gguf"]=4100000000

declare -A PORTS
PORTS["Qwen2.5-3B-Instruct-Q4_K_M.gguf"]=8084
PORTS["Nemotron-Mini-4B-Instruct-Q4_K_M.gguf"]=8085
PORTS["codellama-7b-instruct.Q4_K_M.gguf"]=8086

declare -A NAMES
NAMES["Qwen2.5-3B-Instruct-Q4_K_M.gguf"]="Orchestratore"
NAMES["Nemotron-Mini-4B-Instruct-Q4_K_M.gguf"]="Researcher"
NAMES["codellama-7b-instruct.Q4_K_M.gguf"]="Coder"

# Funzione per verificare se server è attivo
is_running() {
    local port=$1
    lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1
}

# Funzione per avviare server
start_server() {
    local model=$1
    local port=$2
    local name=$3
    
    local model_path="$MODEL_DIR/$model"
    local LLAMA_SERVER="/home/aintel/llama.cpp/build/bin/llama-server"
    
    echo "[$(date)] Avvio $name (porta $port)..." >> "$LOG_FILE"
    
    nohup "$LLAMA_SERVER" \
        -m "$model_path" \
        --port $port \
        --threads 4 \
        -ngl 9999 \
        --chat-template "llama3" \
        --timeout 300 \
        --ctx-size 4096 \
        > /tmp/llama-server-swarm-$port.log 2>&1 &
    
    sleep 5
    
    if is_running $port; then
        echo "[$(date)] ✅ $name ATTIVO sulla porta $port" >> "$LOG_FILE"
    else
        echo "[$(date)] ❌ Errore avvio $name" >> "$LOG_FILE"
    fi
}

# Loop di monitoraggio
while true; do
    for model in "${!THRESHOLDS[@]}"; do
        port=${PORTS[$model]}
        name=${NAMES[$model]}
        threshold=${THRESHOLDS[$model]}
        path="$MODEL_DIR/$model"
        
        # Verifica se server già attivo
        if is_running $port; then
            continue
        fi
        
        # Verifica se modello completato
        if [ -f "$path" ]; then
            size=$(stat -c%s "$path" 2>/dev/null || echo 0)
            if [ "$size" -ge "$threshold" ]; then
                echo "[$(date)] Modello $model completato (${size} bytes). Avvio server..." >> "$LOG_FILE"
                start_server "$model" "$port" "$name"
            fi
        fi
    done
    
    # Verifica se tutti i server sono attivi
    all_running=true
    for port in 8084 8085 8086; do
        if ! is_running $port; then
            all_running=false
            break
        fi
    done
    
    if $all_running; then
        echo "[$(date)] 🎉 Tutti gli agenti Swarm sono attivi!" >> "$LOG_FILE"
        echo "🎉 SWARM AGENTS PRONTO!" > /tmp/swarm_ready.flag
        exit 0
    fi
    
    sleep 30
done
