# Allineare `~/Projects/Galaxy` con GitHub

Questa guida serve quando il lavoro **significativo** è in una cartella locale non ancora (o solo in parte) collegata a git/GitHub.

## Cosa c’è oggi su GitHub (`main`)

File versionati (snapshot tipico):

- `autoencoder_3b.py`, `interpolate5D_GMM_sliders_3.py`, `interpolate_stream.py`, `visualize_6.py`
- `PII/Pal5.h5`, `LICENSE`, `README.md`

**Non** su `main` (solo branch/PR documentazione): `CITATION.cff`, `.zenodo.json`, `requirements.txt`, `docs/`.

**Note da gap noti:**

- `interpolate_stream.py` importa `open_data` → modulo **assente** sul repo.
- `autoencoder_3b.py` può riferirsi a `PII/Pal5_err.h5` → file **non** caricato.
- `autoencoder_3d.py` esisteva in passato ed è stato **rimosso** da git.

## Cosa **non** posso fare da Cloud Agent da solo

L’agente **non vede** `~/Projects/Galaxy` sul tuo PC. Per un confronto file-per-file serve uno di questi passaggi **da parte tua**.

---

## Percorso consigliato (in ordine)

### Passo 1 — Inventario locale (5 minuti)

Sul tuo computer:

```bash
mkdir -p ~/Projects/Milky-github
git clone https://github.com/pfaz69/Milky.git ~/Projects/Milky-github
cd ~/Projects/Milky-github
git fetch origin
# opzionale: documentazione in PR
git checkout cursor/readme-zenodo-rebrand-ce12
```

Poi, dalla cartella del clone (dopo aver mergiato la PR con lo script, o copiando `scripts/local_github_audit.sh`):

```bash
export LOCAL_DIR="$HOME/Projects/Galaxy"
export GITHUB_CLONE="$HOME/Projects/Milky-github"
bash scripts/local_github_audit.sh
```

Allega in chat il file `local_github_audit.txt` (o apri **Cursor** con workspace = cartella `Galaxy` e riavvia l’agente).

### Passo 2 — Decidere cosa è “significativo”

Suggerimento per non inquinare il repo con tentativi falliti:

| Destinazione | Contenuto |
|--------------|-----------|
| **Root / `src/`** | Script usati per paper/bandi, riproducibili, con README |
| **`archive/` o `experiments/`** | Tentativi falliti (opzionale: fuori da Zenodo; puoi `.gitignore` se enormi) |
| **Non committare** | Output `AE_results/`, notebook giganti, HDF5 duplicati, chiavi |

L’agente può aiutarti a classificare **dopo** l’inventario.

### Passo 3 — Una sola “fonte di verità” git

Se `~/Projects/Galaxy` **non** è un repo git:

```bash
cd ~/Projects/Galaxy
git init
git remote add origin https://github.com/pfaz69/Milky.git
git fetch origin
git checkout -b sync-from-local main   # o merge manuale
```

Se è già git ma remoto diverso / sporco:

```bash
cd ~/Projects/Galaxy
git remote -v
git status
```

Spesso conviene: **clone pulito** `Milky-github` + copiare dentro solo i file scelti + commit.

### Passo 4 — Push controllato

```bash
cd ~/Projects/Milky-github   # clone aggiornato
git checkout -b sync/galaxy-$(date +%Y%m)
# copia i file significativi da Galaxy, es.:
# rsync -av --exclude '.venv' --exclude 'AE_results' \
#   ~/Projects/Galaxy/ ./ --dry-run   # prima dry-run
git add -A
git status
git commit -m "sync: import significant scripts from local Galaxy tree"
git push -u origin sync/galaxy-...
```

Apri una **Pull Request** su GitHub e fai revisione (anche con agente sui diff).

### Passo 5 — Mergiare documentazione + Zenodo

1. Mergiare PR #1 (README, Zenodo, `CITATION.cff`)
2. Mergiare PR di sync
3. Rinominare repo se vuoi (`pal5-stream-ml-analysis`)
4. Release `v1.0.0` → Zenodo DOI

---

## Aprire il progetto locale in Cursor (miglior opzione)

1. **File → Open Folder** → `~/Projects/Galaxy` (o il clone `Milky-github` dopo sync).
2. Avvia un **Cloud Agent** o Agent locale sullo stesso workspace.
3. Chiedi: *“confronta tutto con origin/main e proponi PR”*.

Così l’agente ha accesso diretto ai file.

---

## Cosa chiedere all’agente nel messaggio successivo

Esempio:

> Ecco `local_github_audit.txt`. Classifica i .py locali in: keep / archive / ignore. Allinea le versioni più recenti dei 4 script principali. Aggiungi `open_data.py` se manca. Proponi struttura `experiments/`.