#!/usr/bin/env python3
"""
Scid-AI Bridge - Integrazione AI con Scid Community per DGX SPARK

Questo modulo fornisce funzionalità AI per l'analisi di partite scacchistiche
esportate da Scid. Utilizza LLM locali (via llama.cpp) e motori scacchistici
per analisi avanzate.

Requisiti:
    - PyTorch (CPU/GPU)
    - transformers
    - chess (python-chess)
    - pandas
    
Autore: AI Assistant
Data: 2026-02-06
"""

import os
import sys
import json
import subprocess
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import chess
import chess.pgn
import chess.engine

# Importa LLM commentary se disponibile
try:
    from llm_commentary import LLMCommentaryGenerator, generate_llm_commentary
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False


class ScidAIBridge:
    """
    Bridge tra Scid e modelli AI per analisi scacchistica.
    """
    
    def __init__(self, 
                 stockfish_path: str = "/home/aintel/Stockfish-sf_18/src/stockfish",
                 llm_model_path: Optional[str] = None):
        """
        Inizializza il bridge AI.
        
        Args:
            stockfish_path: Percorso all'eseguibile Stockfish
            llm_model_path: Percorso al modello LLM (gguf per llama.cpp)
        """
        self.stockfish_path = stockfish_path
        self.llm_model_path = llm_model_path
        self.engine = None
        self._init_stockfish()
        
    def _init_stockfish(self):
        """Inizializza il motore Stockfish."""
        if os.path.exists(self.stockfish_path):
            try:
                self.engine = chess.engine.SimpleEngine.popen_uci(self.stockfish_path)
                print(f"✓ Stockfish inizializzato: {self.stockfish_path}")
            except Exception as e:
                print(f"✗ Errore Stockfish: {e}")
                self.engine = None
        else:
            print(f"✗ Stockfish non trovato: {self.stockfish_path}")
            
    def analyze_position(self, fen: str, depth: int = 34) -> Dict:
        """
        Analizza una posizione FEN con Stockfish.
        
        Args:
            fen: Posizione in notazione FEN
            depth: Profondità analisi
            
        Returns:
            Dizionario con valutazione, linea principale, etc.
        """
        if not self.engine:
            return {"error": "Motore non disponibile"}
            
        try:
            board = chess.Board(fen)
            result = self.engine.analyse(board, chess.engine.Limit(depth=depth))
            
            score = result["score"].white()
            if score.is_mate():
                score_str = f"M{score.mate()}"
            else:
                score_str = f"{score.score() / 100:.2f}"
                
            pv = result.get("pv", [])
            pv_san = []
            temp_board = board.copy()
            for move in pv[:5]:  # Prime 5 mosse della linea principale
                try:
                    san = temp_board.san(move)
                    pv_san.append(san)
                    temp_board.push(move)
                except:
                    break
                    
            return {
                "fen": fen,
                "score": score_str,
                "score_cp": score.score(),
                "is_mate": score.is_mate(),
                "mate_in": score.mate() if score.is_mate() else None,
                "pv": " ".join(pv_san),
                "depth": depth
            }
        except Exception as e:
            return {"error": str(e), "fen": fen}
            
    def analyze_game(self, pgn_path: str, max_positions: int = 10) -> List[Dict]:
        """
        Analizza una partita PGN e restituisce le posizioni critiche.
        
        Args:
            pgn_path: Percorso al file PGN
            max_positions: Numero massimo di posizioni da analizzare
            
        Returns:
            Lista di dizionari con analisi per ogni posizione
        """
        results = []
        
        try:
            with open(pgn_path, 'r', encoding='utf-8') as f:
                game = chess.pgn.read_game(f)
                
            if not game:
                return [{"error": "Impossibile leggere la partita"}]
                
            board = game.board()
            move_number = 0
            
            # Analizza posizioni ogni N mosse + posizione finale
            for move in game.mainline_moves():
                board.push(move)
                move_number += 1
                
                # Analizza ogni 5 mosse + ultima mossa
                if move_number % 5 == 0 or move_number == 1:
                    analysis = self.analyze_position(board.fen())
                    analysis["move_number"] = move_number
                    analysis["last_move"] = board.peek().uci() if board.move_stack else None
                    results.append(analysis)
                    
                if len(results) >= max_positions:
                    break
                    
            return results
            
        except Exception as e:
            return [{"error": str(e)}]
            
    def generate_commentary(self, position_analysis: Dict) -> str:
        """
        Genera un commento naturale per una posizione analizzata.
        Usa euristiche se LLM non è disponibile.
        
        Args:
            position_analysis: Risultato di analyze_position
            
        Returns:
            Commento testuale sulla posizione
        """
        score = position_analysis.get("score", "0.00")
        is_mate = position_analysis.get("is_mate", False)
        mate_in = position_analysis.get("mate_in")
        pv = position_analysis.get("pv", "")
        
        # Commento base senza LLM (fallback)
        if is_mate:
            if mate_in and mate_in > 0:
                return f"Bianco ha matto in {mate_in}!"
            elif mate_in and mate_in < 0:
                return f"Nero ha matto in {abs(mate_in)}!"
        
        try:
            score_val = float(score)
            if score_val > 2.0:
                return f"Bianco ha un vantaggio significativo (+{score_val:.2f}). Linea consigliata: {pv}"
            elif score_val > 0.5:
                return f"Bianco è leggermente meglio (+{score_val:.2f}). Continuazione: {pv}"
            elif score_val < -2.0:
                return f"Nero ha un vantaggio significativo ({score_val:.2f}). Linea consigliata: {pv}"
            elif score_val < -0.5:
                return f"Nero è leggermente meglio ({score_val:.2f}). Continuazione: {pv}"
            else:
                return f"Posizione bilanciata ({score_val:.2f}). {pv}"
        except:
            return f"Valutazione: {score}. Linea: {pv}"
            
    def export_analysis_to_scid_format(self, analysis_results: List[Dict], 
                                        output_path: str):
        """
        Esporta l'analisi in un formato che Scid può importare
        (annotazioni testuali).
        
        Args:
            analysis_results: Lista di analisi
            output_path: Percorso file output
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("=== ANALISI AI - Scid Bridge ===\n\n")
            
            for i, analysis in enumerate(analysis_results, 1):
                if "error" in analysis:
                    continue
                    
                f.write(f"Mossa {analysis.get('move_number', i)}:\n")
                f.write(f"  FEN: {analysis['fen']}\n")
                f.write(f"  Valutazione: {analysis['score']}\n")
                f.write(f"  Linea principale: {analysis['pv']}\n")
                f.write(f"  Commento: {self.generate_commentary(analysis)}\n")
                f.write("\n")
                
    def close(self):
        """Chiude il motore Stockfish."""
        if self.engine:
            self.engine.quit()
            

def analyze_position_features(fen: str) -> Dict:
    """
    Analizza le caratteristiche specifiche della posizione.
    
    Args:
        fen: Posizione FEN
        
    Returns:
        Dizionario con caratteristiche della posizione
    """
    try:
        board = chess.Board(fen)
        features = {
            "phase": "apertura" if board.fullmove_number <= 10 else "medio gioco" if board.fullmove_number <= 40 else "finale",
            "material": _analyze_material(board),
            "pawn_structure": _analyze_pawn_structure(board),
            "king_safety": _analyze_king_safety(board),
            "center_control": _analyze_center_control(board),
            "piece_activity": _analyze_piece_activity(board),
            "open_files": _analyze_open_files(board),
            "space": _analyze_space(board),
        }
        return features
    except Exception as e:
        return {"error": str(e)}


def _analyze_material(board: chess.Board) -> Dict:
    """Analizza il materiale sulla scacchiera."""
    piece_values = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, 
                   chess.ROOK: 5, chess.QUEEN: 9}
    
    white_material = 0
    black_material = 0
    
    for piece_type in piece_values:
        white_count = len(board.pieces(piece_type, chess.WHITE))
        black_count = len(board.pieces(piece_type, chess.BLACK))
        white_material += white_count * piece_values[piece_type]
        black_material += black_count * piece_values[piece_type]
    
    return {
        "white": white_material,
        "black": black_material,
        "balance": white_material - black_material
    }


def _analyze_pawn_structure(board: chess.Board) -> Dict:
    """Analizza la struttura pedonale."""
    white_pawns = board.pieces(chess.PAWN, chess.WHITE)
    black_pawns = board.pieces(chess.PAWN, chess.BLACK)
    
    issues = []
    strengths = []
    
    # Pedoni isolati
    for square in white_pawns:
        file = chess.square_file(square)
        adjacent_files = [f for f in [file-1, file+1] if 0 <= f <= 7]
        has_adjacent = any(
            chess.square(f, chess.square_rank(s)) in white_pawns 
            for f in adjacent_files for s in white_pawns
        )
        if not has_adjacent and adjacent_files:
            issues.append("Pedone isolato bianco")
            break
    
    for square in black_pawns:
        file = chess.square_file(square)
        adjacent_files = [f for f in [file-1, file+1] if 0 <= f <= 7]
        has_adjacent = any(
            chess.square(f, chess.square_rank(s)) in black_pawns 
            for f in adjacent_files for s in black_pawns
        )
        if not has_adjacent and adjacent_files:
            issues.append("Pedone isolato nero")
            break
    
    # Pedoni doppiati
    for file in range(8):
        white_count = sum(1 for s in white_pawns if chess.square_file(s) == file)
        black_count = sum(1 for s in black_pawns if chess.square_file(s) == file)
        if white_count > 1:
            issues.append(f"Pedoni doppiati bianchi in colonna {chr(97+file)}")
        if black_count > 1:
            issues.append(f"Pedoni doppiati neri in colonna {chr(97+file)}")
    
    # Catena pedonale
    if len(white_pawns) >= 3 and _has_pawn_chain(board, chess.WHITE):
        strengths.append("Catena pedonale bianca solida")
    if len(black_pawns) >= 3 and _has_pawn_chain(board, chess.BLACK):
        strengths.append("Catena pedonale nera solida")
    
    return {
        "white_count": len(white_pawns),
        "black_count": len(black_pawns),
        "issues": issues,
        "strengths": strengths
    }


def _has_pawn_chain(board: chess.Board, color: chess.Color) -> bool:
    """Verifica se c'è una catena pedonale."""
    pawns = board.pieces(chess.PAWN, color)
    for square in pawns:
        # Controlla se un pedone difende/protegge un altro
        if color == chess.WHITE:
            defenders = [square - 9, square - 7]  # Case dietro diagonalmente
        else:
            defenders = [square + 9, square + 7]  # Case davanti diagonalmente
        
        for d in defenders:
            if 0 <= d <= 63 and d in pawns:
                return True
    return False


