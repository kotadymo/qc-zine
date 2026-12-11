# Episode 065 revision record

- Verification source: `docs/reviews/verification/065-verification.md`
- Issue disposition: `QC-065-001` (Suggestion), addressed by adding the direct question “前後比較で有意差を得たとき、適切な判断はどれですか。” to quiz 3. Existing key 3 is unchanged.
- Article status: `第2稿／再レビュー待ち／Blogger未投稿`.
- Numerical and technical recheck: Phase 1 independently recomputed the preliminary two-proportion test and interval, Poisson rate tests and intervals, and final-data summaries. The three exercise keys (1, 2, 3) and their calculations are consistent. The article appropriately limits Poisson comparison inference given the bounded sum of flags and unverified within-line/day dependence, and avoids claiming causal proof.
- Validator: `python3 scripts/validate_articles.py --episode 65` reports 1 article, 3 questions, 4,589 characters, 0 errors, 0 warnings. Before revision: 4,563 characters.
