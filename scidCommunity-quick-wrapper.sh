#!/bin/bash
# Wrapper per avviare ScidCommunity Quick con ambiente corretto

# Inizializza conda
if [ -f "/home/aintel/miniforge3/etc/profile.d/conda.sh" ]; then
    . "/home/aintel/miniforge3/etc/profile.d/conda.sh"
else
    export PATH="/home/aintel/miniforge3/bin:$PATH"
fi

# Assicurati che DISPLAY sia settato
export DISPLAY=${DISPLAY:-:1}

# Vai nella cartella corretta
cd /home/aintel/scidCommunity-dgx

# Esegui il quick launcher
exec ./scidCommunity-quick.sh
