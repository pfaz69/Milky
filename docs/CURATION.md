# Curazione locale `~/Projects/Galaxy` → GitHub

Basato sull’audit del **2026-12-02** (Paolo, Precision 7770).

## Esito audit (sintesi)

| Fatto | Implicazione |
|-------|----------------|
| **~980 MB** in Galaxy | Molti output/dati; non tutto va su git |
| **4 script su `main`** | Tutti **diversi** dalla copia locale → **GitHub non è up to date** |
| **45+ `.py` solo in locale** | Tentativi e varianti; vanno selezionati |
| **`open_data.py` solo in locale** | `interpolate_stream.py` su GitHub è **incompleto** senza questo file |
| Nessun `.py` su GitHub assente in locale | I nomi “ufficiali” sono coperti localmente |

## Tier 1 — Pubblicare sul repo (linea Pal5 / bandi)

Questi definiscono il **prodotto software** citabile:

| File | Azione |
|------|--------|
| `autoencoder_3b.py` | **Sostituire** versione GitHub con quella locale |
| `interpolate5D_GMM_sliders_3.py` | idem |
| `interpolate_stream.py` | idem |
| `visualize_6.py` | idem |
| `open_data.py` | **Aggiungere** (usare `~/Projects/Galaxy/open_data.py`, **non** `__MACOSX/...`) |

Dopo il sync: verificare percorsi dati in `open_data.py` e allineare cartella sotto `data/` o `PII/` (vedi sotto).

## Tier 2 — `experiments/` (storico utile, non “release core”)

Varianti vicine alla linea finale; utili per riproducibilità interna / appendice:

- `autoencoder_3.py`, `autoencoder_3c.py`, `autoencoder_3d.py`
- `interpolate5D_GMM_sliders_3b.py`, `interpolate5D_GMM_sliders_3_stream.py`
- `visualize_6_stream.py`
- `GMM_1.py`, `interpolate5D_GMM.py`, `interpolate5D_GMM_2.py`
- `visualize_algorithms_results.py`
- `read.py` (se contiene utility conmotioni ai dati Pal5)

## Tier 3 — `experiments/archive/` (tentativi falliti o esplorativi)

Non necessari per citare il software Pal5; si possono omettere dal repo o archiviare:

- `autoencoder_1.py` … `autoencoder_6.py` (eccetto 3b e tier 2)
- `interpolate2D*.py`, `interpolate5D.py`, `interpolate5D_GMM_sliders.py`, `_2`, `_4`, `_5`, `_6`
- `interpolate_generic_data.py`, `interpolateND_GMM_blobs.py`, `blobs_with_tails.py`
- `perlin_*.py`, `perlin_scatter.py`
- `isomap.py`, `t-sne_1.py`, `kolmogorov-smirnov.py`, `KS/ks.py`
- `test.py`, `old code/visualize_*.py`
- `Autoencoders/Autoencoders-for-dimensionality-reduction-master/` → **non** ridistribuire: aggiungere nota in README con link upstream, o sottmodulo opzionale

## Tier 4 — Non committare (o Git LFS / Zenodo supplementare)

- `__MACOSX/**`, file `._*`
- Cartella `paola_salvatore_1/...` intera se duplicata: estrarre solo ciò che `open_data.py` legge in `data/stream-orbit/` (o simile)
- HDF5 pesanti non essenziali (`Pal5_err.h5` opzionale: documentare download o LFS)
- Directory `AE_results/`, migliaia di PNG

### Capire i 980 MB (sul tuo PC)

```bash
du -h --max-depth=2 ~/Projects/Galaxy | sort -h | tail -20
```

## Dati orbita stream (Salvatore / aprile 2024)

Hai due copie di `open_data.py` nel tree; usa solo quella in **radice Galaxy**.

Passi:

```bash
grep -E "open|Path|h5|csv|stream" ~/Projects/Galaxy/open_data.py | head -40
```

Poi copia nel clone solo i file referenziati, es.:

```bash
# Esempio: adatta dopo grep
mkdir -p ~/Projects/Milky-github/data/stream-orbit
# cp ... ~/Projects/Milky-github/data/stream-orbit/
```

## Prossimo commit consigliato

Messaggio tipo: `sync: promote local canonical scripts and open_data; add experiments layout`