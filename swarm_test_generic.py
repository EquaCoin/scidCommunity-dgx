#!/usr/bin/env python3
"""
Test generico Swarm Agents - Può essere usato per QUALSIASI task!
Non è limitato agli scacchi.
"""

import sys
sys.path.insert(0, '/home/aintel/scidCommunity-dgx')

from swarm_orchestrator import SwarmOrchestrator


def test_swarm_generic(task: str, context: str = ""):
    """
    Testa lo swarm con un task generico.
    
    Args:
        task: Descrizione del task (es. "Spiega la relatività ristretta")
        context: Contesto aggiuntivo (es. "per un bambino di 10 anni")
    """
    print("=" * 70)
    print("🐝 SWARM AGENTS - Test Generico")
    print("=" * 70)
    print(f"\n📝 Task: {task}")
    if context:
        print(f"📋 Contesto: {context}")
    print()
    
    swarm = SwarmOrchestrator()
    
    # Task per ogni agente
    tasks = {
        "researcher": f"""Ricerca informazioni su: {task}
{context}

Fornisci:
1. Definizioni chiave
2. Concetti fondamentali
3. Dati/interessanti
4. Contesto storico/scientifico

Rispondi in italiano, 4-5 frasi informative.""",

        "analyst": f"""Analizza approfonditamente: {task}
{context}

Spiega:
1. Come funziona
2. Perché è importante
3. Applicazioni pratiche
4. Connessioni con altri concetti

Analisi dettagliata ma accessibile, 4-5 frasi.""",

        "coder": f"""Approccia {task} da un punto di vista tecnico/strutturato.
{context}

Descrivi:
1. I componenti/elementi chiave
2. La logica o il meccanismo
3. Formule o principi (se applicabili)
4. Passaggi sequenziali

Spiegazione tecnica precisa, 4-5 frasi.""",
    }
    
    print("🚀 Avvio agenti in parallelo...")
    print()
    
    # Esegui agenti in parallelo
    results = {}
    import concurrent.futures
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        future_to_agent = {
            executor.submit(swarm._call_agent, agent, prompt): agent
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
    
    # Mostra risultati individuali
    print("\n" + "=" * 70)
    print("📊 RISULTATI AGENTI:")
    print("=" * 70)
    
    for agent, result in results.items():
        print(f"\n🔸 {agent.upper()}:")
        print("-" * 50)
        print(result[:300] + "..." if len(result) > 300 else result)
    
    # Sintesi finale
    print("\n" + "=" * 70)
    print("📝 SINTESI FINALE (Orchestratore):")
    print("=" * 70)
    
    synthesis_prompt = f"""Sintetizza queste tre analisi in una risposta unica e coerente.

Task originale: {task}
{context}

DATI (Researcher):
{results.get('researcher', 'N/A')}

ANALISI (Analyst):
{results.get('analyst', 'N/A')}

APPROCCIO TECNICO (Coder):
{results.get('coder', 'N/A')}

Scrivi una sintesi di 4-5 frasi che combini i punti salienti.
Non citare le fonti, non usare elenchi, scrivi fluido in italiano.

Sintesi:"""

    final = swarm._call_agent("orchestrator", synthesis_prompt, timeout=45)
    print(f"\n{final}\n")
    print("=" * 70)


def interactive_mode():
    """Modalità interattiva per testare vari task."""
    print("\n" + "=" * 70)
    print("🎮 MODALITÀ INTERATTIVA SWARM")
    print("=" * 70)
    print("\nInserisci un task per lo swarm (o 'quit' per uscire):")
    print("Esempi:")
    print('  - "Spiega la teoria della relatività"')
    print('  - "Come funziona un motore elettrico"')
    print('  - "Crea un piano di studio per Python"')
    print('  - "Analizza i pro e contro delle energie rinnovabili"')
    print()
    
    while True:
        task = input("\n📝 Task: ").strip()
        if task.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Arrivederci!")
            break
        
        if not task:
            continue
            
        context = input("📋 Contesto (opzionale, premi Enter per saltare): ").strip()
        
        try:
            test_swarm_generic(task, context)
        except Exception as e:
            print(f"\n❌ Errore: {e}")
            print("Verifica che i server siano attivi sulle porte 8084-8086")


def demo_chess():
    """Demo con analisi scacchistica."""
    print("\n" + "=" * 70)
    print("♟️ DEMO: Analisi Scacchistica")
    print("=" * 70)
    
    swarm = SwarmOrchestrator()
    
    # Posizione interessante: Sacrificio di donna del famoso "Immortal Game"
    fen = "r1bk3r/p2pBpNp/n4n2/1p1NP2P/6P1/3P4/P1P1K3/q5Q1 b - - 0 23"
    score = "-3.5"
    pv = "Qxg1+"
    
    print(f"\nPosizione: Immortal Game (Anderssen vs Kieseritzky, 1851)")
    print(f"FEN: {fen}")
    print(f"Mossa: {pv} (SACRIFICIO DELLA DONNA!)")
    print()
    
    # Usa swarm_orchestrate direttamente
    print("🐆 Analisi Swarm in corso...")
    results = swarm.orchestrate_chess_analysis(fen, score, pv)
    
    print("\n📊 Risultati:")
    for agent, result in results.items():
        print(f"\n{agent.upper()}:")
        print(f"  {result[:200]}...")
    
    print("\n🎭 Sintesi finale...")
    final = swarm.synthesize_final_commentary(fen, score, pv, results)
    
    print("\n" + "=" * 70)
    print("📝 COMMENTO FINALE:")
    print("=" * 70)
    print(final)
    print("=" * 70)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--interactive" or sys.argv[1] == "-i":
            interactive_mode()
        elif sys.argv[1] == "--demo" or sys.argv[1] == "-d":
            demo_chess()
        elif sys.argv[1] == "--test" or sys.argv[1] == "-t":
            # Test rapido con task di esempio
            test_swarm_generic(
                "Spiega la meccanica quantistica",
                "in modo semplice, come se parlassi a un liceale"
            )
        else:
            # Task dalla riga di comando
            task = " ".join(sys.argv[1:])
            test_swarm_generic(task)
    else:
        # Default: test generico
        print("Uso:")
        print("  python3 swarm_test_generic.py --interactive    # Modalità interattiva")
        print("  python3 swarm_test_generic.py --demo          # Demo scacchi")
        print("  python3 swarm_test_generic.py --test          # Test rapido")
        print("  python3 swarm_test_generic.py 'tuo task qui'  # Task specifico")
        print()
        print("Avvio test di default...")
        test_swarm_generic(
            "Come funziona l'intelligenza artificiale generativa",
            "spiega a un manager non tecnico"
        )
