# Functional and software requirements
| ID | Requirement | Acceptance / test |
|---|---|---|
| F1 | Generate reproducible synthetic data | same seed, same rows |
| F2 | Exclude invalid rows with a reason | test_cleaning_rules |
| F3 | Reconcile raw = clean + excluded | test_reconciliation |
| F4 | Report KPIs, cohorts, inventory risk, RFM, basket pairs | files in reports/ |
| F5 | Answer approved metric questions, showing SQL | test_assistant |
| F6 | Dashboard | test_dashboard_renders |

Non-functional: Python 3.10+, runs on a laptop, no secrets in code. Constraints: one currency (INR), no real data.
User story: as a sales head I want sales by region and month so that I can plan.
Use case: ask a question > match approved metric > run SQL > show SQL and result; if no match, say so.
