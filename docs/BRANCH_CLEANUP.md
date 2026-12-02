# Pulizia branch GitHub

Dopo che `main` contiene tutto (documentazione, sync, DOI), questi branch non servono più:

| Branch | Motivo |
|--------|--------|
| `sync/galaxy-curated-2026` | import locale completato |
| `cursor/readme-zenodo-rebrand-ce12` | mergiato in main via PR #1 |
| `cursor/zenodo-doi-ce12` | sostituito da housekeeping / main |

## Da terminale (con `main` aggiornato)

```bash
git push origin --delete sync/galaxy-curated-2026
git push origin --delete cursor/readme-zenodo-rebrand-ce12
git push origin --delete cursor/zenodo-doi-ce12
```

## Da GitHub UI

Repository → **Branches** → icona cestino accanto a ciascun branch.

**Non** cancellare `main` né il tag `v1.0.0`.