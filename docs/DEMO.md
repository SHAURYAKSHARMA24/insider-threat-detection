# Two-minute project walkthrough

## Prepare locally

Use the README setup commands, then run `python scripts/rebuild.py`, `pytest`,
and `python -m app.evaluation`. Rebuild resets the demo database; do not use it
against data you intend to preserve. All bundled input records are synthetic.
Start `python run.py` and open http://127.0.0.1:5000/. Keep this development server
on localhost; authentication and production deployment are outside its scope.

## Recording outline

1. **0:00-0:20 - Problem and boundary.** Explain that unusual behaviour is flagged
   relative to each user's baseline. A flag is not proof of malicious intent.
2. **0:20-0:50 - Inspect an alert.** Show the summary, filter by severity and open
   a row. Point out the responsible feature, score and plain-English explanation.
3. **0:50-1:10 - Follow the data.** Export the filtered CSV and compare its rows
   with the filtered API response. Explain the SQLite/pure-scoring/Flask layers.
4. **1:10-1:40 - Evidence.** Show the actual test result and labelled evaluation.
   Distinguish the dashboard's baseline-history outliers from the 210 synthetic
   scenario records. At the default threshold there are 51 true positives,
   3 false positives, 151 true negatives and 5 false negatives.
5. **1:40-2:00 - Trade-offs.** Explain the missed exfiltration examples, linear
   treatment of clock time, and why several weak signals may not trigger an alert.

Use a new recording only after these steps work. Existing screenshots are
historical evidence; do not present them as a recording of a new verification run.

## Code walkthrough

- `app/ingest.py`: row validation and parameterised database writes.
- `app/scoring.py`: numeric deviation, categorical rarity and deterministic ties.
- `app/anomalies.py`: severity, batch rerun behaviour and transactional storage.
- `tests/test_anomalies.py`: repeatability and rollback regressions.
- `app/evaluation.py`: labelled metrics without changing the anomaly store.

## Before a later publication

Keep student reports, submission ZIPs, local databases and environment files out
of the upload. Review screenshot metadata and visible content. Confirm rights and
licence choice; acknowledge dependencies and AI-assisted maintenance separately
from the original academic work. No new licence or authorship claim is implied
by this walkthrough.
