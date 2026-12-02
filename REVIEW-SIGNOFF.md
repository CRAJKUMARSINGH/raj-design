# Reviewer sign-off workflow

Conflicts CONF-01..08 close only through `reviews.json`. The software never closes one by itself.

1. Freeze a review candidate (commit id or package SHA-256).
2. The reviewer copies `reviews.example.json` to `reviews.json` and fills one entry per conflict: name, registration number, date, candidate, and `accepted`, `accepted_alternative` (with the exact listed alternative) or `rejected`.
3. Run `python review_signoff.py --candidate <commit-or-package-hash>` to see closed and open conflicts. A review signed against a different candidate counts as stale and stays open.
4. `all_conflicts_closed` confirms that all eight recorded dispositions apply to the specified candidate. `construction_ready` remains false in this workflow. Engineering release requires all seven acceptance gates and independent qualified review.

Helpers:
- `shear_verdict(tau_v, tau_c)` generates the computed CONF-05 shear wording.
- `reconcile_totals(items, totals)` generates the CONF-07 line-item and stated-total reconciliation.

Still outside software: field HFL/discharge records, soil report and SBC, and the reviewer's stamp.
