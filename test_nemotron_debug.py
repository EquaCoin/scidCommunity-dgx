#!/usr/bin/env python3
"""
Test Nemotron 30B con DEBUG MODE attivo.
Mostra la risposta completa (con thinking) per analisi.
"""

import sys
sys.path.insert(0, '/home/aintel/scidCommunity-dgx')

from ai_bridge.llm_commentary import LLMCommentaryGenerator, generate_llm_commentary

# Test position
position_data = {
    'fen': 'r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4',
    'score': '+0.35',
    'pv': 'd3',
    'is_mate': False,
    'mate_in': None,
    'stockfish_analysis': 'Best: d3 (supports center, prepares O-O)'
}

print("=" * 70)
print("🧪 TEST NEMOTRON 30B - DEBUG MODE")
print("=" * 70)
print()
print("Debug mode ATTIVO: vedrai RAW + FILTERED output")
print()

# Test con debug=True
generator = LLMCommentaryGenerator(model_key="nemotron30b", debug=True)
result = generator.generate_commentary(position_data)

print()
print("=" * 70)
print("📊 STATISTICHE:")
print("=" * 70)
print(f"Lunghezza risposta totale: {len(result)} caratteri")
print()
print("📝 LOG salvato in: /tmp/nemotron_debug.log")
print()
print("Per vedere tutti i log passati:")
print("   cat /tmp/nemotron_debug.log")
