# Episode 035 revision record

- Verification source: `docs/reviews/verification/035-verification.md`
- Issue disposition: `QC-035-001` (Suggestion), addressed. Each of the three quiz items now states an explicit, meaningful prompt: ask for the degrees of freedom, expected count, and appropriate interpretation of rejection. The existing answer choices and keys (1, 2, 3) remain unchanged.
- Article status: `第2稿／再レビュー待ち／Blogger未投稿`.
- Numerical and technical recheck: the observed table [[76, 14], [34, 16]] has expected counts [[70.714286, 19.285714], [39.285714, 10.714286]]. Pearson chi-square is 5.16255892 with df=1, p=0.02307887; the 5% critical value is 3.84145882. The stated rates 14/90=15.56% and 16/50=32.0% and their difference 16.44 percentage points are correct. The quiz arithmetic and interpretation are also correct.
- Validator: `python3 scripts/validate_articles.py --episode 35` reports 1 article, 3 questions, 3,761 characters, 0 errors, 0 warnings. Before revision: 3,712 characters.
