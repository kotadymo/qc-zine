# Episode 041 revision record

- Verification source: `docs/reviews/verification/041-verification.md`
- Issue disposition: `QC-041-001` (Correction), corrected displayed Cpu estimate from 1.02328 to 1.02329, matching 1.02329407 rounded to five decimal places. `QC-041-002` (Suggestion), addressed with explicit prompts for Cp, Cpk, and relevant evaluation checks; existing keys (1, 2, 3) remain unchanged.
- Article status: `第2稿／再レビュー待ち／Blogger未投稿`.
- Numerical recheck: quiz 1 Cp=4/(6×0.5)=1.3333; quiz 2 Cpk=min(1/1.5,3/1.5)=0.6667. Recomputed reference data summary and Cpu expression match Phase 1: R̄=1.61520, d2=2.326, σwithin=0.694411006, Cpu=1.02329407, Cpk=0.89679838.
- Validator: `python3 scripts/validate_articles.py --episode 41` reports 1 article, 3 questions, 3,862 characters, 0 errors, 0 warnings. Before revision: 3,810 characters.