def _analyze_king_safety(board: chess.Board) -> Dict:
    """Analizza la sicurezza dei re."""
    white_king = board.king(chess.WHITE)
    black_king = board.king(chess.BLACK)
    
    white_safety = _calculate_king_safety(board, chess.WHITE, white_king)
    black_safety = _calculate_king_safety(board, chess.BLACK, black_king)
    
    return {
        "white": white_safety,
        "black": black_safety
    }


def _calculate_king_safety(board: chess.Board, color: chess.Color, king_square) -> str:
    """Calcola la sicurezza del re."""
    if king_square is None:
        return "N/A"
    
    # Controlla se arroccato
    castled = _is_castled(board, color, king_square)
    
    # Controlla pedoni scudo
    shield = _has_pawn_shield(board, color, king_square)
    
    # Controlla attacco
    attackers = len(board.attackers(not color, king_square))
    
    if castled and shield and attackers == 0:
        return "Molto sicuro"
    elif castled or shield:
        return "Sicuro"
    elif attackers > 0:
        return "Sotto attacco!"
    else:
        return "Esposto"


def _is_castled(board: chess.Board, color: chess.Color, king_square) -> bool:
    """Verifica se il re è arroccato."""
    # Re bianco arroccato: g1 (corto) o c1 (lungo)
    # Re nero arroccato: g8 (corto) o c8 (lungo)
    castled_squares = {chess.G1, chess.C1} if color == chess.WHITE else {chess.G8, chess.C8}
    return king_square in castled_squares


