# gpu-market-intelligence

Analysis of the Vast.ai GPU rental market and of the economics of running GPU hardware.

**Status: Phase 1 (API discovery) is done. Phases 2–4 (collector, analytics, deployment) are not built yet.**

- `docs/phase1_api_discovery.md`: endpoints, auth, rate limits and quota, schema, limitations
- `docs/phase1_baseline_summary.md`: first measured market snapshot (sampled, with caveats)
- `data/phase1/`: raw offer observations from 2026-12-18 (gzip JSON, host IPs removed)
- `scripts/phase1_baseline.py`: read-only sliced offer snapshot (uses `VAST_API_KEY` if set)
- `scripts/phase1_consolidate.py`: builds the dataset and summary from saved responses

All API use is read-only (offer search, metrics). Nothing is rented. Credentials come only
from the environment and are never logged or committed.
