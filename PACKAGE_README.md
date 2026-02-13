# 📦 Pacchetti di Installazione

Questo documento descrive i vari metodi per installare Scid Community DGX SPARK Edition.

---

## 🚀 Metodi di Installazione

### 1️⃣ Script di Installazione Automatica (Consigliato)

Il metodo più semplice e flessibile:

```bash
# Clona il repository
git clone https://github.com/tuo-username/scidCommunity-dgx.git
cd scidCommunity-dgx

# Installazione base
./install.sh

# Installazione completa (con AI e libri)
./install.sh --with-ai --with-books
```

**Vantaggi:**
- ✅ Compila automaticamente sul tuo sistema
- ✅ Configura i path correttamente
- ✅ Opzioni modulari (AI, libri)
- ✅ Crea launcher desktop

---

### 2️⃣ Makefile

Per chi preferisce usare make:

```bash
# Build base
make build

# Installazione completa
make ai
make books

# O tutto insieme
make build ai books

# Test
make test

# Pulizia
make clean
```

---

### 3️⃣ Pacchetto Debian (.deb)

Per distribuzioni Debian/Ubuntu compatibili:

```bash
# Crea il pacchetto
./create-deb.sh

# Installa
sudo dpkg -i scid-community-dgx_5.1.2-dgx_arm64.deb

# Installa dipendenze mancanti
sudo apt-get install -f

# Avvia
scid-community-dgx
```

**Requisiti per creare il .deb:**
- dpkg-deb
- Tutti i tool di build

---

### 4️⃣ Manuale (Avanzato)

Se preferisci il controllo totale:

```bash
# 1. Clona
git clone https://github.com/tuo-username/scidCommunity-dgx.git
cd scidCommunity-dgx

# 2. Compila
./dgx-spark-port/build_dgx_spark.sh

# 3. Setup AI (opzionale)
python3 -m venv ~/scid-ai-env
source ~/scid-ai-env/bin/activate
pip install -r requirements.txt

# 4. Avvia
./scidCommunity
```

---

## 📋 Requisiti per Tutti i Metodi

### Hardware
- **CPU:** ARM64 (aarch64) - Ottimizzato per DGX SPARK
- **RAM:** Minimo 4GB, Consigliato 8GB+, Ottimale 32GB+
- **Spazio:** ~5GB per installazione completa

### Software
- **OS:** Ubuntu 22.04 LTS ARM64 o compatibile
- **Dipendenze:**
  ```bash
  sudo apt-get update
  sudo apt-get install -y build-essential cmake tcl-dev tk-dev \
      python3-venv python3-pip texlive-base pandoc
  ```

---

## 🎯 Cosa Viene Installato

### Installazione Base
- Scid Community compilato
- File Tcl/Tk necessari
- Documentazione
- Launcher desktop

### Con --with-ai
- Ambiente Python isolato (venv)
- PyTorch, python-chess, pandas
- Integrazione Stockfish

### Con --with-books
- Template LaTeX
- Libri PDF dei gambetti generati

---

## 🔧 Risoluzione Problemi

### "Command not found"
```bash
# Aggiungi ai PATH
export PATH="$HOME/scidCommunity-dgx:$PATH"
```

### Dipendenze mancanti
```bash
# Debian/Ubuntu
sudo apt-get install -f

# O manualmente
sudo apt-get install tcl tk python3 python3-venv
```

### Permessi
```bash
# Se necessario
chmod +x install.sh create-deb.sh
chmod +x dgx-spark-port/build_dgx_spark.sh
```

---

## 📊 Confronto Metodi

| Metodo | Difficoltà | Tempo | Flessibilità | Distribuzione |
|--------|-----------|-------|--------------|---------------|
| install.sh | ⭐ Facile | ~10min | ⭐⭐⭐ Alta | Sviluppo |
| Makefile | ⭐⭐ Media | ~10min | ⭐⭐⭐ Alta | Sviluppo |
| .deb | ⭐⭐ Media | ~5min | ⭐⭐ Media | Produzione |
| Manuale | ⭐⭐⭐ Difficile | ~20min | ⭐⭐⭐⭐ Massima | Esperti |

---

## 💡 Consigli

- **Sviluppo:** Usa `make build` + `make ai`
- **Distribuzione:** Crea il `.deb` con `./create-deb.sh`
- **Utenti finali:** Fornisci lo script `install.sh`

---

Per problemi o domande, consulta il README principale o apri un issue su GitHub.