def _has_pawn_shield(board: chess.Board, color: chess.Color, king_square) -> bool:
    """Verifica se il re ha uno scudo di pedoni."""
    rank = chess.square_rank(king_square)
    file = chess.square_file(king_square)
    
    # Per re bianco, pedoni dovrebbero essere in rank+1 e rank+2
    # Per re nero, pedoni dovrebbero essere in rank-1 e rank-2
    pawn_ranks = [rank + 1, rank + 2] if color == chess.WHITE else [rank - 1, rank - 2]
    pawn_files = [f for f in [file-1, file, file+1] if 0 <= f <= 7]
    
    shield_pawns = 0
    pawns = board.pieces(chess.PAWN, color)
    
    for pr in pawn_ranks:
        if not (0 <= pr <= 7):
            continue
        for pf in pawn_files:
            sq = chess.square(pf, pr)
            if sq in pawns:
                shield_pawns += 1
    
    return shield_pawns >= 2


def _analyze_center_control(board: chess.Board) -> Dict:
    """Analizza il controllo del centro."""
    center_squares = [chess.E4, chess.D4, chess.E5, chess.D5]
    extended_center = [chess.C3, chess.C4, chess.C5, chess.C6,
                      chess.D3, chess.D6, chess.E3, chess.E6,
                      chess.F3, chess.F4, chess.F5, chess.F6]
    
    white_center = sum(1 for sq in center_squares if board.is_attacked_by(chess.WHITE, sq))
    black_center = sum(1 for sq in center_squares if board.is_attacked_by(chess.BLACK, sq))
    
    white_extended = sum(1 for sq in extended_center if board.is_attacked_by(chess.WHITE, sq))
    black_extended = sum(1 for sq in extended_center if board.is_attacked_by(chess.BLACK, sq))
    
    if white_center > black_center + 1:
        control = "Bianco domina il centro"
    elif black_center > white_center + 1:
        control = "Nero domina il centro"
    elif white_center > black_center:
        control = "Bianco ha leggero controllo del centro"
    elif black_center > white_center:
        control = "Nero ha leggero controllo del centro"
    else:
        control = "Centro bilanciato"
    
    return {
        "center_white": white_center,
        "center_black": black_center,
        "control": control
    }


