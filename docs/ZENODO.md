# Archiviazione su Zenodo e DOI

Questa guida collega il repository GitHub a [Zenodo](https://zenodo.org) per ottenere un **DOI persistente** da citare in documentazione CNR (relazioni scientifiche, bandi, piani di lavoro).

## Nome repository consigliato

Prima di archiviare, rinomina il repository da **Milky** a:

**`pal5-stream-ml-analysis`**

URL atteso: `https://github.com/pfaz69/pal5-stream-ml-analysis`

### Rinomina su GitHub

1. Apri **Settings** del repository su GitHub.
2. Sezione **General** → **Repository name**.
3. Imposta `pal5-stream-ml-analysis` e conferma.

GitHub reindirizza automaticamente i vecchi link. Aggiorna eventuali fork o cloni locali:

```bash
git remote set-url origin https://github.com/pfaz69/pal5-stream-ml-analysis.git
```

## Collegamento GitHub ↔ Zenodo

1. Accedi a [Zenodo](https://zenodo.org) con l’account **GitHub** (stesso proprietario del repo).
2. Profilo Zenodo → **GitHub** → **Connect** e autorizza.
3. Nella lista repository, attiva **`pal5-stream-ml-analysis`** (dopo la rinomina; se il nome è ancora `Milky`, attiva quello e Zenodo seguirà il redirect dopo il rename).
4. Zenodo archivia **solo le release GitHub**, non ogni push.

## Prima release (genera il DOI)

1. Completa metadati in `.zenodo.json` (ORCID, affiliazione CNR esatta, comunità Zenodo se richiesta dal bando).
2. Su GitHub: **Releases** → **Draft a new release**.
3. Tag consigliato: `v1.0.0` (allineato a `CITATION.cff`).
4. Titolo release: es. `v1.0.0 — Initial documented release`.
5. Pubblica la release.

Entro pochi minuti Zenodo crea un record e assegna un DOI del tipo `10.5281/zenodo.1234567`.

## Aggiornare citazione nel repository

1. Apri il record Zenodo → copia il **DOI**.
2. In `CITATION.cff`, sostituisci `10.5281/zenodo.ZENODO_PLACEHOLDER` con il DOI reale.
3. Nel `README.md`, sostituisci il placeholder nella sezione **Citation**.
4. Commit, nuova release (`v1.0.1` o patch) se il bando richiede che il DOI punti a una versione archiviata specifica.

## Cosa citare in un bando CNR (esempio)

**Inglese (software):**

> Fazzini, P. (2026). *pal5-stream-ml-analysis: Palomar 5 stellar stream analysis with GMM and autoencoders* (Version 1.0.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.XXXXXXX

**Italiano (bando / relazione):**

> Fazzini P., *pal5-stream-ml-analysis — Analisi del flusso stellare Palomar 5 con modelli GMM e autoencoder*, software di ricerca (v1.0.0), depositato su Zenodo, DOI: 10.5281/zenodo.XXXXXXX, licenza GPL-3.0.

Zenodo genera anche un **export BibTeX** dal record: utile per LaTeX e gestori bibliografici.

## Versioni successive

Ogni nuova **release GitHub** crea una **nuova versione** Zenodo (nuovo DOI di versione). Il DOI **concettuale** (root) resta quello indicato da Zenodo come “all versions” — usa quello per citazioni generiche al software, e il DOI di versione quando il bando chiede la build esatta.

## Checklist

- [ ] Repository rinominato `pal5-stream-ml-analysis`
- [ ] Integrazione GitHub abilitata su Zenodo
- [ ] ORCID e affiliazione in `.zenodo.json`
- [ ] Release `v1.0.0` pubblicata
- [ ] DOI inserito in `CITATION.cff` e `README.md`