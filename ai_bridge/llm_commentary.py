# Nuovo file con prompt migliorato
import subprocess
import json
import os
import sys
import time
import urllib.request
import urllib.error
import signal
import re
from typing import Dict, Optional

try:
    import chess
    CHESS_AVAILABLE = True
except ImportError:
    CHESS_AVAILABLE = False


class LLMCommentaryGenerator:
    """Generatore commenti scacchistici usando LLM locale via llama-server."""
    
    AVAILABLE_MODELS = {
        "nemotron30b": {
            "name": "Nemotron-3-Nano-30B-A3B (NVIDIA)",
            "file": "NVIDIA-Nemotron-3-Nano-30B-A3B-Q4_K_M.gguf",
            "size": "22GB",
            "speed": "Medio",
            "quality": "Eccellente (NVIDIA Enterprise MoE)"
        },
        "qwen32b": {
            "name": "Qwen 2.5 32B (Default)",
            "file": "Qwen2.5-32B-Instruct-Q4_K_M.gguf",
            "size": "19GB",
            "speed": "Medio",
            "quality": "Eccellente ⭐"
        },
        "qwen7b": {
            "name": "Qwen 2.5 7B (Leggero)",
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
    
    # Porte per i diversi modelli (server multipli in parallelo)
    MODEL_PORTS = {
        "qwen32b": 8081,
        "qwen7b": 8081,
        "qwen3b": 8081,
        "xortron": 8082,
        "nemotron30b": 8083
    }
    
    def __init__(self, llama_cpp_path: str = "/home/aintel/Downloads/llama.cpp/build/bin",
                 model_path: Optional[str] = None, model_key: str = "auto",
                 debug: bool = False):
        self.llama_cpp_path = llama_cpp_path
        self.llama_server = os.path.join(llama_cpp_path, "llama-server")
        self.model_key = model_key
        self.server_process = None
        self.debug = debug  # Flag per mostrare output raw (incl. thinking)
        
        if model_path:
            self.model_path = model_path
        elif model_key == "auto":
            self.model_path = self._find_default_model()
        else:
            self.model_path = self._get_model_by_key(model_key)
        
        # Determina la porta in base al modello
        self.server_port = self.MODEL_PORTS.get(self.model_key, 8081)
        
        self.available = self._check_availability()
    
    @staticmethod
    def list_available_models():
        available = {}
        models_dirs = ["/home/aintel/models", "./models", "."]
        for key, info in LLMCommentaryGenerator.AVAILABLE_MODELS.items():
            model_file = info["file"]
            model_path = None
            exists = False
            for models_dir in models_dirs:
                test_path = os.path.join(models_dir, model_file)
                if os.path.exists(test_path):
                    model_path = test_path
                    exists = True
                    break
            available[key] = {
                "name": info["name"],
                "size": info["size"],
                "speed": info["speed"],
                "quality": info["quality"],
                "available": exists,
                "path": model_path
            }
        return available
    
    def _get_model_by_key(self, key: str) -> Optional[str]:
        if key in self.AVAILABLE_MODELS:
            model_file = self.AVAILABLE_MODELS[key]["file"]
            for path in ["/home/aintel/models", "./models", "."]:
                full_path = os.path.join(path, model_file)
                if os.path.exists(full_path):
                    return full_path
        return None
    
    def _find_default_model(self) -> Optional[str]:
        # Preferisci qwen32b se disponibile, altrimenti fallback
        for key in ["qwen32b", "qwen7b", "qwen3b", "xortron"]:  # qwen32b = default  # qwen32b = default
            path = self._get_model_by_key(key)
            if path:
                self.model_key = key
                return path
        return None
    
    def _check_availability(self) -> bool:
        if not os.path.exists(self.llama_server):
            print(f"llama-server non trovato: {self.llama_server}")
            return False
        if not self.model_path:
            print("Nessun modello trovato")
            return False
        return True
    
    def start_server(self) -> bool:
        if not self.available:
            return False
        if self._is_server_running():
            print("   llama-server già attivo")
            return True
        
        print("   Avvio llama-server...")
        chat_template = "chatml" if 'qwen' in self.model_path.lower() else "llama3"
        
        cmd = [
            self.llama_server, "-m", self.model_path,
            "--port", str(self.server_port), "--threads", "8",
            "-ngl", "9999", "--chat-template", chat_template, "--timeout", "300"
        ]
        
        try:
            self.server_process = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True
            )
            for i in range(600):
                if self._is_server_running():
                    print("   Server pronto!")
                    return True
                time.sleep(1)
            print("   Timeout avvio server")
            return False
        except Exception as e:
            print(f"   Errore: {e}")
            return False
    
    def _is_server_running(self) -> bool:
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{self.server_port}/health", method='GET')
            with urllib.request.urlopen(req, timeout=2) as response:
                return response.status == 200
        except:
            return False
    
    def stop_server(self):
        if self.server_process:
            try:
                self.server_process.terminate()
                self.server_process.wait(timeout=5)
            except:
                self.server_process.kill()
            self.server_process = None
    
    def generate_commentary(self, position_data: Dict) -> str:
        if not self.available:
            return self._fallback_commentary(position_data)
        
        if not self.start_server():
            return self._fallback_commentary(position_data)
        
        try:
            prompt = self._build_prompt(position_data)
            
            payload = {
                "prompt": prompt, "n_predict": 400, "temperature": 0.7,
                "top_p": 0.9, "top_k": 40, "repeat_penalty": 1.1, "stream": False
            }
            
            print("   Generazione commento...")
            
            req = urllib.request.Request(
                f"http://127.0.0.1:{self.server_port}/completion",
                data=json.dumps(payload).encode('utf-8'),
                headers={'Content-Type': 'application/json'}, method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=60) as response:
                if response.status == 200:
                    result = json.loads(response.read().decode('utf-8'))
                    commentary = result.get("content", "").strip()
                    
                    # Debug mode: salva su file e opzionalmente mostra raw
                    if self.debug:
                        # Salva sempre su log
                        with open('/tmp/nemotron_debug.log', 'a') as f:
                            f.write(f"\n{'='*60}\n")
                            f.write(f"MODEL: {self.model_key} | PORT: {self.server_port}\n")
                            f.write(f"FEN: {position_data.get('fen', 'N/A')}\n")
                            f.write(f"RAW OUTPUT:\n{commentary}\n")
                            f.write(f"{'='*60}\n")
                        # Per Nemotron, mostra anche separatore nel output
                        if self.model_key == "nemotron30b":
                            cleaned = self._clean_output(commentary)
                            return f"=== RAW (with thinking) ===\n{commentary}\n\n=== FILTERED ===\n{cleaned}"
                    
                    return self._clean_output(commentary)
                else:
                    return self._fallback_commentary(position_data)
                    
        except Exception as e:
            print(f"Errore: {e}")
            return self._fallback_commentary(position_data)
    
    def _determine_game_phase(self, fen: str) -> str:
        if not CHESS_AVAILABLE or not fen:
            return "mediogioco"
        try:
            board = chess.Board(fen)
            queens = len(board.pieces(chess.QUEEN, chess.WHITE)) + len(board.pieces(chess.QUEEN, chess.BLACK))
            rooks = len(board.pieces(chess.ROOK, chess.WHITE)) + len(board.pieces(chess.ROOK, chess.BLACK))
            if queens == 2 and rooks == 4:
                return "apertura"
            elif queens == 0 or (rooks <= 2):
                return "finale"
            else:
                return "mediogioco"
        except:
            return "mediogioco"
    
    def _build_prompt(self, position_data: Dict) -> str:
        fen = position_data.get('fen', '')
        score = position_data.get('score', '0.00')
        pv = position_data.get('pv', '')
        is_mate = position_data.get('is_mate', False)
        mate_in = position_data.get('mate_in', None)
        
        # Crea rappresentazione ASCII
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
        
        to_move = "Bianco" if " w " in fen else "Nero"
        phase = self._determine_game_phase(fen)
        
        # Tono basato sulla fase
        if is_mate:
            tone_guide = "DRMATICO: Questa è la mossa decisiva!"
        elif phase == "apertura":
            tone_guide = "Costruttivo: pazienza e sviluppo."
        elif phase == "mediogioco":
            tone_guide = "Tattico: cerca combinazioni!"
        else:
            tone_guide = "Tecnico: precisione assoluta."
        
        # Interpreta la valutazione
        try:
            s = float(score)
            if abs(s) < 0.3:
                score_interp = "Partita equilibrata."
            elif abs(s) < 1.0:
                score_interp = f"Leggero vantaggio {'bianco' if s > 0 else 'nero'}."
            elif abs(s) < 2.0:
                score_interp = f"Vantaggio {'bianco' if s > 0 else 'nero'} solido."
            else:
                score_interp = f"Vantaggio {'bianco' if s > 0 else 'nero'} decisivo!"
        except:
            score_interp = "Valutazione in corso."
        
        # PV è già in formato SAN leggibile
        pv_readable = pv if pv else "N/A"
        
        # Avviso matto
        mate_warning = f"ATTENZIONE MATTO: In {mate_in} mosse!" if is_mate and mate_in else ""
        
        # Costruzione prompt - usa template specifico per Nemotron
        if self.model_key == "nemotron30b":
            # Prompt per Nemotron - diretto, con esempio, niente meta-commentary
            prompt_text = f"""You are an Italian Chess Master commenting on a game.

Position: {to_move} to move, evaluation {score}
Best move sequence: {pv_readable}

Write only the commentary itself. Do NOT explain what you're doing. Do NOT repeat these instructions. Just write the commentary in Italian.

Example output:
"Il Nero muove con Nc6, sviluppando il cavallo verso il centro e preparando l'occupazione della casa d4. Questa mossa mette pressione sul centro bianco e apre la strada per l'arrocco corto."

Now write the commentary for this position:"""
        else:
            # Prompt standard per Qwen/Xortron
            prompt_lines = [
                "Sei un Maestro di Scacchi. Parla come se spiegassi a uno studente.",
                "",
                "REGOLE:",
                f'1. Usa SOLO la mossa "{pv_readable}"',
                "2. Se Nero muove e valutazione è +, il Bianco vince (e viceversa).",
                "3. NON ripetere. Spiega PERCHE' la mossa è buona.",
                "",
                "ISTRUZIONI:",
                f'1. "Il {to_move} muove con valutazione {score}. {score_interp}"',
                f"2. Spiega mossa {pv_readable}: Perché è buona? Cosa ottiene?",
                f"3. {tone_guide} Cosa fare?",
                "",
                f"FASE {phase.upper()}:",
                "- APERTURA: sviluppo pezzi minori, controllo centro.",
                "- MEDIOGIOCO: combinazioni tattiche, minacce.",
                "- FINALE: precisione, re attivo, pedoni.",
                "",
                'Esempio: "Il Bianco muove con +0.8. La mossa Nf3 sviluppa il cavallo contro la debolezza del centro nero. Ora il Bianco può puntare a occupare d5.",'
            ]
            
            if mate_warning:
                prompt_lines.extend(["", mate_warning])
            
            prompt_lines.extend([
                "",
                "ANALISI STOCKFISH:",
                position_data.get('stockfish_analysis', 'N/A'),
                "",
                f"Dati: {to_move} muove, valutazione {score}, mossa {pv_readable}",
                "",
                "Scacchiera:",
                board_visual,
                "",
                "COMMENTO (2-4 frasi, tono naturale):",
            ])
            
            prompt_text = "\n".join(prompt_lines)
        
        return prompt_text
    
    def _clean_output(self, text: str) -> str:
        if not text:
            return ""
        
        text = text.strip().replace('===', '')
        
        # Rimuovi thinking di Nemotron
        import re
        
        # Pattern 1: Rimuovi TUTTO fino a </think> (incluso)
        # Nemotron mette il thinking prima del tag di chiusura
        if '</think>' in text:
            text = text.split('</think>')[-1]
        
        # Pattern 2: <think>...</think> (se presente)
        text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)
        
        # Pattern 3: <thinking>...</thinking>
        text = re.sub(r'<thinking>.*?</thinking>', '', text, flags=re.DOTALL)
        
        # Rimuovi meta-commentary residuo (riferimenti al prompt)
        skip_patterns = [
            r'^\s*Nero to move.*$',  # Ripetizione dati posizione
            r'^\s*We need.*$',        # Meta-commentary "We need to..."
            r'^\s*Probably mention.*$',  # Pianificazione
            r'^\s*Write only.*$',     # Istruzioni residue
            r'^\s*Example output.*$', # Riferimento all'esempio
            r'^\s*Now write.*$',      # Istruzione finale
            r'^\s*You are an?\s+Italian.*$',  # Ripetizione role
            r'^\s*Position:.*$',      # Ripetizione dati
            r'^\s*Best move.*$',      # Ripetizione mossa
            r'^\s*Analysis:.*$',      # Ripetizione analisi
        ]
        
        lines = text.split('\n')
        filtered_lines = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            # Salta se matcha pattern meta-commentary
            skip = False
            for pattern in skip_patterns:
                if re.match(pattern, line, re.IGNORECASE):
                    skip = True
                    break
            if skip:
                continue
            # Salta linee prompt residue
            if any(line.lower().startswith(x) for x in ['we need', 'probably', 'write only', 'example', 'now write']):
                continue
            filtered_lines.append(line)
        
        text = '\n'.join(filtered_lines).strip()
        
        # Rimuovi linee generiche problematiche
        clean_lines = []
        for line in filtered_lines:
            line = line.strip()
            if not line:
                continue
            skip = ['nota:', 'ho ', 'io ', 'task:', 'regole:', 'spiego', 
                   'successivamente', 'in seguito', 'dopo', 'poi']
            if any(line.lower().startswith(x) for x in skip):
                continue
            clean_lines.append(line)
        
        text = ' '.join(clean_lines).strip()
        
        # Dividi in frasi e rimuovi duplicati
        sentences = re.split(r'(?<=[.!?])\s+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        
        unique = []
        seen = set()
        for s in sentences:
            key = s[:20].lower()
            if key not in seen:
                seen.add(key)
                unique.append(s)
        
        result = ' '.join(unique[:3])
        if result and result[-1] not in '.!?':
            result += '.'
        
        return result
    
    def _fallback_commentary(self, position_data: Dict) -> str:
        score = position_data.get('score', '0.00')
        to_move = "Bianco" if " w " in position_data.get('fen', '') else "Nero"
        return f"Il {to_move} muove con valutazione {score}. Analisi della posizione in corso."


# Funzione di compatibilità per scid_ai_bridge.py
def generate_llm_commentary(position_data: Dict, model_key: str = "auto", debug: bool = False) -> str:
    """
    Genera commento LLM (funzione di compatibilità).
    
    Args:
        position_data: Dizionario con dati della posizione
        model_key: Chiave modello (qwen7b, xortron, auto)
        debug: Se True, mostra output raw con thinking
        
    Returns:
        Stringa con il commento
    """
    generator = LLMCommentaryGenerator(model_key=model_key, debug=debug)
    return generator.generate_commentary(position_data)
