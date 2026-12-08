"""Reusable cleaning pipeline for the PesaPap capstone."""
import pandas as pd


def clean_data(users, txns, experiment):
    """Clean the three tables. Returns (clean_tables_dict, cleaning_log_df)."""
    users, txns, experiment = users.copy(), txns.copy(), experiment.copy()
    log = []

    def add(table, dimension, issue, action, n):
        log.append({"table": table, "dimension": dimension, "issue": issue,
                    "action": action, "rows_affected": int(n)})

    # ---- users ----
    before = users["county"].copy()
    users["county"] = users["county"].str.strip().str.title()
    add("users", "Consistency", "county has mixed case / trailing spaces",
        "strip whitespace and title-case", (before != users["county"]).sum())
    users["signup_date"] = pd.to_datetime(users["signup_date"])
    n = users.duplicated("user_id").sum()
    users = users.drop_duplicates("user_id")
    add("users", "Uniqueness", "duplicate user_id", "drop duplicates", n)

    # ---- transactions ----
    txns["txn_date"] = pd.to_datetime(txns["txn_date"])

    n = txns.duplicated("txn_id").sum()
    txns = txns.drop_duplicates("txn_id")
    add("transactions", "Uniqueness", "repeated txn_id (exact duplicate rows)",
        "keep first occurrence", n)

    n = txns["amount"].isna().sum()
    txns = txns.dropna(subset=["amount"])
    add("transactions", "Completeness", "missing amount",
        "drop rows (a money value should not be imputed)", n)

    n = (txns["amount"] <= 0).sum()
    txns = txns[txns["amount"] > 0]
    add("transactions", "Validity", "zero or negative amount (no refund field exists)",
        "drop rows", n)

    n = (~txns["user_id"].isin(users["user_id"])).sum()
    txns = txns[txns["user_id"].isin(users["user_id"])]
    add("transactions", "Accuracy", "user_id not in users table (orphan)",
        "drop rows", n)

    txns = txns.merge(users[["user_id", "signup_date"]], on="user_id", how="left")
    pre = txns["txn_date"] < txns["signup_date"]
    add("transactions", "Timeliness", "transaction dated before user signup",
        "drop rows", pre.sum())
    txns = txns[~pre].drop(columns="signup_date")

    # ---- experiment ----
    bad = ~experiment["group"].isin(["A", "B"]) | ~experiment["converted"].isin([0, 1])
    add("experiment", "Validity", "group not in A/B or converted not 0/1",
        "drop rows", bad.sum())
    experiment = experiment[~bad]

    clean = {"users": users.reset_index(drop=True),
             "transactions": txns.reset_index(drop=True),
             "experiment": experiment.reset_index(drop=True)}
    return clean, pd.DataFrame(log)