def _analyze_piece_activity(board: chess.Board) -> Dict:
    """Analizza l'attività dei pezzi."""
    white_mobility = sum(len(board.attacks(sq)) for sq in board.pieces(chess.KNIGHT, chess.WHITE))
    white_mobility += sum(len(board.attacks(sq)) for sq in board.pieces(chess.BISHOP, chess.WHITE))
    
    black_mobility = sum(len(board.attacks(sq)) for sq in board.pieces(chess.KNIGHT, chess.BLACK))
    black_mobility += sum(len(board.attacks(sq)) for sq in board.pieces(chess.BISHOP, chess.BLACK))
    
    # Pezzi sviluppati (non in prima/ultima fila)
    white_developed = sum(1 for sq in board.pieces(chess.KNIGHT, chess.WHITE) if chess.square_rank(sq) > 1)
    white_developed += sum(1 for sq in board.pieces(chess.BISHOP, chess.WHITE) if chess.square_rank(sq) > 1)
    
    black_developed = sum(1 for sq in board.pieces(chess.KNIGHT, chess.BLACK) if chess.square_rank(sq) < 6)
    black_developed += sum(1 for sq in board.pieces(chess.BISHOP, chess.BLACK) if chess.square_rank(sq) < 6)
    
    return {
        "mobility_white": white_mobility,
        "mobility_black": black_mobility,
        "developed_white": white_developed,
        "developed_black": black_developed
    }


def _analyze_open_files(board: chess.Board) -> Dict:
    """Analizza le colonne aperte e semiaperte."""
    open_files = []
    semi_open_white = []
    semi_open_black = []
    
    for file in range(8):
        white_pawns = sum(1 for rank in range(8) 
                         if board.piece_at(chess.square(file, rank)) == chess.Piece(chess.PAWN, chess.WHITE))
        black_pawns = sum(1 for rank in range(8) 
                         if board.piece_at(chess.square(file, rank)) == chess.Piece(chess.PAWN, chess.BLACK))
        
        if white_pawns == 0 and black_pawns == 0:
            open_files.append(chr(97 + file))
        elif white_pawns == 0:
            semi_open_white.append(chr(97 + file))
        elif black_pawns == 0:
            semi_open_black.append(chr(97 + file))
    
    return {
        "open": open_files,
        "semi_open_white": semi_open_white,
        "semi_open_black": semi_open_black
    }


