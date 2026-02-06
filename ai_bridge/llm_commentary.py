#!/usr/bin/env python3
"""
LLM Commentary Generator - Generatore commenti linguaggio naturale per Scid

Usa Qwen (via llama.cpp) per generare commenti scacchistici in italiano/inglese
basati sull'analisi Stockfish.

Requisiti:
- llama.cpp compilato
- Modello Qwen in formato GGUF (o altro modello compatibile)
"""

import subprocess
import json
import os
import sys
from typing import Dict, Optional


class LLMCommentaryGenerator:
    """
    Generatore commenti scacchistici usando LLM locale.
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
                 llama_cpp_path: str = "/home/aintel/llama.cpp/build/bin/llama-cli",
                 model_path: Optional[str] = None,
                 model_key: str = "auto"):
        """
        Inizializza il generatore commenti LLM.
        
        Args:
            llama_cpp_path: Percorso a llama-cli
            model_path: Percorso specifico al modello GGUF (opzionale)
            model_key: Chiave modello (qwen7b, qwen3b, xortron, auto)
        """
        self.llama_cpp_path = llama_cpp_path
        self.model_key = model_key
        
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
                "/home/aintel/models",
                os.path.expanduser("~/.local/share/models"),
            ]
            for path in search_paths:
                full_path = os.path.join(path, model_file)
                if os.path.exists(full_path):
                    return full_path
        return None
    
    @classmethod
    def list_available_models(cls) -> Dict:
        """Restituisce i modelli disponibili nel sistema."""
        available = {}
        search_paths = [
            "/home/aintel/llama.cpp/models",
            "/home/aintel/models",
        ]
        
        for key, info in cls.AVAILABLE_MODELS.items():
            found = False
            for path in search_paths:
                full_path = os.path.join(path, info["file"])
                if os.path.exists(full_path):
                    size_gb = os.path.getsize(full_path) / (1024**3)
                    available[key] = {
                        **info,
                        "path": full_path,
                        "actual_size_gb": round(size_gb, 1)
                    }
                    found = True
                    break
            if not found:
                available[key] = {
                    **info,
                    "path": None,
                    "status": "Non installato"
                }
        
        return available
        
    def _find_default_model(self) -> Optional[str]:
        """
        Trova il modello GGUF migliore disponibile.
        Priorità: Qwen 7B > Qwen 3B > Xortron > altro
        """
        search_paths = [
            "/home/aintel/llama.cpp/models",
            "/home/aintel/models",
            os.path.expanduser("~/.local/share/models"),
        ]
        
        # Ordine di priorità
        priority_files = [
            "Qwen2.5-7B-Instruct-Q4_K_M.gguf",  # Default consigliato
            "Qwen2.5-3B-Instruct-Q4_K_M.gguf",  # Fallback veloce
            "Xortron_GGUF_Q8.gguf",              # Qualità max (lento)
        ]
        
        for path in search_paths:
            if os.path.exists(path):
                # Cerca in ordine di priorità
                for model_file in priority_files:
                    full_path = os.path.join(path, model_file)
                    if os.path.exists(full_path) and os.path.getsize(full_path) > 1_000_000_000:
                        return full_path
                
                # Se non trova i preferiti, cerca qualsiasi modello valido
                candidates = []
                for file in os.listdir(path):
                    if file.endswith('.gguf') and 'vocab' not in file.lower():
                        full_path = os.path.join(path, file)
                        size = os.path.getsize(full_path)
                        if size > 1_000_000_000:  # Almeno 1GB
                            candidates.append((full_path, size))
                
                # Prendi il più grande
                if candidates:
                    candidates.sort(key=lambda x: x[1], reverse=True)
                    return candidates[0][0]
        
        return None
    
    def _check_availability(self) -> bool:
        """Verifica se llama.cpp e il modello sono disponibili."""
        if not os.path.exists(self.llama_cpp_path):
            print(f"❌ llama-cli non trovato: {self.llama_cpp_path}")
            return False
        
        if not self.model_path:
            print("❌ Nessun modello GGUF trovato")
            print("   Scarica un modello Qwen GGUF da: https://huggingface.co/models")
            return False
        
        if not os.path.exists(self.model_path):
            print(f"❌ Modello non trovato: {self.model_path}")
            return False
        
        print(f"✅ LLM Commentary pronto")
        print(f"   Modello: {os.path.basename(self.model_path)}")
        return True
    
    def generate_commentary(self, position_data: Dict) -> str:
        """
        Genera commento in linguaggio naturale per la posizione.
        
        Args:
            position_data: Dizionario con analisi Stockfish
            
        Returns:
            Commento in linguaggio naturale
        """
        if not self.available:
            return self._fallback_commentary(position_data)
        
        # Costruisci prompt
        prompt = self._build_prompt(position_data)
        
        try:
            # Esegui llama.cpp
            # Messaggio per modelli grandi
            is_xortron = 'xortron' in self.model_path.lower()
            
            cmd = [
                self.llama_cpp_path,
                "-m", self.model_path,
                "-p", prompt,
                "-n", "150",           # Max 150 token (ridotto per velocità)
                "--temp", "0.7",       # Temperatura creatività
                "--top-p", "0.9",      # Nucleus sampling
                "--top-k", "40",       # Limita scelte per velocità
                "--no-display-prompt", # Non mostrare prompt in output
                "--batch-size", "512", # Batch size ottimizzato
                "--threads", "8",      # Usa più threads (DGX ha molte core)
            ]
            
            # Timeout dinamico in base al modello
            if is_xortron:
                timeout_sec = 600  # 10 minuti per Xortron 24GB
                print(f"   ⏳ Caricamento Xortron (24GB) in corso... ~3-5 minuti")
            else:
                timeout_sec = 180  # 3 minuti per Qwen 7B
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout_sec
            )
            
            if result.returncode == 0:
                commentary = result.stdout.strip()
                # Pulisci output
                commentary = self._clean_output(commentary)
                return commentary
            else:
                print(f"⚠️ Errore LLM: {result.stderr}")
                return self._fallback_commentary(position_data)
                
        except subprocess.TimeoutExpired:
            print("⚠️ Timeout LLM, uso fallback")
            return self._fallback_commentary(position_data)
        except Exception as e:
            print(f"⚠️ Errore LLM: {e}")
            return self._fallback_commentary(position_data)
    
    def _build_prompt(self, position_data: Dict) -> str:
        """Costruisce il prompt per il LLM."""
        
        fen = position_data.get('fen', '')
        score = position_data.get('score', '0.00')
        pv = position_data.get('pv', '')
        is_mate = position_data.get('is_mate', False)
        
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
            advantage = "valutazione incerta"
        
        prompt = f"""Sei un Maestro di Scacchi esperto che commenta posizioni scacchistiche in italiano.
