# Episode 061 Phase 3 independent review

- Baseline: `1c027a5ed56c280916ae78d368e57cb41a0ca0d1`
- Reviewed current article, Phase 1 verification, Phase 2 revision record, and official JSA PDFs independently on 2026-12-11.
- Verdict: **PASS**

## Checks

- Compared the full current article with baseline and reviewed every changed passage. The new JIS/ISO example correctly distinguishes a contractually referenced product requirement, internal approved-document/change rules, and task-specific measurement and escalation instructions. It appropriately conditions application on scope/version and does not imply that all JIS or ISO standards are law or that the standard itself is a work instruction.
- Checked the cited JSA grade-level tables and practical matrix (4級 `md_4610.pdf` p.1; 3級 `md_4609.pdf` pp.1–2; 2級 `md_4927.pdf` pp.1–2; `md_4606.pdf` p.2) against the covered concepts: product/work standards, standardization, and quality education. The article's introductory treatment is consistent with those stated levels and does not claim operational competence.
- Independently checked the article's weight range against `data/base.csv`: target 100 g, inclusive specification 98–102 g; 97.99 g is below the lower bound. The text limits this to the fictional teaching example and does not imply food safety or legal compliance.
- Reviewed all three exercises and answer keys (2, 1, 3). The added prompts make the requested response explicit; each correct option is supported by the article and is uniquely best. No key change was needed.
- The status and revision record accurately describe the changes. The article remains within the required character range. `PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 61`: 1 article, 3 questions, 4,439 characters, 0 errors, 0 warnings.

No unresolved Major or Critical issues found. No additional material error found.

---

## Episode 061 independent re-review Round 2 (2026-12-11 UTC)

対象はQC-061-003の反映後の本文。Round 1の判定と記録は履歴として保持する。

### Verdict: **PASS**

- JSA『QC検定4級の手引き』Ver.3.2 §3.5「マナー」印刷pp.29–31を再確認し、本文の説明を最低限示される8項目に照合した。責任を持った遂行・適時の進捗報告・職場ルール順守、時間厳守、挨拶、相手を尊重した言葉遣い、清潔で適切な服装、職場資産の公私混同防止、整理整頓、環境配慮（分別・ごみ削減）をすべて実質的に扱っている。
- 引継ぎの具体例は、開始時に作業可能な準備、挨拶、清潔な作業着と指定保護具、道具の返却、記録の適切な扱い、進捗・未解決事項の連絡、ごみ分別を示す。JSAの例を逐語転載せず、記事の品質・標準化の文脈に適用した妥当な例である。
- 服装・保護具は「必要な場合」「職場の定め」に従うと明記され、特定の法令義務、保護具の種類、危険性を根拠なく推定していない。一般例であるとの留保も適切。
- 追加部分以外に今回の監査で変更はなく、既存の説明と全3問・正答キー2、1、3を再確認した。設問・解説の変更や新たな不整合はない。
- `PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 61`: 1 article, 3 questions, 4,798 characters, 0 errors, 0 warnings.

未解決のCritical/Majorはない。QC-061-003は解消し、Round 2も**PASS**。
