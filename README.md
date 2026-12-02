# pal5-stream-ml-analysis

**Palomar 5 stellar stream analysis with Gaussian mixture models and autoencoders**

Research software to study structure in Palomar 5 (Pal5) star-cluster and stream data using complementary unsupervised methods: **Gaussian mixture models (GMM)** in native five-dimensional astrometric space, and **simulation-trained autoencoders** that compress the same coordinates to a one-dimensional latent axis. The codebase supports validation of whether cluster-like structure survives compression, interactive GMM visualization, and **spline-based stream curves** obtained after ordering points along a latent or kinematic coordinate.

> **Repository rename:** this project was previously named *Milky*. The recommended GitHub name is `pal5-stream-ml-analysis` (see [docs/ZENODO.md](docs/ZENODO.md)).

| | |
|---|---|
| **Data** | Pal5 equatorial catalogs in HDF5 (`PII/Pal5.h5`; optional error augmented file in scripts) |
| **Methods** | GMM (BIC model selection), Keras autoencoder, 1D latent analysis, smoothing splines |
| **License** | [GNU GPL v3.0](LICENSE) (see note on file headers below) |
| **Citation** | [CITATION.cff](CITATION.cff) — DOI via Zenodo (setup: [docs/ZENODO.md](docs/ZENODO.md)) |

---

## Scientific summary

Pal5 is a globular cluster with a prominent stellar stream. Stars are described by five observables (right ascension, declination, distance, proper motion components), forming a **5D point cloud** that may contain multiple statistical substructures (cluster body, stream, contaminants).

This software implements two parallel strategies to characterize that structure:

1. **GMM in 5D** — Fit a mixture of multivariate Gaussians; choose the component count by **BIC**; assign each star to a component; report **silhouette** and **Davies–Bouldin** indices; explore 2D projections with uncertainty ellipses.
2. **Autoencoder compression** — Train a neural autoencoder on **simulated / resampled Pal5-like** data; encode held-out or synthetic “structured” 5D sets to **one latent dimension**; compare **histograms and KDE** of the latent coordinate to assess whether multiple modes (proxy for clusters) persist after compression.

A third line of analysis uses the **latent coordinate as a curvilinear parameter** along the stream: points are sorted by latent value (or, in a baseline script, by proper motion DEC), then connected with **smoothing splines** in 5D or 6D phase space to produce a visual **stream spine** — useful when comparing raw data to autoencoder reconstructions.

**Research question addressed by the autoencoder path:** *If a clustering structure exists in 5D, does a simulation-trained autoencoder destroy it when mapping to 1D?* The GMM path answers a related but distinct question: *How many Gaussian sub-populations best describe the native 5D catalog?*

### Sintesi (per documentazione CNR)

Il pacchetto confronta due approcci non supervisionati per la struttura del sistema Palomar 5: **GMM in 5 dimensioni** (ascensione retta, declinazione, distanza, moti propri) e **autoencoder** addestrato su dati simulati con lettura della struttura nello **spazio latente 1D**. Sono inclusi strumenti di visualizzazione e interpolazione spline per la geometria del flusso stellare. Il deposito su Zenodo (DOI) è descritto in [docs/ZENODO.md](docs/ZENODO.md).

---

## Repository layout

```
.
├── autoencoder_3b.py              # Train AE; compare latent 1D distributions (sim vs structured test data)
├── interpolate5D_GMM_sliders_3.py # GMM + BIC; Tkinter GUI for 2D projections and component ellipses
├── interpolate_stream.py          # AE ordering + splines on stream orbit data (6D) or synthetic spiral
├── visualize_6.py                 # Baseline: order by PMDEC + splines on 5D Pal5 sample
├── PII/Pal5.h5                    # Example Pal5 catalog (HDF5)
├── CITATION.cff                   # Machine-readable citation (Zenodo DOI placeholder)
├── .zenodo.json                   # Default metadata for Zenodo-GitHub integration
├── requirements.txt
└── docs/ZENODO.md                 # DOI / Zenodo workflow for grants and reports
```

---

## Scripts

### `autoencoder_3b.py`

- Samples 1000 stars from `PII/Pal5.h5` (equatorial 5-tuple).
- Uses `sklearn.datasets.make_blobs` as a controlled 5D “structured” dataset for comparison (configurable).
- Trains a stack autoencoder (`encoding_dim = [10, 10, 4, 3, 2, 1]`).
- Writes reconstruction projections and a **latent histogram / KDE** figure under `AE_results/`.

### `interpolate5D_GMM_sliders_3.py`

- Fits GMMs for 1–19 components; selects best model by **minimum BIC**.
- Colors stars by `model.predict` component index.
- Interactive sliders for 2D axis choice and ellipse scale in projected covariance.

### `interpolate_stream.py`

- Trains the same autoencoder architecture on normalized data.
- Sorts stars by **1D latent value**, fits splines through ordered points.
- Overlays **green** (original order) and **red** (reconstructed / AE path) interpolations.
- With `use_real_data = True`, expects a local module `open_data.open_stream_orbit()` (not shipped in this repository) for 6D stream orbit samples; otherwise uses a synthetic 6D spiral.

### `visualize_6.py`

- 5D Pal5 sample ordered by **PMDEC** (kinematic baseline without autoencoder).
- Spline overlay in all 2D projections — reference for “physical” vs “learned” ordering.

---

## Installation

Requires **Python 3.9+** and a TensorFlow/Keras stack suitable for your platform.

```bash
git clone https://github.com/pfaz69/pal5-stream-ml-analysis.git
cd pal5-stream-ml-analysis
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**GUI:** `interpolate5D_GMM_sliders_3.py` needs Tkinter (often `python3-tk` on Linux).

**Data:** Place Pal5 HDF5 files under `PII/` as expected by each script (`Pal5.h5`; `autoencoder_3b.py` also references `Pal5_err.h5` for optional error experiments).

---

## Usage

Run from the repository root (long-running training in the autoencoder scripts):

```bash
python autoencoder_3b.py
python interpolate5D_GMM_sliders_3.py
python visualize_6.py
python interpolate_stream.py   # requires open_data or use_real_data = False
```

Training uses 2500 epochs by default; reduce for smoke tests.

---

## Citation and archiving

Please cite the **Zenodo record** once created (not only the GitHub URL).

**BibTeX (after DOI is assigned — replace `XXXXXXX`):**

```bibtex
@software{fazzini_2026_pal5,
  author    = {Fazzini, Paolo},
  title     = {{pal5-stream-ml-analysis}: Palomar 5 stellar stream analysis with GMM and autoencoders},
  year      = {2026},
  version   = {1.0.0},
  doi       = {10.5281/zenodo.XXXXXXX},
  url       = {https://github.com/pfaz69/pal5-stream-ml-analysis}
}
```

Metadata for GitHub and reference managers: [CITATION.cff](CITATION.cff).

**Zenodo setup (first DOI):** follow [docs/ZENODO.md](docs/ZENODO.md) — enable GitHub integration, publish release `v1.0.0`, then replace `ZENODO_PLACEHOLDER` in `CITATION.cff`.

---

## License and authorship

Copyright © Paolo Fazzini.

This repository is distributed under the **GNU General Public License v3.0** ([LICENSE](LICENSE)). Individual Python files still mention MIT in legacy headers; the **GPL-3.0** file in the repository root governs distribution of the project as a whole.

Initial development: October 2023.

---

## Acknowledgements

Developed for research on star-cluster and stream structure in the Palomar 5 system using machine-learning and classical mixture models.