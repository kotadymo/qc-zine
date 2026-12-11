# Episode 051 revision record

- Verification source: `docs/reviews/verification/051-verification.md`
- Issue disposition: `QC-051-001` (Suggestion), addressed by adding direct prompts about the fitted line, quantity minimized by least squares, and response to a negative out-of-range count prediction. Existing keys (1, 2, 3) are unchanged.
- Article status: `第2稿／再レビュー待ち／Blogger未投稿`.
- Numerical and technical recheck: quiz 1 gives slope=10/5=2 and intercept=8−2×3=2; quiz 2 correctly identifies residual sum of squares; quiz 3 correctly flags extrapolation and limitations of linear regression for count responses. Phase 1 independently recomputed both CSV regressions and the theoretical example with no material discrepancy.
- Validator: `python3 scripts/validate_articles.py --episode 51` reports 1 article, 3 questions, 3,637 characters, 0 errors, 0 warnings. Before revision: 3,579 characters.
