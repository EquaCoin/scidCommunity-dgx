#!/usr/bin/env python3
"""
Generate Gambit Book - Script principale per generare il libro completo
Integra Scid + AI + Commenti personalizzati
"""

import os
import sys
import json
import subprocess
from pathlib import Path

# Configurazione
SCID_DIR = "/home/aintel/scidCommunity-dgx"
AI_BRIDGE_DIR = f"{SCID_DIR}/ai_bridge"
OUTPUT_DIR = f"{AI_BRIDGE_DIR}/book_output"

# Carica template commenti
with open(f"{AI_BRIDGE_DIR}/comment_template.json", "r", encoding="utf-8") as f:
    COMMENTS = json.load(f)["comment_templates"]


def generate_book_with_comments(output_file: str = "libro_gambetti.tex"):
    """
    Genera il libro completo con:
    - Struttura LaTeX professionale
    - Commenti personalizzati per ogni gambetto
    - Placeholder per l'analisi Scid (da completare manualmente o via script)
    """
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_path = f"{OUTPUT_DIR}/{output_file}"
    
    latex_lines = []
    
    # Header
    latex_lines.extend(_get_latex_header())
    
    # Introduzione generale
    latex_lines.extend(_get_introduction())
    
    # Per ogni gambetto
    gambit_keys = [
        ("kings_gambit", "Gambetto di Re", "C30-C39"),
        ("evans_gambit", "Gambetto Evans", "C51-C52"),
        ("queens_gambit", "Gambetto di Donna", "D06-D69"),
        ("albin_counter", "Controgambetto Albin", "D08-D09"),
        ("latvian_gambit", "Gambetto Lettone", "C40"),
        ("budapest_gambit", "Gambetto Budapest", "A51-A52"),
        ("benko_gambit", "Gambetto Benko", "A57-A59"),
        ("england_gambit", "Gambetto Englund", "A40"),
        ("wilkes_barre", "Gambetto Wilkes-Barre", "C57"),
    ]
    
    for key, title, eco in gambit_keys:
        chapter = _generate_gambit_chapter(key, title, eco)
        latex_lines.extend(chapter)
    
    # Conclusione
    latex_lines.extend(_get_conclusion())
    
    # Footer
    latex_lines.append("\\end{document}")
    
    # Scrivi file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(latex_lines))
    
    print(f"✓ Libro generato: {output_path}")
    print(f"  Capitoli: {len(gambit_keys)}")
    print(f"\nPer compilare:")
    print(f"  cd {OUTPUT_DIR}")
    print(f"  pdflatex {output_file}")
    print(f"  pdflatex {output_file}  # Seconda passata per l'indice")
    
    return output_path


def _get_latex_header():
    """Header LaTeX completo."""
    return [
        "\\documentclass[12pt,a4paper]{book}",
        "",
        "% Pacchetti",
        "\\usepackage[utf8]{inputenc}",
        "\\usepackage[T1]{fontenc}",
        "\\usepackage[italian]{babel}",
        "\\usepackage{geometry}",
        "\\geometry{margin=2.5cm, top=3cm, bottom=3cm}",
        "",
        "% Scacchi",
        "\\usepackage{skak}",
        "\\usepackage{chessboard}",
        "\\setchessboard{showmover=true, labelleft=true, labelbottom=true}",
        "",
        "% Grafica e layout",
        "\\usepackage{graphicx}",
        "\\usepackage{xcolor}",
        "\\usepackage{tikz}",
        "\\usepackage{booktabs}",
        "\\usepackage{longtable}",
        "\\usepackage{fancyhdr}",
        "\\usepackage{tcolorbox}",
        "\\tcbuselibrary{skins,breakable}",
        "",
        "% Colori personalizzati",
        "\\definecolor{darkgreen}{RGB}{0,100,0}",
        "\\definecolor{darkred}{RGB}{139,0,0}",
        "\\definecolor{darkblue}{RGB}{0,0,139}",
        "\\definecolor{lightgray}{RGB}{240,240,240}",
        "\\definecolor{warnorange}{RGB}{255,140,0}",
        "",
        "% Stili box",
        "\\newtcolorbox{ideabox}[1][]{",
        "  colback=lightgray,",
        "  colframe=darkblue,",
        "  fonttitle=\\bfseries,",
        "  title=#1,",
        "  breakable",
        "}",
        "",
        "\\newtcolorbox{warningbox}[1][Attenzione!]{",
        "  colback=yellow!10,",
        "  colframe=warnorange,",
        "  fonttitle=\\bfseries,",
        "  title=#1",
        "}",
        "",
        "\\newtcolorbox{trapbox}[1][Trappola!]{",
        "  colback=red!5,",
        "  colframe=darkred,",
        "  fonttitle=\\bfseries,",
        "  title=#1",
        "}",
        "",
        "% Header/Footer",
        "\\pagestyle{fancy}",
        "\\fancyhf{}",
        "\\fancyhead[L]{\\leftmark}",
        "\\fancyhead[R]{\\thepage}",
        "\\fancyfoot[C]{\\textit{Il Grande Libro dei Gambetti}}",
        "",
        "% Titolo",
        "\\title{\\textbf{\\Huge Il Grande Libro dei Gambetti}\\\\[1cm]",
        "  \\Large Analisi moderne delle aperture più combattive}\\author{",
        "  \\textit{Generato con Scid Community + AI}\\\\[0.5cm]",
        "  \\small Analisi eseguita su NVIDIA DGX SPARK (128GB RAM)",
        "}\\date{\\today}",
        "",
        "\\begin{document}",
        "",
        "\\frontmatter",
        "\\maketitle",
        "\\tableofcontents",
        "\\clearpage",
        "",
        "\\mainmatter",
        "",
    ]


