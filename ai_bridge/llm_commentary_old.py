#!/usr/bin/env python3
"""
LLM Commentary Generator - Generatore commenti linguaggio naturale per Scid

Usa llama-server per generare commenti scacchistici in italiano.
Il server mantiene il modello in memoria per risposte veloci.

Requisiti:
- llama.cpp compilato con llama-server
- Modello Qwen/Xortron in formato GGUF
"""

import subprocess
import json
import os
import sys
import time
import urllib.request
import urllib.error
import signal
from typing import Dict, Optional

try:
    import chess
    CHESS_AVAILABLE = True
except ImportError:
    CHESS_AVAILABLE = False


class LLMCommentaryGenerator:
    """
    Generatore commenti scacchistici usando LLM locale via llama-server.
    Supporta Qwen (default) e Xortron (opzionale).
    """
    
    # Modelli disponibili
    AVAILABLE_MODELS = {
        "qwen7b": {
            "name": "Qwen 2.5 7B",
            "file": "Qwen2.5-7B-Instruct-Q4_K_M.gguf",
            "size": "4.4GB",
            "speed": "Veloce",
            "quality": "Buona"
        },
        "qwen3b": {
            "name": "Qwen 2.5 3B", 
            "file": "Qwen2.5-3B-Instruct-Q4_K_M.gguf",
            "size": "2GB",
            "speed": "Molto veloce",
            "quality": "Discreta"
        },
        "xortron": {
            "name": "Xortron Q8",
            "file": "Xortron_GGUF_Q8.gguf",
            "size": "24GB",
            "speed": "Lento",
            "quality": "Eccellente"
        }
    }
    
    def __init__(self, 
                 llama_cpp_path: str = "/home/aintel/llama.cpp/build/bin",
                 model_path: Optional[str] = None,
                 model_key: str = "auto"):
        """
        Inizializza il generatore commenti LLM.
        
        Args:
            llama_cpp_path: Percorso alla directory con llama-cli e llama-server
            model_path: Percorso specifico al modello GGUF (opzionale)
            model_key: Chiave modello (qwen7b, qwen3b, xortron, auto)
        """
        self.llama_cpp_path = llama_cpp_path
        self.llama_server = os.path.join(llama_cpp_path, "llama-server")
        self.llama_cli = os.path.join(llama_cpp_path, "llama-cli")
        self.model_key = model_key
        self.server_process = None
        self.server_port = 8081
        
        if model_path:
            self.model_path = model_path
        elif model_key == "auto":
            self.model_path = self._find_default_model()
        else:
            self.model_path = self._get_model_by_key(model_key)
            
        self.available = self._check_availability()
        
    def _get_model_by_key(self, key: str) -> Optional[str]:
        """Ottiene il percorso del modello dalla chiave."""
        if key in self.AVAILABLE_MODELS:
            model_file = self.AVAILABLE_MODELS[key]["file"]
            search_paths = [
                "/home/aintel/llama.cpp/models",
                "./models",
                "."
            ]
            for path in search_paths:
                full_path = os.path.join(path, model_file)
                if os.path.exists(full_path):
                    return full_path
        return None
    
    def _find_default_model(self) -> Optional[str]:
        """Trova il primo modello disponibile."""
        # Priorità: qwen7b > qwen3b > xortron
        for key in ["qwen7b", "qwen3b", "xortron"]:
            path = self._get_model_by_key(key)
            if path:
                return path
        return None
    
    @staticmethod
    def list_available_models():
        """Restituisce la lista dei modelli disponibili come dizionario."""
        available = {}
        models_dir = "/home/aintel/llama.cpp/models"
        
        for key, info in LLMCommentaryGenerator.AVAILABLE_MODELS.items():
            model_file = info["file"]
            model_path = os.path.join(models_dir, model_file)
            exists = os.path.exists(model_path)
            available[key] = {
                "name": info["name"],
                "size": info["size"],
                "speed": info["speed"],
                "quality": info["quality"],
                "available": exists,
                "path": model_path if exists else None
            }
        
        return available
    
    def _check_availability(self) -> bool:
        """Verifica che llama-server e il modello esistano."""
        if not os.path.exists(self.llama_server):
            print(f"⚠️ llama-server non trovato: {self.llama_server}")
            return False
        if not self.model_path:
            print("⚠️ Nessun modello trovato")
            return False
        if not os.path.exists(self.model_path):
            print(f"⚠️ Modello non trovato: {self.model_path}")
            return False
        return True
    
    def start_server(self) -> bool:
        """Avvia llama-server in background."""
        if not self.available:
            return False
            
        # Controlla se il server è già in esecuzione
        if self._is_server_running():
            print("   ✓ llama-server già attivo")
            return True
        
        print(f"   🚀 Avvio llama-server...")
        print(f"      Modello: {os.path.basename(self.model_path)}")
        
        # Determina chat template
        if 'qwen' in self.model_path.lower():
            chat_template = "chatml"
        else:
            chat_template = "llama3"
        
        cmd = [
            self.llama_server,
            "-m", self.model_path,
            "--port", str(self.server_port),
            "--threads", "8",
            "-ngl", "9999",  # Carica tutto sulla GPU
            "--chat-template", chat_template,
            "--timeout", "300",  # Timeout richieste HTTP
        ]
        
        try:
            # Avvia il server in background
            self.server_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                start_new_session=True
            )
            
            # Attendi che il server sia pronto
            print("   ⏳ Attesa caricamento modello...")
            max_wait = 600  # 10 minuti max per caricamento
            for i in range(max_wait):
                if self._is_server_running():
                    print("   ✅ Server pronto!")
                    return True
                time.sleep(1)
                # Mostra progresso ogni 30 secondi
                if i % 30 == 0 and i > 0:
                    print(f"      ...ancora in caricamento ({i}s)")
            
            print("   ❌ Timeout avvio server")
            return False
            
        except Exception as e:
            print(f"   ❌ Errore avvio server: {e}")
            return False
    
    def _is_server_running(self) -> bool:
        """Verifica se llama-server risponde."""
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{self.server_port}/health", method='GET')
            with urllib.request.urlopen(req, timeout=2) as response:
                return response.status == 200
        except:
            return False
    
    def stop_server(self):
        """Ferma llama-server."""
        if self.server_process:
            try:
                self.server_process.terminate()
                self.server_process.wait(timeout=5)
            except:
                self.server_process.kill()
            self.server_process = None
            print("   🛑 Server fermato")
    
    def generate_commentary(self, position_data: Dict) -> str:
        """
        Genera commento in linguaggio naturale per una posizione.
        
        Args:
            position_data: Dizionario con dati della posizione
            
        Returns:
            Stringa con il commento generato
        """
        if not self.available:
            return self._fallback_commentary(position_data)
        
        # Avvia server se necessario
        if not self.start_server():
            return self._fallback_commentary(position_data)
        
        try:
            # Costruisci prompt
            prompt = self._build_prompt(position_data)
            
            # Determina chat template
            if 'qwen' in self.model_path.lower():
                chat_template = "chatml"
            else:
                chat_template = "llama3"
            
            # Prepara richiesta al server
            payload = {
                "prompt": prompt,
                "n_predict": 400,  # ~300 parole, abbastanza per un commento dettagliato
                "temperature": 0.6,  # Leggermente più basso per meno ripetizioni
                "top_p": 0.9,
                "top_k": 40,
                "repeat_penalty": 1.1,  # Penalizza le ripetizioni
                "stream": False
            }
            
            print(f"   📝 Generazione commento...")
            
            req = urllib.request.Request(
                f"http://127.0.0.1:{self.server_port}/completion",
                data=json.dumps(payload).encode('utf-8'),
                headers={'Content-Type': 'application/json'},
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=60) as response:
                if response.status == 200:
                    result = json.loads(response.read().decode('utf-8'))
                    commentary = result.get("content", "").strip()
                    commentary = self._clean_output(commentary)
                    return commentary
                else:
                    print(f"⚠️ Errore server: {response.status}")
                    return self._fallback_commentary(position_data)
                
        except urllib.error.URLError as e:
            print(f"⚠️ Errore connessione: {e}")
            return self._fallback_commentary(position_data)
        except Exception as e:
            print(f"⚠️ Errore: {e}")
            return self._fallback_commentary(position_data)
    
    def _determine_game_phase(self, fen: str) -> str:
        """Determina la fase di gioco (apertura, mediogioco, finale)."""
        if not CHESS_AVAILABLE or not fen:
            return "fase sconosciuta"
        
        try:
            board = chess.Board(fen)
            
            # Conta pezzi principali (dame, torri, alfieri, cavalli)
            queens = len(board.pieces(chess.QUEEN, chess.WHITE)) + len(board.pieces(chess.QUEEN, chess.BLACK))
            rooks = len(board.pieces(chess.ROOK, chess.WHITE)) + len(board.pieces(chess.ROOK, chess.BLACK))
            minors = (len(board.pieces(chess.BISHOP, chess.WHITE)) + len(board.pieces(chess.BISHOP, chess.BLACK)) +
                     len(board.pieces(chess.KNIGHT, chess.WHITE)) + len(board.pieces(chess.KNIGHT, chess.BLACK)))
            
            # Conta mosse (numero da FEN non è preciso, usiamo euristica)
            # Verifica se i re sono ancora in posizione iniziale
            white_king_sq = board.king(chess.WHITE)
            black_king_sq = board.king(chess.BLACK)
            kings_castled = (
                (white_king_sq != chess.E1 or board.is_castling(chess.Move(chess.E1, chess.G1))) or
                (black_king_sq != chess.E8 or board.is_castling(chess.Move(chess.E8, chess.G8)))
            )
            
            # Determina fase
            if queens == 2 and rooks == 4 and minors >= 4 and not kings_castled:
                return "apertura"
            elif queens == 0 or (rooks <= 2 and minors <= 2):
                return "finale"
            else:
                return "mediogioco"
        except:
            return "fase sconosciuta"
    
    def _build_prompt(self, position_data: Dict) -> str:
        """Costruisce il prompt per il LLM."""
        
        fen = position_data.get('fen', '')
        score = position_data.get('score', '0.00')
        pv = position_data.get('pv', '')
        is_mate = position_data.get('is_mate', False)
        mate_in = position_data.get('mate_in', None)
        
        # Crea rappresentazione ASCII della scacchiera
        board_visual = ""
        if CHESS_AVAILABLE and fen:
            try:
                board = chess.Board(fen)
                board_visual = str(board)
            except:
                pass
        
        # Determina chi sta meglio
        try:
            score_val = float(score)
            if is_mate:
                advantage = "matto in arrivo"
            elif score_val > 1.5:
                advantage = "vantaggio decisivo per il Bianco"
            elif score_val > 0.5:
                advantage = "leggero vantaggio per il Bianco"
            elif score_val < -1.5:
                advantage = "vantaggio decisivo per il Nero"
            elif score_val < -0.5:
                advantage = "leggero vantaggio per il Nero"
            else:
                advantage = "posizione bilanciata"
        except:
            advantage = "posizione in analisi"
        
        # Determina chi muove dalla FEN
        to_move = "Bianco" if " w " in fen else "Nero"
        
        # Determina fase di gioco
        phase = self._determine_game_phase(fen)
        
        # Evidenzia se c'è matto
        mate_warning = ""
        if is_mate and mate_in:
            mate_warning = f"ATTENZIONE MATTO: Il Bianco può dare matto in {mate_in} mossa/e con la linea principale!"
        elif is_mate:
            mate_warning = "ATTENZIONE: C'è matto in arrivo!"
        elif float(score) > 100 or float(score) < -100:
            mate_warning = "ATTENZIONE: Posizione decisiva!"
        
        # Decodifica la PV se necessario
        # Nota: la PV può arrivare già in SAN dal bridge, o in UCI
        pv_readable = pv if pv else "N/A"
        
        # Se la PV sembra essere in formato UCI (es. "e2e4 e7e5"), convertila in SAN
        if CHESS_AVAILABLE and pv and fen and len(pv) >= 4 and pv[0:2].isalnum() and pv[2:4].isalnum():
            # Probabile formato UCI, prova a decodificare
            try:
                board = chess.Board(fen)
                moves = pv.split()
                move_strs = []
                for i, move_uci in enumerate(moves[:6]):
                    try:
                        # Verifica se è UCI (4 caratteri alfanumerici)
                        if len(move_uci) >= 4 and move_uci[0:2].isalnum() and move_uci[2:4].isalnum():
                            move = chess.Move.from_uci(move_uci)
                            if move in board.legal_moves:
                                san = board.san(move)
                                move_strs.append(f"{i+1}.{san}")
                                board.push(move)
                            else:
                                break
                        else:
                            # Già in formato SAN o altro
                            move_strs.append(move_uci)
                            break
                    except:
                        move_strs.append(move_uci)
                        break
                if move_strs:
                    pv_readable = " ".join(move_strs)
            except:
                pv_readable = pv  # Fallback alla PV originale
        
        # Recupera l'analisi dettagliata di Stockfish se disponibile
        stockfish_analysis = position_data.get('stockfish_analysis', '')
        features = position_data.get('features', {})
        
        # Estrai informazioni chiave dalle features
        features_text = ""
        if features:
            strategies = features.get('strategies', [])
            if strategies:
                features_text = "Strategie consigliate:\n"
                for s in strategies[:3]:  # Prime 3 strategie
                    features_text += f"- {s}\n"
        
        # Costruisci prompt con analisi Stockfish - VERSIONE AVANZATA
        
        # Determina il tono in base alla fase e alla valutazione
        tone_guide = ""
        if is_mate:
            tone_guide = "Tono: DRAMA e finalità. Questa è la mossa decisiva!"
        elif phase == "apertura":
            tone_guide = "Tono: Costruttivo, paziente. Focus su sviluppo e controllo."
        elif phase == "mediogioco":
            tone_guide = "Tono: Tattico, dinamico. Cerca combinazioni e minacce."
        elif phase == "finale":
            tone_guide = "Tono: Tecnico, preciso. Ogni pedone conta."
        
        # Interpreta la valutazione
        score_interp = ""
        try:
            s = float(score)
            if abs(s) < 0.3:
                score_interp = "Partita equilibrata, ancora tutto da giocare."
            elif abs(s) < 1.0:
                score_interp = f"Leggero vantaggio per il {'Bianco' if s > 0 else 'Nero'}, ma nulla di decisivo."
            elif abs(s) < 2.0:
                score_interp = f"Vantaggio {'bianco' if s > 0 else 'nero'} solido, premia l'accuratezza."
            else:
                score_interp = f"Vantaggio {'bianco' if s > 0 else 'nero'} decisivo, bisogna chiudere la partita."
        except:
            score_interp = "Posizione in valutazione."
        
        prompt = f"""Sei un Maestro di Scacchi che commenta una partita per gli studenti. Parla in modo colloquiale ma professionale, come se fossi al tavolo di analisi.

REGOLE (per non dire stupidaggini):
1. Usa SOLO la mossa "{pv_readable}". Non inventare altre mosse.
2. Se il Nero muove e la valutazione è positiva (+), il Bianco sta vincendo.
3. Se il Bianco muove e la valutazione è negativa (-), il Nero sta vincendo.
4. NON ripetere frasi. Ogni frase deve dire qualcosa di nuovo.
5. Spiega PERCHÉ la mossa {pv_readable} è forte, non solo COSA fa.

ISTRUZIONI DETTAGLIATE:
1. Inizia con: "Il {to_move} muove con valutazione {score}. {score_interp}"
2. Seconda frase: spiega la mossa {pv_readable} - Perché è buona? Cosa ottiene? (attacco, spazio, sviluppo?)
3. Terza frase: {tone_guide} Cosa deve fare il giocatore? Piano strategico.

GUIDA PER LA FASE {phase.upper()}:
- APERTURA: Focus su sviluppo dei pezzi minori, controllo del centro, sicurezza del re.
- MEDIOGIOCO: Cerca combinazioni tattiche, minacce, attacchi al re. La tensione è alta!
- FINALE: Precisione tecnica, re attivo, pedoni passati. Ogni mossa conta.

ESEMPIO:
"Il Bianco muove con valutazione +0.8. Leggero vantaggio, ma partita aperta. La mossa migliore è Nf3, perché sviluppa il cavallo verso il centro e prepara l'arrocco. Occhio alle possibili aperture di colonna sul re nero."

{mate_warning}

=== ANALISI DI STOCKFISH ===
{stockfish_analysis}

Valutazione contesto: {score_interp}
Fase: {phase}
Mossa: {pv_readable}

Scacchiera:
{board_visual}

=== IL TUO COMMENTO (3 frasi, tono naturale da Maestro):
        
        return prompt
    
    def _clean_output(self, text: str) -> str:
        """Pulisce l'output del LLM - versione anti-allucinazione."""
        if not text:
            return ""
        
        text = text.strip()
        
        # Rimuovi === e linee problematiche
        lines = text.split('\n')
        clean_lines = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            line = line.replace('===', '').strip()
            lower = line.lower()
            # Salta meta-commenti e frasi di servizio
            skip_patterns = [
                'nota:', 'ho mantenuto', 'ho rispettato', 'regola', 
                'successivamente', 'in seguito', 'dopo', 'poi',
                'esd6', 'exd6', 'nc3', 'nc6'  # Mosse varianti non richieste
            ]
            if any(lower.startswith(x) for x in skip_patterns):
                continue
            clean_lines.append(line)
        
        text = ' '.join(clean_lines).strip()
        
        # Dividi in frasi
        import re
        sentences = re.split(r'(?<=[.!?])\s+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        
        # Rimuovi duplicati e frasi simili (confronto parole)
        unique = []
        seen_words = []
        for s in sentences:
            words = set(s.lower().split())
            # Controlla se è simile a frasi già viste (>70% parole uguali)
            is_duplicate = False
            for prev_words in seen_words:
                if len(words) > 0 and len(prev_words) > 0:
                    common = words & prev_words
                    if len(common) / max(len(words), len(prev_words)) > 0.6:
                        is_duplicate = True
                        break
            if not is_duplicate:
                seen_words.append(words)
                unique.append(s)
        
        # Max 3 frasi (ridotto per essere più concisi)
        result = ' '.join(unique[:3])
        if result and result[-1] not in '.!?':
            result += '.'
        
        return result
    
    def _fallback_commentary(self, position_data: Dict) -> str:
        """Commento di fallback basato sui dati posizionali."""
        
        score = position_data.get('score', '0.00')
        is_mate = position_data.get('is_mate', False)
        
        if is_mate:
            return "⚡ Matto in arrivo! La partita è decisa."
        
        try:
            score_val = float(score)
            if abs(score_val) < 0.3:
                return f"⚖️ Posizione bilanciata ({score}). Entrambi i lati hanno possibilità."
            elif score_val > 1.5:
                return f"⬜ Vantaggio decisivo Bianco ({score}). Il Bianco ha ottime possibilità di vittoria."
            elif score_val > 0.5:
                return f"⬜ Leggero vantaggio Bianco ({score}). Il Bianco ha iniziativa."
            elif score_val < -1.5:
                return f"⬛ Vantaggio decisivo Nero ({score}). Il Nero ha ottime possibilità di vittoria."
            elif score_val < -0.5:
                return f"⬛ Leggero vantaggio Nero ({score}). Il Nero ha iniziativa."
            else:
                return f"📊 Posizione in analisi ({score}). La valutazione è neutra."
        except:
            return "🤖 Analisi della posizione in corso..."


# Funzione di compatibilità per scid_ai_bridge.py
def generate_llm_commentary(position_data: Dict, model_key: str = "auto") -> str:
    """
    Genera commento LLM (funzione di compatibilità).
    
    Args:
        position_data: Dizionario con dati della posizione
        model_key: Chiave modello (qwen7b, xortron, auto)
        
    Returns:
        Stringa con il commento
    """
    generator = LLMCommentaryGenerator(model_key=model_key)
    return generator.generate_commentary(position_data)


def main():
    """Test del generatore commenti."""
    print("🧪 Test LLM Commentary Generator")
    print("=" * 50)
    
    # Test con Qwen 7B
    generator = LLMCommentaryGenerator(model_key="qwen7b")
    
    if not generator.available:
        print("❌ Generatore non disponibile")
        return
    
    print(f"✅ Modello: {os.path.basename(generator.model_path)}")
    print("")
    
    # Test posizione
    test_position = {
        'fen': 'rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1',
        'score': '0.30',
        'pv': 'e7e5',
        'is_mate': False
    }
    
    print("Generazione commento...")
    commentary = generator.generate_commentary(test_position)
    print(f"\n📝 Commento: {commentary}")
    
    # Ferma il server
    generator.stop_server()


if __name__ == "__main__":
    main()