Analizza questa posizione e fornisci un commento breve (2-3 frasi) in italiano.

DATI TECNICI:
- Posizione FEN: {fen}
- Valutazione: {score} pedoni
- Vantaggio: {advantage}
- Linea principale: {pv}

Commenta come se stessi spiegando a uno studente di scacchi:
- Cosa è importante in questa posizione
- Quali sono i piani per entrambi i colori
- Eventuali minacce tattiche

Commento:"""
        
        return prompt
    
    def _clean_output(self, output: str) -> str:
        """Pulisce l'output del LLM."""
        # Rimuovi eventuali ripetizioni del prompt
        lines = output.split('\n')
        
        # Trova dove inizia il vero commento (dopo "Commento:")
        commentary_lines = []
        found_start = False
        
        for line in lines:
            if 'Commento:' in line:
                found_start = True
                # Prendi solo ciò che viene dopo "Commento:"
                parts = line.split('Commento:', 1)
                if len(parts) > 1 and parts[1].strip():
                    commentary_lines.append(parts[1].strip())
                continue
            
            if found_start:
                # Fermati se trovi marker di fine
                if any(marker in line for marker in ['FEN:', 'Valutazione:', '---']):
                    break
                if line.strip():
                    commentary_lines.append(line.strip())
        
        result = ' '.join(commentary_lines)
        
        # Se non abbiamo trovato nulla, usa tutto l'output
        if not result:
            result = output.strip()
        
        # Limita lunghezza
        if len(result) > 500:
            result = result[:497] + "..."
        
        return result
    
    def _fallback_commentary(self, position_data: Dict) -> str:
        """Commento di fallback se LLM non disponibile."""
        score = position_data.get('score', '0.00')
        pv = position_data.get('pv', '')
        
        try:
            score_val = float(score)
            if score_val > 1.0:
                return f"Il Bianco ha una posizione migliore (+{score}). La linea principale suggerisce: {pv}"
            elif score_val < -1.0:
                return f"Il Nero ha una posizione migliore ({score}). La linea principale suggerisce: {pv}"
            else:
                return f"Posizione bilanciata ({score}). Entrambi i lati hanno possibilità."
        except:
            return f"Valutazione: {score}. Continuazione consigliata: {pv}"


def generate_llm_commentary(fen: str, stockfish_analysis: Dict, 
                           model_path: Optional[str] = None) -> str:
    """
    Funzione di convenienza per generare commenti LLM.
    
    Args:
        fen: Posizione FEN
        stockfish_analysis: Analisi da Stockfish
        model_path: Percorso modello GGUF (opzionale)
        
    Returns:
        Commento in linguaggio naturale
    """
    generator = LLMCommentaryGenerator(model_path=model_path)
    
    # Combina dati
    position_data = {
        'fen': fen,
        **stockfish_analysis
    }
    
    return generator.generate_commentary(position_data)


if __name__ == "__main__":
    # Test
    test_data = {
        'fen': 'rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1',
        'score': '0.35',
        'pv': 'e5 Nf3 Nc6 Bb5',
        'is_mate': False
    }
    
    generator = LLMCommentaryGenerator()
    commentary = generator.generate_commentary(test_data)
    
    print("\n📝 Commento LLM:")
    print(commentary)
