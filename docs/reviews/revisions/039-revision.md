# Episode 039 revision record

- Verification source: `docs/reviews/verification/039-verification.md`
- Issue disposition: `QC-039-001` (Suggestion), addressed. Added explicit prompts asking for a suitable chart, the p-chart upper limit, and the pooled center line. Existing answer keys (2, 1, 3) are unchanged.
- Article status: `第2稿／再レビュー待ち／Blogger未投稿`.
- Numerical and technical recheck: confirmed the three quiz items against their formulas. `0.1 + 3√(0.1×0.9/100)=0.19`; pooled centerline `(5+30)/(50+150)=17.5%`; varying sample sizes warrant p-chart limits that vary by sample size. Phase 1 independently recomputed all 25 days of CSV counts, centerlines, limits, and point checks; no material discrepancy was found.
- Validator: `python3 scripts/validate_articles.py --episode 39` reports 1 article, 3 questions, 4,315 characters, 0 errors, 0 warnings. Before revision: 4,267 characters.