def _analyze_space(board: chess.Board) -> Dict:
    """Analizza il vantaggio di spazio."""
    white_space = sum(1 for sq in chess.SQUARES 
                     if chess.square_rank(sq) >= 4 and board.is_attacked_by(chess.WHITE, sq))
    black_space = sum(1 for sq in chess.SQUARES 
                     if chess.square_rank(sq) <= 3 and board.is_attacked_by(chess.BLACK, sq))
    
    if white_space > black_space + 5:
        advantage = "Bianco ha significativo vantaggio di spazio"
    elif black_space > white_space + 5:
        advantage = "Nero ha significativo vantaggio di spazio"
    elif white_space > black_space:
        advantage = "Bianco ha leggero vantaggio di spazio"
    elif black_space > white_space:
        advantage = "Nero ha leggero vantaggio di spazio"
    else:
        advantage = "Spazio bilanciato"
    
    return {
        "white": white_space,
        "black": black_space,
        "advantage": advantage
    }


def get_specific_strategy(result: Dict, features: Dict) -> str:
    """Genera strategie specifiche basate su caratteristiche posizione."""
    strategies = []
    
    # Strategie basate sulla fase
    phase = features.get("phase", "medio gioco")
    if phase == "apertura":
        strategies.append("→ Sviluppa i pezzi minori rapidamente")
        strategies.append("→ Controlla il centro con pedoni e pezzi")
        strategies.append("→ Arrocate presto per sicurezza del Re")
    elif phase == "finale":
        strategies.append("→ Attiva il Re (è un pezzo forte nei finali)")
        strategies.append("→ Crea pedoni passati e avanzali")
        strategies.append("→ Taglia il Re avversario con il tuo")
    
    # Strategie basate su struttura pedonale
    pawn = features.get("pawn_structure", {})
    for strength in pawn.get("strengths", []):
        if "catena" in strength.lower():
            strategies.append("→ Usa la catena pedonale come base per l'attacco")
    for issue in pawn.get("issues", []):
        if "isolato" in issue.lower():
            if "bianco" in issue.lower():
                strategies.append("→ Attacca il pedone isolato bianco")
            else:
                strategies.append("→ Attacca il pedone isolato nero")
        elif "doppiati" in issue.lower():
            strategies.append("→ Evita di creare altri pedoni deboli")
    
    # Strategie basate su colonne
    files = features.get("open_files", {})
    if files.get("open"):
        strategies.append(f"→ Usa le colonne aperte {','.join(files['open'])} con le Torri")
    if files.get("semi_open_white"):
        strategies.append(f"→ Attacca su colonne semiaperte: {','.join(files['semi_open_white'])}")
    if files.get("semi_open_black"):
        strategies.append(f"→ Bianco: usa colonne semiaperte: {','.join(files['semi_open_black'])}")
    
    # Strategie basate su spazio
    space = features.get("space", {})
    if "Bianco" in space.get("advantage", ""):
        strategies.append("→ Usa il vantaggio di spazio per limitare i pezzi neri")
    elif "Nero" in space.get("advantage", ""):
        strategies.append("→ Cerca controgiochi sul lato opposto")
    
    # Strategie basate su sicurezza re
    king = features.get("king_safety", {})
    white_king = king.get("white", "")
    black_king = king.get("black", "")
    
    if "attacco" in white_king.lower():
        strategies.append("→⚠️ PRIORITÀ: Difendi il Re bianco immediatamente!")
    elif "esposto" in white_king.lower():
        strategies.append("→ Cerca di arroccare o migliorare la sicurezza del Re")
    
    if "attacco" in black_king.lower():
        strategies.append("→⚠️ Attacca il Re nero, è vulnerabile!")
    elif "esposto" in black_king.lower():
        strategies.append("→ Considera un attacco al Re nero")
    
    # Se non ci sono strategie specifiche, dai consigli generali
    if not strategies:
        return get_strategic_advice(result)
    
    return "\n".join(strategies)


