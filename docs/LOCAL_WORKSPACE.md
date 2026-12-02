# Cartelle locali: ufficiale vs esperimenti

## Repository ufficiale (git + GitHub + Zenodo)

Usa **un solo clone** allineato a `main`:

```text
~/Projects/pal5-stream-ml-analysis/    # consigliato (dopo rename)
```

oppure, finché non rinomini la cartella:

```text
~/Projects/Milky-github/
```

Comandi tipici:

```bash
cd ~/Projects/pal5-stream-ml-analysis   # o Milky-github
git checkout main
git pull origin main
```

## Sandbox storica (non versionare su GitHub)

```text
~/Projects/Galaxy/
```

- Tentativi, Perlin, varianti AE/GMM, output pesanti.
- **Non** è la fonte di verità: il codice citabile è su GitHub.
- Opzionale: rinomina in `~/Projects/Galaxy-archive/` per chiarezza.

```bash
mv ~/Projects/Galaxy ~/Projects/Galaxy-archive
```

Non cancellare finché non sei sicuro di non servirti più di file non copiati in git.

## Dopo rename repository GitHub

```bash
cd ~/Projects/Milky-github
git remote set-url origin https://github.com/pfaz69/pal5-stream-ml-analysis.git
git fetch origin
cd ..
mv Milky-github pal5-stream-ml-analysis
```

Zenodo e il DOI **10.5281/zenodo.24753674** restano validi; GitHub reindirizza da `Milky` al nuovo nome.