# Journal-Entry Anomaly Analysis (Python)

**Jameel Sowunmi** | B.B.A. Accounting and Business Analytics & Information Systems, University of Iowa

An audit-analytics project that screens a general ledger for journal entries worth a closer look, using explainable tests an auditor can defend.

## What it shows
- Benford's-law first-digit testing, with a mean-absolute-deviation measure
- Detection of entries just under an approval limit (possible splitting)
- Round-dollar, off-hours and duplicate (vendor + amount) screens
- Clear charts and a written conclusion, reproducible from a seeded script

## Results
Six charts are in `je_eda_dashboard.png`, and `findings.txt` has the write-up. Anomalies are leads for follow-up with documents and inquiry, not proof of error or fraud.

## Files
- `journal_entry_eda.py` - builds the dataset, runs the tests, writes the outputs
- `je_eda_dashboard.png`, `findings.txt`, `journal_entries_synthetic.csv`

## Run it
`pip install pandas numpy matplotlib` then `python journal_entry_eda.py`

## About the data
The ledger is simulated (6,080 entries, with known anomalies built in so each test can be checked). No real company or client data was used.
