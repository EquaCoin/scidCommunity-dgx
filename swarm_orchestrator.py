#!/usr/bin/env python3
"""
Swarm Agents Orchestrator per Scid Chess Analysis
Coordina multipli agenti LLM in parallelo per analisi scacchistiche avanzate
"""

import concurrent.futures
import json
import urllib.request
from typing import Dict, List, Optional


class SwarmOrchestrator:
    """
    Orchestratore che coordina agenti specialisti per task complessi.
    
    Architettura:
    - Orchestratore (Qwen 3B): Riceve task, decompone, coordina
    - Researcher (Nemotron 4B): Ricerca info, dati storici
    - Analyst (Qwen 32B): Analisi profonda, valutazione
    - Coder (CodeLlama 7B): Generazione codice, parsing
    - Writer (Qwen 7B): Sintesi finale, formattazione
    """
    
    AGENTS = {
        "orchestrator": {"port": 8084, "name": "Qwen 3B", "role": "Coordination"},
        "researcher": {"port": 8085, "name": "Nemotron 4B", "role": "Research"},
        "analyst": {"port": 8081, "name": "Qwen 32B", "role": "Deep Analysis"},
        "coder": {"port": 8086, "name": "CodeLlama 7B", "role": "Coding"},
        # "writer": {"port": 8087, "name": "Qwen 7B", "role": "Writing"},
    }
    
    def __init__(self):
        self.base_url = "http://localhost:{port}/v1/chat/completions"
    
    def _call_agent(self, agent: str, prompt: str, timeout: int = 60) -> str:
        """Chiama un singolo agente."""
        if agent not in self.AGENTS:
            return f"[Errore: Agente {agent} non trovato]"
        
        port = self.AGENTS[agent]["port"]
        url = self.base_url.format(port=port)
        
        try:
            data = json.dumps({
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7,
                "max_tokens": 300,
                "stream": False
            }).encode()
            
            req = urllib.request.Request(
                url, data=data,
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                result = json.loads(resp.read().decode())
                return result['choices'][0]['message']['content'].strip()
                
        except Exception as e:
            return f"[Errore {agent}: {str(e)}]"
    
    def orchestrate_chess_analysis(self, fen: str, score: str, pv: str) -> Dict[str, str]:
        """
        Esegue analisi scacchistica parallela con multipli agenti.
        
        Args:
            fen: Posizione FEN
            score: Valutazione Stockfish
            pv: Mossa principale
            
        Returns:
            Dict con risultati di ogni agente
        """
        print("🐝 Swarm Analysis iniziata...")
        print(f"   Posizione: {fen[:50]}...")
        print(f"   Mossa: {pv}")
        print()
        
        # Definisci task per ogni agente
        tasks = {
            "researcher": f"""Ricerca informazioni sulla posizione scacchistica FEN: {fen}
Mossa consigliata: {pv}

Fornisci:
1. Contesto storico (se famosa apertura)
2. Nomi delle aperture/variazioni
3. Giocatori famosi che hanno usato questa linea
4. Idee strategiche generali

Rispondi in italiano, 3-4 frasi concise.""",

            "analyst": f"""Analizza questa posizione scacchistica:
FEN: {fen}
Valutazione: {score}
Mossa principale: {pv}

Spiega:
1. Perché {pv} è la mossa migliore
2. Quali minacce crea
3. Quali piani segue
4. Possibili varianti

Commento da Maestro di Scacchi, 3-4 frasi.""",

            "coder": f"""Analizza la notazione scacchistica:
FEN: {fen}
PV (variazione principale): {pv}

Descrivi:
1. La mossa {pv} in termini tecnici
2. Quali pezzi si muovono e dove
3. Controllo del centro e sviluppo
4. Aspetti tattici rilevanti

Spiegazione tecnica precisa, 3-4 frasi.""",
        }
        
        # Esegui in parallelo
        results = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            future_to_agent = {
                executor.submit(self._call_agent, agent, prompt): agent
                for agent, prompt in tasks.items()
            }
            
            for future in concurrent.futures.as_completed(future_to_agent):
                agent = future_to_agent[future]
                try:
                    result = future.result()
                    results[agent] = result
                    print(f"   ✅ {agent.capitalize()} completato")
                except Exception as e:
                    results[agent] = f"[Errore: {e}]"
                    print(f"   ❌ {agent.capitalize()} fallito")
        
        return results
    
    def synthesize_final_commentary(self, fen: str, score: str, pv: str, 
                                     agent_results: Dict[str, str]) -> str:
        """
        Sintetizza i risultati degli agenti in un commento finale coerente.
        Usa l'orchestratore (Qwen 3B) per aggregare.
        """
        print("\n📝 Sintesi finale in corso...")
        
        synthesis_prompt = f"""Sei un Maestro di Scacchi. Sintetizza queste analisi in un commento unico e coerente.

Posizione: {fen}
Valutazione: {score}
Mossa: {pv}

ANALISI STORICA (Researcher):
{agent_results.get('researcher', 'N/A')}

ANALISI TATTICA (Analyst):
{agent_results.get('analyst', 'N/A')}

ANALISI TECNICA (Coder):
{agent_results.get('coder', 'N/A')}

Scrivi un commento scacchistico naturale di 3-4 frasi che combini i punti salienti.
Non citare le fonti, non usare elenchi, scrivi in italiano fluido.

Commento:"""

        return self._call_agent("orchestrator", synthesis_prompt, timeout=45)


def test_swarm():
    """Test dello swarm con una posizione."""
    print("=" * 70)
    print("🧪 TEST SWARM AGENTS")
    print("=" * 70)
    print()
    
    swarm = SwarmOrchestrator()
    
    # Test position
    fen = "r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4"
    score = "+0.35"
    pv = "d3"
    
    # Esegui analisi swarm
    results = swarm.orchestrate_chess_analysis(fen, score, pv)
    
    # Sintesi finale
    final = swarm.synthesize_final_commentary(fen, score, pv, results)
    
    print("\n" + "=" * 70)
    print("📝 COMMENTO FINALE SWARM:")
    print("=" * 70)
    print(final)
    print("=" * 70)


if __name__ == "__main__":
    test_swarm()
