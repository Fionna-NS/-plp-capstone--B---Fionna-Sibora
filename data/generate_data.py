"""Seeded generator for the synthetic PesaPap data (users, transactions, experiment).

Run from anywhere: python generate_data.py
Writes users.csv, transactions.csv and experiment.csv next to this script.
The output is identical every run because the random seed is fixed (77).
Some data-quality problems are added on purpose so the cleaning audit has work to do.
"""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd


def main():
    out = Path(__file__).resolve().parent
    rng = np.random.default_rng(77)
    N, M = 3000, 12000

    users = pd.DataFrame({
        "user_id": range(1, N + 1),
        "signup_date": pd.to_datetime("2026-01-01")
                       + pd.to_timedelta(rng.integers(0, 120, N), unit="D"),
        "county": rng.choice(["Nairobi", "Mombasa", "Kisumu", "Nakuru", "Eldoret"],
                             N, p=[.35, .20, .15, .15, .15]),
        "acquisition_channel": rng.choice(["Referral", "Social", "Agent", "Search"],
                                          N, p=[.25, .35, .25, .15]),
    })
    # fake phone numbers, kept only as salted hashes (pseudonymisation)
    phones = "2547" + pd.Series(rng.integers(10**7, 10**8, N)).astype(str)
    users["phone_hash"] = [hashlib.sha256(("plp-salt" + p).encode()).hexdigest()[:12]
                           for p in phones]

    # channel drives activity: Referral and Agent users transact more
    weight = users["acquisition_channel"].map(
        {"Referral": 1.6, "Agent": 1.2, "Social": 0.8, "Search": 1.0}).to_numpy()
    uid = rng.choice(users["user_id"], M, p=weight / weight.sum())
    signup = users.set_index("user_id").loc[uid, "signup_date"].to_numpy()

    # activity decays after signup, which gives a real retention curve
    txn_date = (pd.to_datetime(signup)
                + pd.to_timedelta(rng.exponential(35, M).astype(int), unit="D"))
    txns = pd.DataFrame({
        "txn_id": range(1, M + 1),
        "user_id": uid,
        "txn_date": txn_date,
        "product": rng.choice(["Airtime", "Bill Pay", "Send Money", "Merchant Pay"],
                              M, p=[.30, .20, .35, .15]),
        "amount": rng.lognormal(6.8, 0.9, M).round(0),
    })

    experiment = pd.DataFrame({"user_id": range(1, N + 1),
                               "group": rng.choice(["A", "B"], N)})
    is_b = experiment["group"] == "B"
    experiment["converted"] = np.where(is_b, rng.random(N) < 0.14,
                                       rng.random(N) < 0.11).astype(int)

    # ---- deliberate data-quality problems for the audit ----
    txns.loc[rng.choice(M, 250, replace=False), "amount"] = np.nan        # completeness
    txns.loc[rng.choice(M, 60, replace=False), "amount"] *= -1            # validity
    bad = rng.choice(M, 150, replace=False)                               # timeliness
    txns.loc[bad, "txn_date"] = txns.loc[bad, "txn_date"] - pd.Timedelta(days=200)
    txns = pd.concat([txns, txns.sample(120, random_state=1)])            # uniqueness
    i = rng.choice(N, 200, replace=False)                                 # consistency
    users.loc[i, "county"] = users.loc[i, "county"].str.upper() + " "

    for df in (users, txns):
        for c in df.columns:
            if "date" in c:
                df[c] = df[c].dt.strftime("%Y-%m-%d")

    users.to_csv(out / "users.csv", index=False)
    txns.to_csv(out / "transactions.csv", index=False)
    experiment.to_csv(out / "experiment.csv", index=False)
    print("users", users.shape, "| transactions", txns.shape, "| experiment", experiment.shape)


if __name__ == "__main__":
    main()
