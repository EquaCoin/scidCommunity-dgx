#!/usr/bin/env tclsh
### scid_ai_interface.tcl
### Interfaccia Tcl per il Bridge AI di Scid
### 
### Questo script viene chiamato da Scid per analizzare posizioni/partite
### con AI (Stockfish + LLM).
###
### Uso da Scid:
###   exec tclsh /path/to/scid_ai_interface.tcl analyze_game $::currentGamePgn

set SCRIPT_DIR [file dirname [info script]]
set PYTHON_ENV "/home/aintel/scid-ai-env/bin/python"
set BRIDGE_SCRIPT [file join $SCRIPT_DIR "scid_ai_bridge.py"]

# Verifica che l'ambiente Python esista
if {![file exists $PYTHON_ENV]} {
    puts stderr "Errore: Ambiente Python non trovato: $PYTHON_ENV"
    puts stderr "Esegui prima: python3 -m venv /home/aintel/scid-ai-env"
    exit 1
}

# Funzione per analizzare una partita
cmd_analyze_game {pgnFile} {
    if {![file exists $pgnFile]} {
        puts stderr "Errore: File PGN non trovato: $pgnFile"
        exit 1
    }
    
    set outputFile "${pgnFile}.analysis.txt"
    
    puts "Analisi partita: $pgnFile"
    puts "Output: $outputFile"
    
    # Chiama Python per l'analisi
    set cmd [list $PYTHON_ENV $BRIDGE_SCRIPT analyze $pgnFile $outputFile]
    
    if {[catch {exec {*}$cmd} result]} {
        puts stderr "Errore durante l'analisi: $result"
        exit 1
    }
    
    puts "Analisi completata!"
    puts "Risultato salvato in: $outputFile"
}

# Funzione per analizzare una posizione FEN
cmd_analyze_fen {fen {depth 20}} {
    puts "Analisi FEN: $fen"
    puts "Profondità: $depth"
    
    set cmd [list $PYTHON_ENV $BRIDGE_SCRIPT fen $fen $depth]
    
    if {[catch {exec {*}$cmd} result]} {
        puts stderr "Errore: $result"
        exit 1
    }
    
    puts $result
}

# Main
if {$argc < 1} {
    puts "Uso: $argv0 <comando> [args...]"
    puts ""
    puts "Comandi:"
    puts "  analyze_game <pgn_file>  - Analizza una partita PGN"
    puts "  fen <fen_string> [depth] - Analizza una posizione FEN"
    puts ""
    exit 0
}

set command [lindex $argv 0]

switch -- $command {
    "analyze_game" {
        if {$argc < 2} {
            puts stderr "Errore: Specifica il file PGN"
            exit 1
        }
        cmd_analyze_game [lindex $argv 1]
    }
    "fen" {
        if {$argc < 2} {
            puts stderr "Errore: Specifica la FEN"
            exit 1
        }
        cmd_analyze_fen [lindex $argv 1] [lindex $argv 2]
    }
    default {
        puts stderr "Comando sconosciuto: $command"
        exit 1
    }
}
