# Pubblicazione su GitHub - Guida Rapida

## 📋 Prerequisiti

- Account GitHub: https://github.com/join
- Git configurato con username e email
- Repository vuoto creato su GitHub

## 🚀 Step-by-Step

### 1. Configura Git (se non già fatto)

```bash
git config --global user.name "Il Tuo Nome"
git config --global user.email "tua.email@example.com"
```

### 2. Vai nella cartella del progetto

```bash
cd ~/scidCommunity-dgx
```

### 3. Verifica stato

```bash
git status
```

### 4. Aggiungi tutti i file

```bash
git add -A
```

### 5. Crea il commit

```bash
git commit -m "Release v5.3.0 - DGX SPARK Edition with Triple LLM"
```

### 6. Collega a GitHub

**Sostituisci `TUO_USERNAME` con il tuo username GitHub:**

```bash
git remote add origin https://github.com/TUO_USERNAME/scidCommunity-dgx.git
```

### 7. Push sul repository

```bash
git branch -M main
git push -u origin main
```

### 8. Verifica

Vai su `https://github.com/TUO_USERNAME/scidCommunity-dgx` e verifica che i file siano stati caricati.

---

## 🔐 Autenticazione

Se ti chiede username e password:
- **Username**: il tuo username GitHub
- **Password**: usa un **Personal Access Token** (non la password dell'account)

### Creare un Personal Access Token

1. Vai su GitHub → Settings → Developer settings → Personal access tokens
2. Clicca "Generate new token (classic)"
3. Dai un nome (es: "ScidCommunity Upload")
4. Seleziona lo scope "repo" (per accesso ai repository)
5. Genera e copia il token
6. Usa il token come password quando richiesto

---

## 📁 Cosa è stato preparato

### File creati per la pubblicazione:
- ✅ `README.md` - Documentazione completa per GitHub
- ✅ `.gitignore` - Esclude file temporanei, modelli LLM, build
- ✅ `DESKTOP_ICONS_FIX.md` - Soluzione problemi Ubuntu 24.04
- ✅ Documentazione aggiornata

### File esclusi dal repository (via .gitignore):
- Modelli LLM (*.gguf, ~66GB)
- File di build (*.o, bin/)
- File temporanei e log
- Database scacchistici grandi

---

## 🆘 Troubleshooting

### "remote already exists"
```bash
git remote remove origin
git remote add origin https://github.com/TUO_USERNAME/scidCommunity-dgx.git
```

### "failed to push some refs"
```bash
git pull origin main --rebase
git push origin main
```

### "Permission denied"
Verifica di aver usato il Personal Access Token come password, non la password di GitHub.

---

## ✅ Post-Pubblicazione

Dopo il push, configura il repository su GitHub:

1. **Aggiungi topics** (tag):
   - `chess`, `scid`, `ai`, `llm`, `nvidia-dgx`, `arm64`, `chess-database`

2. **Aggiungi descrizione**:
   "SCID Chess Database optimized for NVIDIA DGX SPARK with AI/LLM integration"

3. **Aggiungi README** (già incluso)

4. **Crea una Release** (opzionale):
   - Tag: `v5.3.0`
   - Title: "DGX SPARK Edition - Triple LLM"

---

**Hai completato la preparazione! 🎉**

Esegui i comandi sopra per pubblicare su GitHub.
