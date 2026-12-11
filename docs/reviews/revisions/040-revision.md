# 第040話 Phase 2 修正記録

- 対象: `blog/posts/040-qc-c-u-chart.html`
- 元の指摘: QC-040-001（全問に明示的な問いがない）

## 修正内容

- 問1にc管理図UCL、問2に適切な管理図、問3に適切な記録・管理図選択を尋ねる文を追加。
- キー2、3、1と選択肢・解説は維持。ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

`data/spc_counts.csv`を参照した検証値と教材問題を確認: fixed平均件数281/25=11.24、c限界は1.182〜21.298。variable総件数294/総観測量2500=.1176件/個。問1は9+3√9=18件。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 40` の結果: Articles 1、Questions 3、Characters 4898、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
