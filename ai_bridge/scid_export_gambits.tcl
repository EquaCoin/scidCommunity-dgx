#!/usr/bin/env tclsh
### scid_export_gambits.tcl
### Script per Scid che esporta i dati dei gambetti
### 
### Uso da Scid:
###   source /path/to/scid_export_gambits.tcl
###
### Oppure da terminale:
###   scidCommunity -tcl < scid_export_gambits.tcl

set OUTPUT_DIR "/home/aintel/scidCommunity-dgx/ai_bridge/book_output"
file mkdir $OUTPUT_DIR

# Lista gambetti con posizioni ECO
set GAMBITS {
    {
        key "kings_gambit"
        name "Gambetto di Re"
        eco "C30-C39"
        moves "1.e4 e5 2.f4"
    }
    {
        key "evans_gambit"
        name "Gambetto Evans"
        eco "C51-C52"
        moves "1.e4 e5 2.Nf3 Nc6 3.Bc4 Bc5 4.b4"
    }
    {
        key "queens_gambit"
        name "Gambetto di Donna"
        eco "D06-D69"
        moves "1.d4 d5 2.c4"
    }
    {
        key "albin_counter"
        name "Controgambetto Albin"
        eco "D08-D09"
        moves "1.d4 d5 2.c4 e5"
    }
    {
        key "latvian_gambit"
        name "Gambetto Lettone"
        eco "C40"
        moves "1.e4 e5 2.Nf3 f5"
    }
    {
        key "budapest_gambit"
        name "Gambetto Budapest"
        eco "A51-A52"
        moves "1.d4 Nf6 2.c4 e5"
    }
    {
        key "benko_gambit"
        name "Gambetto Benko"
        eco "A57-A59"
        moves "1.d4 Nf6 2.c4 c5 3.d5 b5"
    }
    {
        key "england_gambit"
        name "Gambetto Englund"
        eco "A40"
        moves "1.d4 e5"
    }
    {
        key "wilkes_barre"
        name "Gambetto Wilkes-Barre"
        eco "C57"
        moves "1.e4 e5 2.Nf3 Nc6 3.Bc4 Nf6 4.Ng5 Bc5"
    }
}

# Procedura per ottenere statistiche da Scid
proc getGambitStats {moves} {
    global errorInfo
    
    set stats [dict create]
    
    # Salva stato corrente
    set oldGame [sc_game number]
    
    # Cerca partite con questa sequenza
    if {[catch {
        # Tenta di impostare la posizione
        sc_move add $moves
        
        # Ottieni statistiche dalla posizione corrente
        set filterCount [sc_filter count]
        set baseCount [sc_base numGames]
        
        dict set stats filterCount $filterCount
        dict set stats baseCount $baseCount
        
        # Tenta di ottenere risultati
        set results [sc_pos stats]
        dict set stats results $results
        
    } err]} {
        puts "Warning: Impossibile analizzare '$moves': $err"
        dict set stats error $err
    }
    
    # Ripristina
    if {$oldGame > 0} {
        sc_game load $oldGame
    }
    
    return $stats
}

# Procedura principale
proc exportAllGambits {} {
    global GAMBITS OUTPUT_DIR
    
    set outputFile [file join $OUTPUT_DIR "gambit_statistics.txt"]
    set fh [open $outputFile w]
    
    puts $fh "=== STATISTICHE GAMBITTI - Scid Export ==="
    puts $fh "Generato: [clock format [clock seconds]]"
    puts $fh "Database: [sc_base filename]"
    puts $fh ""
    
    foreach gambit $GAMBITS {
        set key [dict get $gambit key]
        set name [dict get $gambit name]
        set eco [dict get $gambit eco]
        set moves [dict get $gambit moves]
        
        puts "Analizzando: $name..."
        
        puts $fh "--- $name ---"
        puts $fh "ECO: $eco"
        puts $fh "Mosse: $moves"
        
        # Ottieni statistiche
        set stats [getGambitStats $moves]
        
        dict with stats {
            if {[info exists filterCount]} {
                puts $fh "Partite in database: $filterCount"
            }
            if {[info exists results]} {
                puts $fh "Risultati: $results"
            }
            if {[info exists error]} {
                puts $fh "Errore: $error"
            }
        }
        
        puts $fh ""
    }
    
    close $fh
    
    puts ""
    puts "Statistiche salvate in: $outputFile"
    puts ""
    puts "Per generare il libro completo:"
    puts "  cd /home/aintel/scidCommunity-dgx/ai_bridge"
    puts "  ./create_gambit_book.sh"
}

# Esegui se non è caricato come libreria
if {[info exists argv0] && [file tail $argv0] eq "scid_export_gambits.tcl"} {
    # Verifica che Scid sia in esecuzione
    if {[catch {sc_base numGames} result]} {
        puts stderr "Errore: Questo script deve essere eseguito da Scid"
        puts stderr "Uso: source [info script]"
        exit 1
    }
    
    puts "=========================================="
    puts "Export Statistiche Gambetti da Scid"
    puts "=========================================="
    puts ""
    
    exportAllGambits
}
