# 第034話 Phase 2 修正記録

- 対象: `blog/posts/034-qc-proportion-defects.html`
- 元の指摘: QC-034-001（全問に明示的な問いがない）

## 修正内容

- 問1に不適合品率と単位当たり不適合数の組合せ、問2に期待件数、問3に適切な比較方法を尋ねる文を追加。
- キー2、1、3および選択肢・解説は維持。
- ステータスを「第2稿／再レビュー待ち／Blogger未投稿」に更新。

## 元データ・計算の確認

`data/test_counts.csv`を再確認: 前群250個、39不適合品、58件、曝露250。後群320個、25不適合品、31件、曝露320。本文に記載された率と件数はPhase 1検証表と整合。練習問題1は8/100=8%、12/100=.12、問2は0.2×200=40件。キーはいずれも正しい。

## 検証

`PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_articles.py --episode 34` の結果: Articles 1、Questions 3、Characters 4346、Errors 0、Warnings 0。

**状態: 第2稿／再レビュー待ち。**