def get_strategic_advice(result: Dict) -> str:
    """Genera consigli strategici basati sulla valutazione."""
    score = result.get('score', '0.00')
    is_mate = result.get('is_mate', False)
    
    if is_mate:
        mate_in = result.get('mate_in', 0)
        if mate_in and mate_in > 0:
            return "MATTO IN ARRIVO! Cerca combinazioni decisive."
        else:
            return "ATTENZIONE! Difenditi dal matto."
    
    try:
        score_val = float(score)
        if score_val > 3.0:
            return "Vantaggio decisivo. Converti il vantaggio materiale o posizionale senza fretta."
        elif score_val > 1.5:
            return "Vantaggio significativo. Cerca di consolidare la posizione e prepara l'attacco."
        elif score_val > 0.7:
            return "Leggero vantaggio. Gioca con precisione per incrementare il vantaggio."
        elif score_val > -0.7:
            return "Posizione bilanciata. Cerca di creare problemi all'avversario."
        elif score_val > -1.5:
            return "Leggero svantaggio. Gioca solidamente, cerca scambi semplificatori."
        elif score_val > -3.0:
            return "Svantaggio significativo. Difenditi con attenzione, cerca controgiochi."
        else:
            return "Svantaggio decisivo. Cerca complicazioni o sacrifici per ribaltare."
    except:
        return "Analisi posizione in corso..."


def format_analysis_for_scid(result: Dict, features: Dict = None) -> str:
    """Formatta l'analisi per visualizzazione in Scid."""
    lines = []
    
    lines.append("═" * 60)
    lines.append("         🤖 ANALISI AI - DGX SPARK (Stockfish SF18)")
    lines.append("═" * 60)
    lines.append("")
    
    # Fase del gioco
    if features:
        phase = features.get("phase", "")
        phase_icon = {"apertura": "📖", "medio gioco": "⚔️", "finale": "🏁"}.get(phase, "♟️")
        lines.append(f"  {phase_icon} FASE: {phase.upper()}")
        lines.append("")
    
    # Valutazione
    score = result.get('score', '0.00')
    is_mate = result.get('is_mate', False)
    
    if is_mate:
        mate_in = result.get('mate_in', 0)
        if mate_in and mate_in > 0:
            lines.append(f"  ♚ VALUTAZIONE: Matto in {mate_in} per il Bianco")
            lines.append(f"  ★ Punteggio: +M{mate_in}")
        else:
            lines.append(f"  ♚ VALUTAZIONE: Matto in {abs(mate_in)} per il Nero")
            lines.append(f"  ★ Punteggio: -M{abs(mate_in)}")
    else:
        try:
            score_val = float(score)
            if score_val > 0:
                lines.append(f"  ♔ VALUTAZIONE: Vantaggio Bianco (+{score})")
            elif score_val < 0:
                lines.append(f"  ♚ VALUTAZIONE: Vantaggio Nero ({score})")
            else:
                lines.append(f"  ⚖ VALUTAZIONE: Posizione bilanciata ({score})")
            lines.append(f"  ★ Punteggio: {score} (in pedoni)")
        except:
            lines.append(f"  VALUTAZIONE: {score}")
    
    lines.append("")
    
    # Linea principale
    pv = result.get('pv', '')
    if pv:
        lines.append("─" * 60)
        lines.append("  📍 LINEA PRINCIPALE (Migliori mosse per entrambi):")
        lines.append("─" * 60)
        lines.append(f"  ➤ {pv}")
        lines.append("")
    
    # Caratteristiche posizione
    if features:
        lines.append("─" * 60)
        lines.append("  📊 CARATTERISTICHE DELLA POSIZIONE:")
        lines.append("─" * 60)
        
        # Materiale
        mat = features.get("material", {})
        if mat:
            balance = mat.get("balance", 0)
            if balance != 0:
                lines.append(f"  💰 Materiale: {'Bianco' if balance > 0 else 'Nero'} +{abs(balance)}")
        
        # Struttura pedonale
        pawn = features.get("pawn_structure", {})
        if pawn.get("strengths"):
            for s in pawn["strengths"]:
                lines.append(f"  ✓ {s}")
        if pawn.get("issues"):
            for i in pawn["issues"]:
                lines.append(f"  ⚠ {i}")
        
        # Centro
        center = features.get("center_control", {})
        if center:
            lines.append(f"  🎯 Centro: {center.get('control', 'N/A')}")
        
        # Colonne
        files = features.get("open_files", {})
        if files.get("open"):
            lines.append(f"  📂 Colonne aperte: {', '.join(files['open'])}")
        if files.get("semi_open_white"):
            lines.append(f"  📄 Semiaperte (B): {', '.join(files['semi_open_white'])}")
        if files.get("semi_open_black"):
            lines.append(f"  📄 Semiaperte (N): {', '.join(files['semi_open_black'])}")
        
        # Sicurezza re
        king = features.get("king_safety", {})
        if king:
            wk = king.get("white", "")
            bk = king.get("black", "")
            if wk and wk != "N/A":
                icon = "🔒" if "sicuro" in wk.lower() else "⚠️" if "attacco" in wk.lower() else "👑"
                lines.append(f"  {icon} Re Bianco: {wk}")
            if bk and bk != "N/A":
                icon = "🔒" if "sicuro" in bk.lower() else "⚠️" if "attacco" in bk.lower() else "👑"
                lines.append(f"  {icon} Re Nero: {bk}")
        
        # Spazio
        space = features.get("space", {})
        if space and "bilanciato" not in space.get("advantage", "").lower():
            lines.append(f"  📐 Spazio: {space.get('advantage', '')}")
        
        lines.append("")
    
    # Strategie specifiche
    lines.append("─" * 60)
    lines.append("  🎯 STRATEGIE SPECIFICHE:")
    lines.append("─" * 60)
    if features:
        strategy = get_specific_strategy(result, features)
        for line in strategy.split("\n"):
            lines.append(f"  {line}")
    else:
        advice = get_strategic_advice(result)
        lines.append(f"  💡 {advice}")
    lines.append("")
    
    # FEN
    lines.append("─" * 60)
    lines.append("  📝 POSIZIONE (FEN):")
    lines.append("─" * 60)
    lines.append(f"  {result.get('fen', 'N/A')}")
    lines.append("")
    
    # Info tecniche
    lines.append("═" * 60)
    lines.append(f"  Profondità analisi: {result.get('depth', 'N/A')} plies")
    lines.append(f"  Engine: Stockfish SF18 (ARM64 NEON)")
    lines.append(f"  Hardware: NVIDIA DGX SPARK")
    lines.append("═" * 60)
    
    return "\n".join(lines)