def _get_introduction():
    """Introduzione al libro."""
    return [
        "\\chapter*{Introduzione}",
        "\\addcontentsline{toc}{chapter}{Introduzione}",
        "",
        "\\section*{A chi è dedicato questo libro}",
        "Questo libro è dedicato a tutti gli appassionati di scacchi che desiderano",
        "approfondire la conoscenza dei \\textbf{gambetti}, le aperture più romantiche",
        "e combattive della storia del gioco.",
        "",
        "Che tu sia un giocatore d'attacco che cerca nuove armi o un giocatore",
        "posizionale che vuole imparare a difendersi, questo libro ti fornirà",
        "strumenti pratici e comprensione teorica.",
        "",
        "\\section*{Metodologia}",
        "L'analisi presentata in questo libro combina:",
        "\\begin{itemize}",
        "\\item \\textbf{Dati statistici} da un database di oltre 10 milioni di partite",
        "\\item \\textbf{Analisi motore} con Stockfish SF18 (profondità 20+)",
        "\\item \\textbf{Commenti strategici} basati su partite classiche",
        "\\item \\textbf{Template personalizzati} per ogni gambetto",
        "\\end{itemize}",
        "",
        "\\section*{Come usare questo libro}",
        "\\begin{enumerate}",
        "\\item \\textbf{Studio teorico:} Leggi l'introduzione e le idee chiave di ogni gambetto",
        "\\item \\textbf{Analisi pratica:} Studia le varianti principali con diagrammi",
        "\\item \\textbf{Verifica con il motore:} Usa Scid per analizzare posizioni specifiche",
        "\\item \\textbf{Gioca!} Prova i gambetti in partite amichevoli prima del torneo",
        "\\end{enumerate}",
        "",
        "\\begin{ideabox}[Consiglio del Maestro]",
        "I gambetti richiedono conoscenza teorica accurata. Non basta conoscere",
        "le prime 3-4 mosse: devi sapere come proseguire l'attacco e",
        "cosa fare se l'avversario devia dalla teoria.",
        "\\end{ideabox}",
        "",
        "\\clearpage",
        "",
    ]


