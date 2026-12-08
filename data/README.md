# Data README

## Source, licence and date accessed

- **Source:** synthetic data created by `generate_data.py` in this folder (NumPy random generator, seed 77), modelling a fictional Kenyan mobile-money app called PesaPap. No real customer data was used.
- **Licence:** no third-party licence applies because the data is generated. The script and the CSVs may be reused freely (MIT).
- **Date generated and accessed:** 6 December 2026.
- **Reproduce:** run `python generate_data.py` to recreate the three CSVs. The output is identical every time because the seed is fixed. All files are small (well under 50 MB), so the CSVs are included in this repository.

## Tables, grain and fields used

| Table | Grain (one row per...) | Fields used |
|---|---|---|
| `users` | signed-up user | user_id, signup_date, county, acquisition_channel, phone_hash |
| `transactions` | transaction | txn_id, user_id, txn_date, product, amount (KES) |
| `experiment` | user in the A/B test | user_id, group (A or B), converted (0 or 1) |

Relationships: `transactions.user_id` and `experiment.user_id` both link to `users.user_id`.

Size: 3,000 users, 12,120 raw transaction rows (11,543 after cleaning) and 3,000 experiment rows. Dates run from January to June 2026, with a small number of late-dated rows noted in the limitations.

## Known data-quality issues (added deliberately for the audit)

| Dimension | Issue | Rows |
|---|---|---|
| Completeness | missing transaction amount | 250 |
| Validity | zero or negative amount | 58 |
| Uniqueness | duplicate transaction rows | 120 |
| Timeliness | transaction dated before the user signed up | 149 |
| Consistency | county in mixed case or with trailing spaces | 200 |
| Accuracy | transactions for users not in the users table | 0 found |

All of these are handled in `src/cleaning.py` and recorded in the cleaning log shown in `notebooks/01_cleaning.ipynb`.

## Ethics and Privacy Statement

- **Personal or sensitive fields:** in a real mobile-money product, the phone number would identify a person, county is a coarse location, and transaction amounts are financial data. Under the Kenya Data Protection Act these would be personal data and would need a lawful basis, minimisation and safeguards.
- **What was removed or pseudonymised:** the data contains no names, ID numbers or addresses. Phone numbers were generated in memory, converted to a salted SHA-256 hash (the first 12 characters are kept as `phone_hash`) and never written to disk in raw form. User IDs are sequential pseudonyms.
- **How published outputs avoid identifying individuals:** the dashboard, slides, executive summary and Excel summary show only aggregates, grouped by channel, county, product, month or segment. The Excel summary contains no user IDs or hashes. The top-spenders SQL query returns pseudonymous user IDs only and is not used in any published report.
- **Limitation:** a hash of a short, guessable value such as a phone number can be reversed by brute force if the salt is known. With real data, the salt would be kept secret, or the phone number would be dropped entirely.
- **Synthetic-data note:** all findings describe the generator's built-in patterns and are not evidence about real customers.