def main():
    """Funzione principale con CLI."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Scid-AI Bridge")
    parser.add_argument("command", choices=["analyze", "fen", "test", "scid", "commentary", "models"],
                       help="Comando: analyze (PGN), fen (FEN), test, scid, commentary, models")
    parser.add_argument("arg1", nargs="?", help="File PGN o FEN")
    parser.add_argument("arg2", nargs="?", help="Output file o depth")
    parser.add_argument("arg3", nargs="?", help="Modello LLM (qwen7b, qwen3b, xortron, auto)")
    
    args = parser.parse_args()
    
    if args.command == "test":
        # Test di base
        print("=" * 60)
        print("Scid-AI Bridge - DGX SPARK Edition")
        print("=" * 60)
        
        bridge = ScidAIBridge()
        
        print("\nTest analisi posizione iniziale:")
        result = bridge.analyze_position(chess.STARTING_FEN, depth=15)
        print(f"  Valutazione: {result['score']}")
        print(f"  Linea: {result['pv']}")
        print(f"  Commento: {bridge.generate_commentary(result)}")
        
        bridge.close()
        print("\n✓ Test completato!")
        
    elif args.command == "analyze":
        if not args.arg1:
            print("Errore: Specifica il file PGN", file=sys.stderr)
            sys.exit(1)
            
        pgn_file = args.arg1
        output_file = args.arg2 or f"{pgn_file}.analysis.txt"
        
        print(f"Analisi di: {pgn_file}")
        bridge = ScidAIBridge()
        results = bridge.analyze_game(pgn_file, max_positions=15)
        bridge.export_analysis_to_scid_format(results, output_file)
        bridge.close()
        
        print(f"✓ Analisi salvata in: {output_file}")
        
    elif args.command == "commentary":
        # Genera commento LLM con analisi completa
        if not args.arg1:
            print("Errore: Specifica la FEN", file=sys.stderr)
            sys.exit(1)
        
        fen = args.arg1
        depth = int(args.arg2) if args.arg2 else 20  # LLM usa profondità minore
        
        # Determina quale modello usare
        model_key = args.arg3 if args.arg3 else "auto"
        
        print("═" * 60)
        print("         🧠 ANALISI AI + COMMENTO LLM")
        print("═" * 60)
        print()
        
        # Analisi Stockfish
        print("📊 Analisi Stockfish in corso...")
        bridge = ScidAIBridge()
        result = bridge.analyze_position(fen, depth=depth)
        features = analyze_position_features(fen)
        bridge.close()
        
        # Stampa analisi tecnica
        analysis_text = format_analysis_for_scid(result, features)
        print(analysis_text)
        print()
        
        # Aggiungi analisi testuale al result per il LLM
        result['stockfish_analysis'] = analysis_text
        result['features'] = features
        
        # Genera commento LLM
        print("📝 Generazione commento LLM...")
        if LLM_AVAILABLE:
            from llm_commentary import LLMCommentaryGenerator
            models = LLMCommentaryGenerator.list_available_models()
            
            # Usa modello specificato o default
            if model_key == "auto":
                # Trova il primo disponibile (preferisci qwen7b)
                for key in ["qwen7b", "qwen3b", "xortron"]:
                    if key in models and models[key].get("path"):
                        model_key = key
                        break
            
            if model_key in models and models[model_key].get("path"):
                model_info = models[model_key]
                print(f"   Modello: {model_info['name']} ({model_info.get('actual_size_gb', '?')} GB)")
                print()
                
                generator = LLMCommentaryGenerator(model_key=model_key)
                commentary = generator.generate_commentary(result)
                
                print("─" * 60)
                print(f"  💬 COMMENTO DEL MAESTRO (Generato da {model_info['name']}):")
                print("─" * 60)
                print(f"  {commentary}")
                print("─" * 60)
            else:
                print(f"⚠️ Modello '{model_key}' non disponibile")
                print("   Modelli disponibili:")
                for key, info in models.items():
                    status = "✅" if info.get("path") else "❌"
                    print(f"     {status} {key}: {info['name']} ({info.get('status', info.get('actual_size_gb', 'N/A'))})")
        else:
            print("⚠️ Modulo LLM non disponibile")
        
        print()
        
    elif args.command == "models":
        # Lista modelli disponibili
        print("═" * 60)
        print("         📦 MODELLI LLM DISPONIBILI")
        print("═" * 60)
        print()
        
        if LLM_AVAILABLE:
            from llm_commentary import LLMCommentaryGenerator
            models = LLMCommentaryGenerator.list_available_models()
            
            print("Modelli configurati:")
            print()
            for key, info in models.items():
                if info.get("path"):
                    print(f"  ✅ {key}: {info['name']}")
                    print(f"     Dimensione: {info.get('actual_size_gb', '?')} GB")
                    print(f"     Velocità: {info['speed']}")
                    print(f"     Qualità: {info['quality']}")
                    print(f"     Percorso: {info['path']}")
                else:
                    print(f"  ❌ {key}: {info['name']} - Non installato")
                    print(f"     Dimensione attesa: {info['size']}")
                print()
            
            print("Uso:")
            print("  python3 scid_ai_bridge.py commentary <FEN> [depth] [modello]")
            print("  Esempio: python3 scid_ai_bridge.py commentary \"rnbq...\" 20 xortron")
        else:
            print("⚠️ Modulo LLM non disponibile")
        
    elif args.command in ["fen", "scid"]:
        if not args.arg1:
            print("Errore: Specifica la FEN", file=sys.stderr)
            sys.exit(1)
            
        fen = args.arg1
        depth = int(args.arg2) if args.arg2 else 34
        
        bridge = ScidAIBridge()
        result = bridge.analyze_position(fen, depth=depth)
        
        # Analizza caratteristiche posizione per comando scid
        features = None
        if args.command == "scid":
            features = analyze_position_features(fen)
        
        bridge.close()
        
        if args.command == "scid":
            # Formattato per visualizzazione in Scid
            print(format_analysis_for_scid(result, features))
        else:
            # JSON per altri usi
            print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
