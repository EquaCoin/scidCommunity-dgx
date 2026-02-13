# Fix Icone Desktop - Ubuntu 24.04 / NVIDIA DGX OS 7

## Problema
Su Ubuntu 24.04 con GNOME 46, le icone `.desktop` sul Desktop appaiono come "untrusted" e non mostrano l'opzione "Allow Launching" nel menu contestuale.

## Soluzione

Il problema è causato dai **permessi troppo ampi** sulla cartella Desktop e sui file `.desktop`. GNOME 46 considera "untrusted" i file che hanno permessi di lettura/esecuzione per gruppo o altri utenti.

### Comando corretto

```bash
chmod 700 ~/Desktop
chmod u+x ~/Desktop/*.desktop
```

### Spiegazione

- `chmod 700 ~/Desktop` - Rimuove tutti i permessi per gruppo e altri sulla cartella Desktop (solo owner ha accesso)
- `chmod u+x ~/Desktop/*.desktop` - Conferma che i file .desktop sono eseguibili per l'owner

### Verifica

Dopo aver applicato i comandi:

```bash
ls -ld ~/Desktop
# dovrebbe mostrare: drwx------

ls -la ~/Desktop/*.desktop
# dovrebbe mostrare: -rwx------ (o simili, senza permessi per gruppo/altri)
```

### Note

- Questo comportamento è specifico di **GNOME 46** su **Ubuntu 24.04 LTS**
- Non è un bug di NVIDIA DGX OS, ma una caratteristica di sicurezza di GNOME
- Funziona anche su altre distribuzioni con GNOME 46+

## Alternative (se il fix non funziona)

1. **Menu Applicazioni**: Activities → cerca "ScidCommunity"
2. **Script .sh**: `~/Desktop/Avvia-ScidCommunity-DGX-Rapido.sh`
3. **Terminale**: `~/scidCommunity-dgx/scidCommunity-quick.sh`