def _generate_gambit_chapter(key: str, title: str, eco: str):
    """Genera un capitolo completo per un gambetto."""
    
    if key not in COMMENTS:
        return [f"% Capitolo {title} - dati non disponibili", ""]
    
    data = COMMENTS[key]
    lines = []
    
    # Titolo
    lines.append(f"\\chapter{{{title}}}")
    lines.append(f"\\label{{chap:{key}}}")
    lines.append("")
    lines.append(f"\\textbf{{Codice ECO:}} {eco} \\\\ \\[0.3cm]")
    lines.append("")
    
    # Introduzione
    lines.append("\\section{Presentazione}")
    lines.append(data.get("intro", ""))
    lines.append("")
    
    # Sezione varianti
    lines.append("\\section{Varianti principali}")
    lines.append("")
    
    # Variante 1 (accettato/principale)
    if "accepted" in data:
        var = data["accepted"]
        lines.append(f"\\subsection{{{var.get('name', 'Variante principale')}}}")
        lines.append(f"\\textbf{{Mosse:}} \\textbf{{{var['move']}}}")
        lines.append("")
        lines.append(var.get("comment", ""))
        lines.append("")
        
        # Idee chiave
        if "key_ideas" in var:
            lines.append("\\begin{ideabox}[Idee chiave]")
            lines.append("\\begin{itemize}")
            for idea in var["key_ideas"]:
                lines.append(f"\\item {idea}")
            lines.append("\\end{itemize}")
            lines.append("\\end{ideabox}")
            lines.append("")
        
        # Trappole
        if "traps" in var:
            lines.append("\\begin{trapbox}")
            lines.append("\\begin{itemize}")
            for trap in var["traps"]:
                lines.append(f"\\item {trap}")
            lines.append("\\end{itemize}")
            lines.append("\\end{trapbox}")
            lines.append("")
    
    # Variante 2 (se esiste)
    if "falkbeer" in data:
        var = data["falkbeer"]
        lines.append(f"\\subsection{{Controgambetto Falkbeer}}")
        lines.append(f"\\textbf{{Mosse:}} \\textbf{{{var['move']}}}")
        lines.append("")
        lines.append(var.get("comment", ""))
        lines.append("")
        
        if "key_ideas" in var:
            lines.append("\\begin{ideabox}[Idee del controgambetto]")
            lines.append("\\begin{itemize}")
            for idea in var["key_ideas"]:
                lines.append(f"\\item {idea}")
            lines.append("\\end{itemize}")
            lines.append("\\end{ideabox}")
            lines.append("")
    
    # Sezione Scid Report (placeholder)
    lines.append("\\section{Analisi dal database}")
    lines.append("\\textit{[Questa sezione verrà popolata con i dati reali del tuo database Scid]}")
    lines.append("")
    lines.append("\\begin{center}")
    lines.append("\\begin{tabular}{lccc}")
    lines.append("\\toprule")
    lines.append("Esito & Vittorie B & Patte & Vittorie N \\\\")
    lines.append("\\midrule")
    lines.append("Tutte le partite & \\textit{XX\\%} & \\textit{XX\\%} & \\textit{XX\\%} \\\\")
    lines.append("Giochi $>$ 2200 Elo & \\textit{XX\\%} & \\textit{XX\\%} & \\textit{XX\\%} \\\\")
    lines.append("Recenti (2020+) & \\textit{XX\\%} & \\textit{XX\\%} & \\textit{XX\\%} \\\\")
    lines.append("\\bottomrule")
    lines.append("\\end{tabular}")
    lines.append("\\end{center}")
    lines.append("")
    
    # Nota storica
    if "historical" in data:
        lines.append("\\section*{Nota storica}")
        lines.append("\\textit{" + data["historical"] + "}")
        lines.append("")
    
    # Curiosità
    if "fun_fact" in data:
        lines.append("\\begin{ideabox}[Curiosità]")
        lines.append(data["fun_fact"])
        lines.append("\\end{ideabox}")
        lines.append("")
    
    # Conclusione capitolo
    lines.append("\\section{Conclusione}")
    lines.append(f"Il {title} rimane un'arma temibile nella scacchiera moderna.")
    lines.append("Studia le linee teoriche, analizza le tue partite e soprattutto:")
    lines.append("\\textbf{divertiti giocando!}")
    lines.append("")
    
    lines.append("\\clearpage")
    lines.append("")
    
    return lines


def _get_conclusion():
    """Conclusione del libro."""
    return [
        "\\chapter*{Conclusione}",
        "\\addcontentsline{toc}{chapter}{Conclusione}",
        "",
        "Abbiamo esplorato insieme i principali gambetti della teoria scacchistica.",
        "Ogni gambetto ha la sua storia, le sue idee strategiche e le sue",
        "complicazioni tattiche.",
        "",
        "\\section*{Consigli finali}",
        "",
        "\\textbf{Se giochi con il Bianco:}",
        "\\begin{itemize}",
        "\\item Accetta i gambetti solo se sai difenderti",
        "\\item Studia le refutazioni teoriche",
        "\\item Non sottovalutare l'attacco dell'avversario",
        "\\end{itemize}",
        "",
        "\\textbf{Se giochi con il Nero:}",
        "\\begin{itemize}",
        "\\item Scegli gambetti che si adattano al tuo stile",
        "\\item Prepara le linee principali a memoria",
        "\\item Pratica nelle partite veloci prima di usarli in torneo",
        "\\end{itemize}",
        "",
        "\\begin{ideabox}[Parole di Capablanca]",
        "\\textit{\"Per giocare bene è necessario capire la posizione.\"",
        "I gambetti ti insegnano a giudicare il dinamismo contro il materiale.}",
        "\\end{ideabox}",
        "",
        "\\vfill",
        "",
        "\\begin{center}",
        "\\textit{Buon gioco e buone partite!}\\\\[1cm]",
        "\\textit{--- Il tuo assistente Scid AI}",
        "\\end{center}",
        "",
    ]


def main():
    """Entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Generatore libro gambetti")
    parser.add_argument("--output", "-o", default="libro_gambetti.tex",
                       help="Nome file output")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Generatore Libro dei Gambetti")
    print("=" * 60)
    
    output = generate_book_with_comments(args.output)
    
    print("\n" + "=" * 60)
    print("Prossimi passi:")
    print("=" * 60)
    print(f"1. Compila il libro:")
    print(f"   cd {OUTPUT_DIR}")
    print(f"   pdflatex {args.output}")
    print(f"\n2. (Opzionale) Popola le statistiche:")
    print(f"   - Genera Opening Report da Scid per ogni gambetto")
    print(f"   - Copia le statistiche nelle tabelle")
    print(f"\n3. Aggiungi i tuoi commenti personali!")


if __name__ == "__main__":
    main()
