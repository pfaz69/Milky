#!/usr/bin/env bash
# Esegui sul PC di Paolo DOPO aver mergiato o checkout del branch documentazione.
#   cd ~/Projects/Milky-github
#   git checkout cursor/readme-zenodo-rebrand-ce12   # o main dopo merge PR #1
#   bash docs/SYNC_COMMANDS.sh
#
# Crea branch sync e copia Tier 1 + Tier 2 (modifica COPY_TIER2=0 per solo Tier 1).

set -euo pipefail

GALAXY="${GALAXY:-$HOME/Projects/Galaxy}"
REPO="${REPO:-$HOME/Projects/Milky-github}"
COPY_TIER2="${COPY_TIER2:-1}"

cd "$REPO"
git fetch origin
git checkout -B sync/galaxy-curated-2026

TIER1=(
  open_data.py
  autoencoder_3b.py
  interpolate5D_GMM_sliders_3.py
  interpolate_stream.py
  visualize_6.py
)

TIER2=(
  autoencoder_3.py
  autoencoder_3c.py
  autoencoder_3d.py
  interpolate5D_GMM_sliders_3b.py
  interpolate5D_GMM_sliders_3_stream.py
  visualize_6_stream.py
  GMM_1.py
  interpolate5D_GMM.py
  interpolate5D_GMM_2.py
  visualize_algorithms_results.py
)

for f in "${TIER1[@]}"; do
  if [[ ! -f "$GALAXY/$f" ]]; then
    echo "MISSING Tier1: $GALAXY/$f" >&2
    exit 1
  fi
  cp -v "$GALAXY/$f" "$REPO/$f"
done

if [[ "$COPY_TIER2" == "1" ]]; then
  mkdir -p "$REPO/experiments"
  for f in "${TIER2[@]}"; do
    [[ -f "$GALAXY/$f" ]] && cp -v "$GALAXY/$f" "$REPO/experiments/" || echo "skip (missing): $f"
  done
fi

echo
echo "--- Diff summary (line counts) ---"
for f in "${TIER1[@]}"; do
  echo "# $f"
  wc -l "$GALAXY/$f" "$REPO/$f"
done

echo
git status
echo
echo "Next:"
echo "  1) Add stream-orbit data paths required by open_data.py"
echo "  2) git add open_data.py autoencoder_3b.py interpolate5D_GMM_sliders_3.py \\"
echo "       interpolate_stream.py visualize_6.py .gitignore experiments/"
echo "     # add data/ only AFTER mkdir/cp — omit if folder does not exist"
echo "  3) git commit -m 'sync: local canonical Pal5 scripts and open_data'"
echo "  4) git push -u origin sync/galaxy-curated-2026"