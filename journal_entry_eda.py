"""
Journal-entry anomaly EDA on SYNTHETIC data (self-study project).
All data is randomly generated. No real company, employer or client data.
Run: python journal_entry_eda.py   (needs pandas, numpy, matplotlib)
Outputs: journal_entries_synthetic.csv, je_eda_dashboard.png, findings.txt
"""
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(2026)
N = 6000
APPROVAL_LIMIT = 10_000

# ---- 1. Generate synthetic journal entries -------------------------------
amount = np.round(10 ** rng.uniform(1.5, 5.2, N), 2)           # roughly Benford-like
dates = pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 330, N), unit="D")
hours = rng.choice(np.arange(8, 18), N)                           # business hours
users = rng.choice([f"USR{i:02d}" for i in range(1, 13)], N)
vendors = rng.choice([f"Vendor {i:03d}" for i in range(1, 61)], N)
df = pd.DataFrame({"je_id": [f"JE-{i:05d}" for i in range(1, N + 1)], "date": dates,
                   "hour": hours, "user": users, "vendor": vendors, "amount": amount})

# Inject known anomalies so the tests have something to find
idx = rng.choice(N, 150, replace=False); df.loc[idx, "amount"] = rng.choice([500, 1000, 2000, 5000, 7500], 150)       # round amounts
idx = rng.choice(N, 110, replace=False); df.loc[idx, "amount"] = np.round(rng.uniform(9500, 9990, 110), 2)           # just under limit
off_idx = rng.choice(N, 90, replace=False); df.loc[off_idx, "user"] = "USR07"; df.loc[off_idx, "hour"] = rng.choice([1, 2, 3, 22, 23], 90)
dup_src = rng.choice(N, 80, replace=False)
dups = df.loc[dup_src].copy(); dups["je_id"] = [f"JE-{N + i + 1:05d}" for i in range(80)]
dups["date"] = dups["date"] + pd.to_timedelta(rng.integers(0, 4, 80), unit="D")
df = pd.concat([df, dups], ignore_index=True)
df["weekday"] = df["date"].dt.dayofweek.astype("int64")
df.loc[off_idx, "weekday"] = rng.choice([5, 6], 90)   # injected weekend postings
df.to_csv("journal_entries_synthetic.csv", index=False)

# ---- 2. Tests -------------------------------------------------------------
first = df["amount"].astype(str).str.lstrip("0.").str[0].astype(int)
obs = first.value_counts(normalize=True).reindex(range(1, 10)).fillna(0)
exp = pd.Series({d: np.log10(1 + 1 / d) for d in range(1, 10)})
mad = (obs - exp).abs().mean()                                    # mean absolute deviation

round_amt = df[(df["amount"] % 500 == 0) & (df["amount"] >= 500)]
near_limit = df[(df["amount"] >= 0.95 * APPROVAL_LIMIT) & (df["amount"] < APPROVAL_LIMIT)]
off_hours = df[(df["hour"] < 6) | (df["hour"] > 20)]            # posted outside 6am-8pm
dup_mask = df.duplicated(subset=["vendor", "amount"], keep=False)
dupes = df[dup_mask].sort_values(["vendor", "amount", "date"])
by_user = off_hours["user"].value_counts()

# ---- 3. Charts ------------------------------------------------------------
fig, ax = plt.subplots(2, 3, figsize=(17, 9)); fig.suptitle("Journal-Entry Anomaly EDA (synthetic data)", fontsize=15, weight="bold")
a = ax[0, 0]; a.bar(obs.index - 0.2, obs.values, 0.4, label="Observed"); a.bar(exp.index + 0.2, exp.values, 0.4, label="Benford expected")
a.set_title(f"First-digit test (MAD = {mad:.4f})"); a.set_xlabel("First digit"); a.set_ylabel("Share"); a.legend()
a = ax[0, 1]; a.hist(np.log10(df["amount"]), bins=40); a.set_title("Amount distribution (log10 scale)"); a.set_xlabel("log10(amount)"); a.set_ylabel("Entries")
a = ax[0, 2]; a.hist(df.loc[(df["amount"] > 8000) & (df["amount"] < 12000), "amount"], bins=40); a.axvline(APPROVAL_LIMIT, color="red", ls="--", label="Approval limit")
a.set_title("Entries near the $10,000 approval limit"); a.set_xlabel("Amount ($)"); a.legend()
a = ax[1, 0]; r = df["amount"].round(0) % 500 == 0; a.bar(["Round ($500 multiples)", "Other"], [r.sum(), (~r).sum()]); a.set_title("Round-dollar entries")
a = ax[1, 1]; a.bar(by_user.index, by_user.values); a.set_title("Off-hours postings (outside 6am-8pm) by user"); a.tick_params(axis="x", rotation=60)
a = ax[1, 2]; top = dupes.groupby("vendor").size().sort_values(ascending=False).head(8); a.barh(top.index[::-1], top.values[::-1]); a.set_title("Possible duplicates (same vendor + amount)")
plt.tight_layout(rect=[0, 0, 1, 0.95]); plt.savefig("je_eda_dashboard.png", dpi=130)

# ---- 4. Findings ----------------------------------------------------------
lines = [
 "FINDINGS (synthetic data - self-study project)", "",
 f"Entries tested: {len(df):,}",
 f"1. Benford first-digit test: MAD = {mad:.4f}. By Nigrini's rule-of-thumb bands (0.006-0.012 acceptable, 0.012-0.015 marginal) this sits at the acceptable/marginal edge. Part of the deviation is the generator and the injected just-under-limit entries.",
 f"2. Round-dollar entries ($500 multiples): {len(round_amt)} ({len(round_amt)/len(df):.1%}). Review support for these.",
 f"3. Entries within 5% below the $10,000 approval limit: {len(near_limit)} ({len(near_limit)/len(df):.1%}). Possible splitting or limit avoidance.",
 f"4. Entries posted outside 6am-8pm: {len(off_hours)}; concentrated in {by_user.index[0]} ({by_user.iloc[0]} entries).",
 f"5. Possible duplicates (same vendor and amount): {len(dupes)} entries involved. Follow up on payment support.",
 "", "CONCLUSION",
 "Testing found anomalies worth follow-up in four areas. In a real engagement these would be investigated with",
 "supporting documents and management inquiry; an anomaly is a lead, not proof of error or fraud.",
]
open("findings.txt", "w").write("\n".join(lines)); print("\n".join(lines))
